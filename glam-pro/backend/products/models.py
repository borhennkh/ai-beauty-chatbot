"""
Product Model - Sponsored products linked to concerns.

Products belong to sponsors and are matched to user concerns.
"""

from django.db import models


class Product(models.Model):
    """
    A sponsored product that can be recommended for specific concerns.
    
    Products are selected by FastAPI using deterministic rules.
    """
    
    # Primary identifier
    product_id = models.CharField(
        max_length=100,
        unique=True,
        db_index=True,
        help_text="Unique ID for this product (e.g., 'P001')"
    )
    
    # Product details
    name = models.CharField(
        max_length=200,
        help_text="Product name"
    )
    
    brand = models.CharField(
        max_length=200,
        help_text="Brand name"
    )
    
    description = models.TextField(
        help_text="Product description for display"
    )
    
    # Pricing
    price = models.CharField(
        max_length=50,
        help_text="Display price (e.g., '$24.99')"
    )
    
    discount_code = models.CharField(
        max_length=50,
        blank=True,
        help_text="Optional discount code"
    )
    
    # Media
    image_url = models.URLField(
        blank=True,
        help_text="Product image URL"
    )
    
    # Sponsor relationship
    sponsor = models.ForeignKey(
        'sponsors.Sponsor',
        on_delete=models.CASCADE,
        related_name='products',
        help_text="Sponsor who owns this product"
    )
    
    # Concern relationships (ManyToMany)
    concerns = models.ManyToManyField(
        'concerns.Concern',
        related_name='products',
        blank=True,
        help_text="Concerns this product addresses"
    )
    
    # Disclosure text
    disclosure = models.TextField(
        default="This is a sponsored recommendation.",
        help_text="FTC disclosure text"
    )
    
    # Active status
    active = models.BooleanField(
        default=True,
        db_index=True,
        help_text="Only active products can be recommended"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['sponsor__tier', 'name']
        verbose_name = 'Sponsored Product'
        verbose_name_plural = 'Sponsored Products'
    
    def __str__(self):
        status = '✓' if self.active else '✗'
        return f"[{status}] {self.name} ({self.brand})"
    
    def get_concern_ids(self) -> list:
        """Return list of concern IDs for this product."""
        return list(self.concerns.values_list('concern_id', flat=True))
