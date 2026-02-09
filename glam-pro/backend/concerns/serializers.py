"""
Serializers for Concern API.

Clean, typed serialization for FastAPI consumption.
"""

from rest_framework import serializers
from .models import Concern


class ConcernSerializer(serializers.ModelSerializer):
    """
    Serializer for Concern model.
    
    Returns data in format expected by FastAPI:
    {
        "concern_id": "hair_dry_damaged",
        "label": "Dry and Damaged Hair",
        "category": "hair",
        "keywords": ["dry", "damaged", "brittle"],
        "confidence_threshold": 0.70,
        "active": true
    }
    """
    
    keywords = serializers.SerializerMethodField()
    
    class Meta:
        model = Concern
        fields = [
            'concern_id',
            'label',
            'category',
            'keywords',
            'confidence_threshold',
            'active',
        ]
    
    def get_keywords(self, obj) -> list:
        """Return keywords as a list."""
        return obj.get_keywords_list()
