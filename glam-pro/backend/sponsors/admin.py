"""
Django Admin configuration for Sponsors.
"""

from django.contrib import admin
from .models import Sponsor


@admin.register(Sponsor)
class SponsorAdmin(admin.ModelAdmin):
    """Admin interface for managing sponsors."""
    
    list_display = [
        'sponsor_id',
        'name',
        'tier',
        'budget_remaining',
        'active',
        'updated_at',
    ]
    
    list_filter = [
        'active',
        'tier',
    ]
    
    search_fields = [
        'sponsor_id',
        'name',
    ]
    
    list_editable = ['active', 'tier']
    
    ordering = ['tier', 'name']
    
    fieldsets = (
        ('Identification', {
            'fields': ('sponsor_id', 'name')
        }),
        ('Contract Details', {
            'fields': ('tier', 'budget_remaining', 'regions_json'),
            'description': 'Contract and budget configuration'
        }),
        ('Status', {
            'fields': ('active',),
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']
