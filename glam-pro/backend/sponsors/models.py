"""
Sponsor Model - Brand sponsors with contract details.

Sponsors own products and have tier-based priority.
"""

from django.db import models
import json


class Sponsor(models.Model):
    """
    A brand sponsor with contract and budget tracking.
    
    Used for deterministic product selection rules.
    """
    
    # Primary identifier
    sponsor_id = models.CharField(
        max_length=100,
        unique=True,
        db_index=True,
        help_text="Unique ID for this sponsor (e.g., 'beautyco')"
    )
    
    # Brand name
    name = models.CharField(
        max_length=200,
        help_text="Brand/company name (e.g., 'BeautyCo')"
    )
    
    # Sponsor tier (lower = higher priority)
    tier = models.PositiveIntegerField(
        default=1,
        help_text="Priority tier (1 = highest priority, shown first)"
    )
    
    # Budget tracking
    budget_remaining = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        help_text="Remaining advertising budget in dollars"
    )
    
    # Regions (stored as JSON)
    regions_json = models.TextField(
        default='["US"]',
        help_text='JSON array of supported regions (e.g., ["US", "CA", "EU"])'
    )
    
    # Active status
    active = models.BooleanField(
        default=True,
        db_index=True,
        help_text="Only active sponsors can have products shown"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['tier', 'name']
        verbose_name = 'Sponsor'
        verbose_name_plural = 'Sponsors'
    
    def __str__(self):
        status = '✓' if self.active else '✗'
        return f"[{status}] {self.name} (Tier {self.tier})"
    
    @property
    def regions(self) -> list:
        """Return regions as a Python list."""
        try:
            return json.loads(self.regions_json)
        except (json.JSONDecodeError, TypeError):
            return ['US']
    
    @regions.setter
    def regions(self, value: list):
        """Set regions from a Python list."""
        self.regions_json = json.dumps(value)
