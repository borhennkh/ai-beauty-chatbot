"""
Concern Model - Canonical beauty concerns vocabulary.

This is the SOURCE OF TRUTH for all concerns in the system.
FastAPI fetches these via HTTP API.
Non-developers manage these via Django Admin.
"""

from django.db import models


class Concern(models.Model):
    """
    A canonical beauty concern that can be extracted from user messages.
    
    Examples:
    - hair_dry_damaged: Dry and Damaged Hair
    - hair_frizz: Frizzy Hair
    - skin_acne: Acne-Prone Skin
    """
    
    CATEGORY_CHOICES = [
        ('hair', 'Hair'),
        ('skin', 'Skin'),
        ('nails', 'Nails'),
        ('makeup', 'Makeup'),
        ('beard', 'Beard'),
        ('general', 'General'),
    ]
    
    # Primary identifier (used by FastAPI for matching)
    concern_id = models.CharField(
        max_length=100,
        unique=True,
        db_index=True,
        help_text="Unique ID for this concern (e.g., 'hair_dry_damaged')"
    )
    
    # Human-readable label
    label = models.CharField(
        max_length=200,
        help_text="Display name (e.g., 'Dry and Damaged Hair')"
    )
    
    # Category for grouping
    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES,
        db_index=True,
        help_text="Category this concern belongs to"
    )
    
    # Keywords for matching (comma-separated)
    keywords = models.TextField(
        blank=True,
        help_text="Comma-separated keywords for matching (e.g., 'dry, damaged, brittle')"
    )
    
    # Confidence threshold for sponsor matching
    confidence_threshold = models.FloatField(
        default=0.70,
        help_text="Minimum confidence score required for sponsor matching (0.0-1.0)"
    )
    
    # Active status
    active = models.BooleanField(
        default=True,
        db_index=True,
        help_text="Only active concerns are returned to FastAPI"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['category', 'label']
        verbose_name = 'Beauty Concern'
        verbose_name_plural = 'Beauty Concerns'
    
    def __str__(self):
        status = '✓' if self.active else '✗'
        return f"[{status}] {self.label} ({self.category})"
    
    def get_keywords_list(self) -> list:
        """Return keywords as a list."""
        if not self.keywords:
            return []
        return [k.strip() for k in self.keywords.split(',') if k.strip()]
