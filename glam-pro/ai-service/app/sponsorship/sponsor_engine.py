"""
Sponsor Engine Module - Deterministic Product Selection

ARCHITECTURE:
- NO database access
- NO Django imports
- Fetches products/concerns from Django via config_client
- Pure business RULES (no AI/ML)

Design Philosophy:
AI normalizes. Business decides. Always explainable.
"""

import logging
from typing import Optional, Dict, List

from app.config_client import get_config_client

logger = logging.getLogger(__name__)


class SponsorEngine:
    """
    Deterministic sponsor product selection engine.
    
    This class applies strict business rules to select sponsored products.
    NO AI or ML involved - pure business logic.
    
    Products and concerns are fetched from Django via HTTP.
    """
    
    def __init__(self):
        """Initialize sponsor engine."""
        self._config_client = get_config_client()
    
    async def select_product(
        self,
        concern: Optional[str],
        confidence: float,
        user_region: str = "US"
    ) -> Optional[Dict]:
        """
        Select sponsored product using deterministic business rules.
        
        Rules applied in strict order:
        1. Concern must exist AND be active
        2. Confidence >= concern's threshold
        3. Product must match concern
        4. Product must have active contract (sponsor active)
        5. Product must support user region
        6. Product must have budget remaining
        7. Highest sponsor tier wins (lowest number = highest priority)
        
        If ANY rule fails → NO PRODUCT SHOWN (safe fallback)
        
        Args:
            concern: Canonical concern ID (e.g. "hair_dry_damaged") or None
            confidence: Confidence score from concern extraction (0.0 - 1.0)
            user_region: User's geographic region
            
        Returns:
            Selected product dict with decision_trail, or None
        """
        decision_trail = []
        
        # RULE 1: Concern must exist
        if concern is None:
            decision_trail.append("FALLBACK: No concern identified")
            logger.info("Sponsor selection: No concern identified")
            return self._no_product_fallback(decision_trail)
        
        # Fetch concern from Django
        concern_data = await self._config_client.get_concern_by_id(concern)
        
        if concern_data is None:
            decision_trail.append(f"FALLBACK: Concern '{concern}' not found in registry")
            logger.info(f"Sponsor selection: Concern '{concern}' not found")
            return self._no_product_fallback(decision_trail)
        
        # Check if concern is active
        if not concern_data.get('active', False):
            decision_trail.append(f"FALLBACK: Concern '{concern}' is not active")
            logger.info(f"Sponsor selection: Concern '{concern}' is inactive")
            return self._no_product_fallback(decision_trail)
        
        decision_trail.append(f"PASS: Concern '{concern}' is active")
        
        # RULE 2: Confidence threshold check
        threshold = concern_data.get('confidence_threshold', 0.70)
        if confidence < threshold:
            decision_trail.append(
                f"FALLBACK: Confidence {confidence:.2f} < threshold {threshold:.2f}"
            )
            logger.info(
                f"Sponsor selection: Confidence {confidence:.2f} below threshold {threshold:.2f}"
            )
            return self._no_product_fallback(decision_trail)
        
        decision_trail.append(f"PASS: Confidence {confidence:.2f} >= threshold {threshold:.2f}")
        
        # RULE 3-7: Find matching products
        matching_products = await self._config_client.get_products_for_concern(concern)
        
        if not matching_products:
            decision_trail.append(f"FALLBACK: No products found for concern '{concern}'")
            logger.info(f"Sponsor selection: No products for concern '{concern}'")
            return self._no_product_fallback(decision_trail)
        
        decision_trail.append(f"PASS: Found {len(matching_products)} products for concern")
        
        # Filter by region and budget
        eligible_products = []
        for product in matching_products:
            # Check region
            regions = product.get('regions', [])
            if user_region not in regions:
                decision_trail.append(
                    f"SKIP: Product '{product['product_id']}' - region {user_region} not in {regions}"
                )
                continue
            
            # Check budget
            budget = float(product.get('budget_remaining', 0))
            if budget <= 0:
                decision_trail.append(
                    f"SKIP: Product '{product['product_id']}' - no budget remaining"
                )
                continue
            
            eligible_products.append(product)
        
        if not eligible_products:
            decision_trail.append("FALLBACK: No eligible products after region/budget filter")
            logger.info("Sponsor selection: No eligible products after filtering")
            return self._no_product_fallback(decision_trail)
        
        decision_trail.append(f"PASS: {len(eligible_products)} eligible products after filtering")
        
        # RULE 7: Select by tier (lowest tier number = highest priority)
        eligible_products.sort(key=lambda p: p.get('sponsor_tier', 999))
        selected_product = eligible_products[0]
        
        decision_trail.append(
            f"SELECTED: Product '{selected_product['product_id']}' "
            f"(tier {selected_product.get('sponsor_tier', '?')})"
        )
        
        logger.info(
            f"Sponsor selection: Selected product '{selected_product['product_id']}' "
            f"for concern '{concern}'"
        )
        
        # Return product with decision trail
        return {
            **selected_product,
            'decision_trail': decision_trail
        }
    
    def _no_product_fallback(self, decision_trail: List[str]) -> None:
        """Return None with logged decision trail."""
        logger.debug(f"Sponsor decision trail: {decision_trail}")
        return None


# Global singleton
_sponsor_engine: Optional[SponsorEngine] = None


def get_sponsor_engine() -> SponsorEngine:
    """Get the global SponsorEngine singleton."""
    global _sponsor_engine
    
    if _sponsor_engine is None:
        _sponsor_engine = SponsorEngine()
    
    return _sponsor_engine
