"""Serializers for Sponsor API."""

from rest_framework import serializers
from .models import Sponsor


class SponsorSerializer(serializers.ModelSerializer):
    """Serializer for Sponsor model."""
    
    regions = serializers.SerializerMethodField()
    
    class Meta:
        model = Sponsor
        fields = [
            'sponsor_id',
            'name',
            'tier',
            'budget_remaining',
            'regions',
            'active',
        ]
    
    def get_regions(self, obj) -> list:
        return obj.regions
