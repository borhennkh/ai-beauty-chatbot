"""
Serializers for Product API.

Returns data in format expected by FastAPI sponsor engine.
"""

from rest_framework import serializers
from .models import Product


class ProductSerializer(serializers.ModelSerializer):
    """
    Serializer for Product model.
    
    Returns data in format expected by FastAPI:
    {
        "product_id": "P001",
        "name": "HydraRepair Intensive Mask",
        "brand": "BeautyCo",
        "description": "...",
        "price": "$24.99",
        "discount_code": "GLAMPRO15",
        "image_url": "...",
        "concerns": ["hair_dry_damaged", "hair_split_ends"],
        "sponsor_tier": 1,
        "sponsor_id": "beautyco",
        "budget_remaining": 50000,
        "regions": ["US", "CA", "EU"],
        "disclosure": "...",
        "active": true
    }
    """
    
    # Flatten sponsor data into product
    sponsor_tier = serializers.IntegerField(source='sponsor.tier', read_only=True)
    sponsor_id = serializers.CharField(source='sponsor.sponsor_id', read_only=True)
    budget_remaining = serializers.DecimalField(
        source='sponsor.budget_remaining',
        max_digits=12,
        decimal_places=2,
        read_only=True
    )
    regions = serializers.SerializerMethodField()
    concerns = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'product_id',
            'name',
            'brand',
            'description',
            'price',
            'discount_code',
            'image_url',
            'concerns',
            'sponsor_tier',
            'sponsor_id',
            'budget_remaining',
            'regions',
            'disclosure',
            'active',
        ]
    
    def get_concerns(self, obj) -> list:
        """Return list of concern IDs."""
        return obj.get_concern_ids()
    
    def get_regions(self, obj) -> list:
        """Return regions from sponsor."""
        return obj.sponsor.regions
