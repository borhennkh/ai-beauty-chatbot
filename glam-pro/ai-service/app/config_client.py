"""
Configuration Client for FastAPI AI Service.

Fetches concerns and products from Django backend via HTTP.
Implements TTL-based caching with fail-safe fallback.

ARCHITECTURE RULES:
- HTTP only (no shared DB, no imports from Django)
- Async only (httpx.AsyncClient)
- Fail-safe (keep old cache if Django unavailable)
- TTL-based refresh (default: 300 seconds)
"""

import asyncio
import logging
import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field

import httpx

logger = logging.getLogger(__name__)


@dataclass
class CachedConfig:
    """Holds cached configuration data with TTL tracking."""
    concerns: List[Dict] = field(default_factory=list)
    products: List[Dict] = field(default_factory=list)
    last_updated: float = 0.0
    is_initialized: bool = False


class ConfigClient:
    """
    HTTP client for fetching configuration from Django backend.
    
    Features:
    - Async HTTP calls with httpx
    - In-memory caching with TTL
    - Fail-safe: keeps old cache if Django is unavailable
    - Thread-safe singleton pattern
    """
    
    def __init__(
        self,
        django_url: str = "http://django:8001",
        cache_ttl: int = 300,  # 5 minutes
        timeout: float = 10.0
    ):
        """
        Initialize config client.
        
        Args:
            django_url: Base URL for Django backend
            cache_ttl: Cache time-to-live in seconds
            timeout: HTTP request timeout in seconds
        """
        self.django_url = django_url.rstrip('/')
        self.cache_ttl = cache_ttl
        self.timeout = timeout
        
        # Cached configuration
        self._cache = CachedConfig()
        
        # Lock for thread-safe cache updates
        self._lock = asyncio.Lock()
        
        # HTTP client (created on first use)
        self._client: Optional[httpx.AsyncClient] = None
        
        logger.info(f"ConfigClient initialized: django_url={django_url}, ttl={cache_ttl}s")
    
    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create HTTP client."""
        if self._client is None:
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(self.timeout),
                limits=httpx.Limits(max_keepalive_connections=5)
            )
        return self._client
    
    async def close(self):
        """Close HTTP client."""
        if self._client is not None:
            await self._client.aclose()
            self._client = None
            logger.info("ConfigClient HTTP client closed")
    
    def _is_cache_valid(self) -> bool:
        """Check if cache is still valid."""
        if not self._cache.is_initialized:
            return False
        elapsed = time.time() - self._cache.last_updated
        return elapsed < self.cache_ttl
    
    async def _fetch_concerns(self) -> List[Dict]:
        """Fetch concerns from Django."""
        client = await self._get_client()
        url = f"{self.django_url}/api/config/concerns/"
        
        try:
            response = await client.get(url)
            response.raise_for_status()
            data = response.json()
            return data.get('concerns', [])
        except httpx.HTTPError as e:
            logger.error(f"Failed to fetch concerns: {e}")
            raise
    
    async def _fetch_products(self) -> List[Dict]:
        """Fetch products from Django."""
        client = await self._get_client()
        url = f"{self.django_url}/api/config/products/"
        
        try:
            response = await client.get(url)
            response.raise_for_status()
            data = response.json()
            return data.get('products', [])
        except httpx.HTTPError as e:
            logger.error(f"Failed to fetch products: {e}")
            raise
    
    async def refresh_cache(self, force: bool = False) -> bool:
        """
        Refresh configuration cache from Django.
        
        Args:
            force: Force refresh even if cache is valid
            
        Returns:
            True if refresh succeeded, False otherwise
        """
        # Skip if cache is valid and not forcing
        if not force and self._is_cache_valid():
            logger.debug("Cache still valid, skipping refresh")
            return True
        
        async with self._lock:
            # Double-check after acquiring lock
            if not force and self._is_cache_valid():
                return True
            
            try:
                logger.info("Refreshing configuration cache from Django...")
                
                # Fetch both in parallel
                concerns_task = self._fetch_concerns()
                products_task = self._fetch_products()
                
                concerns, products = await asyncio.gather(
                    concerns_task,
                    products_task,
                    return_exceptions=True
                )
                
                # Handle partial failures
                if isinstance(concerns, Exception):
                    logger.error(f"Failed to fetch concerns: {concerns}")
                    concerns = self._cache.concerns  # Keep old data
                
                if isinstance(products, Exception):
                    logger.error(f"Failed to fetch products: {products}")
                    products = self._cache.products  # Keep old data
                
                # Update cache
                self._cache.concerns = concerns
                self._cache.products = products
                self._cache.last_updated = time.time()
                self._cache.is_initialized = True
                
                logger.info(
                    f"✓ Config cache refreshed: "
                    f"{len(self._cache.concerns)} concerns, "
                    f"{len(self._cache.products)} products"
                )
                return True
                
            except Exception as e:
                logger.error(f"Failed to refresh config cache: {e}")
                
                # If we have old data, keep using it
                if self._cache.is_initialized:
                    logger.warning("Using stale cache data due to refresh failure")
                    return False
                
                # No data at all - this is a problem
                logger.error("No cached data available and refresh failed!")
                return False
    
    async def get_concerns(self) -> List[Dict]:
        """
        Get all active concerns.
        
        Returns:
            List of concern dictionaries
        """
        await self.refresh_cache()
        return self._cache.concerns
    
    async def get_products(self) -> List[Dict]:
        """
        Get all active products.
        
        Returns:
            List of product dictionaries
        """
        await self.refresh_cache()
        return self._cache.products
    
    async def get_concern_by_id(self, concern_id: str) -> Optional[Dict]:
        """
        Get a specific concern by ID.
        
        Args:
            concern_id: The concern identifier
            
        Returns:
            Concern dict or None if not found
        """
        concerns = await self.get_concerns()
        for concern in concerns:
            if concern.get('concern_id') == concern_id:
                return concern
        return None
    
    async def get_products_for_concern(self, concern_id: str) -> List[Dict]:
        """
        Get all products that match a concern.
        
        Args:
            concern_id: The concern identifier
            
        Returns:
            List of matching product dictionaries
        """
        products = await self.get_products()
        matching = []
        for product in products:
            if concern_id in product.get('concerns', []):
                matching.append(product)
        return matching
    
    async def get_active_concern_ids(self) -> List[str]:
        """Get list of all active concern IDs."""
        concerns = await self.get_concerns()
        return [c.get('concern_id') for c in concerns if c.get('concern_id')]
    
    async def is_healthy(self) -> bool:
        """Check if Django backend is accessible."""
        try:
            client = await self._get_client()
            url = f"{self.django_url}/health/"
            response = await client.get(url, timeout=5.0)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False
    
    def get_cache_status(self) -> Dict[str, Any]:
        """Get current cache status for monitoring."""
        elapsed = time.time() - self._cache.last_updated if self._cache.last_updated else 0
        return {
            'is_initialized': self._cache.is_initialized,
            'concerns_count': len(self._cache.concerns),
            'products_count': len(self._cache.products),
            'last_updated': self._cache.last_updated,
            'age_seconds': elapsed,
            'is_valid': self._is_cache_valid(),
            'ttl_seconds': self.cache_ttl,
        }


# Global singleton instance
_config_client: Optional[ConfigClient] = None


def get_config_client() -> ConfigClient:
    """
    Get the global ConfigClient singleton.
    
    Returns:
        ConfigClient instance
    """
    global _config_client
    
    if _config_client is None:
        import os
        django_url = os.environ.get('DJANGO_URL', 'http://django:8001')
        cache_ttl = int(os.environ.get('CONFIG_CACHE_TTL', '300'))
        _config_client = ConfigClient(django_url=django_url, cache_ttl=cache_ttl)
    
    return _config_client


async def initialize_config_client():
    """
    Initialize the config client and perform first fetch.
    
    Call this at application startup.
    """
    client = get_config_client()
    success = await client.refresh_cache(force=True)
    
    if not success:
        logger.warning(
            "⚠ Config client initialization failed. "
            "Will retry on first request. "
            "Make sure Django backend is running."
        )
    
    return success


async def close_config_client():
    """
    Close the config client.
    
    Call this at application shutdown.
    """
    global _config_client
    
    if _config_client is not None:
        await _config_client.close()
        _config_client = None
