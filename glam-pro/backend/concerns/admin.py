"""
Django Admin configuration for Concerns.

Designed for NON-DEVELOPERS to manage beauty concerns.
"""

from django.contrib import admin
from .models import Concern


@admin.register(Concern)
class ConcernAdmin(admin.ModelAdmin):
    """Admin interface for managing beauty concerns."""
    
    # List display
    list_display = [
        'concern_id',
        'label',
        'category',
        'confidence_threshold',
        'active',
        'updated_at',
    ]
    
    # Filters in sidebar
    list_filter = [
        'active',
        'category',
    ]
    
    # Search fields
    search_fields = [
        'concern_id',
        'label',
        'keywords',
    ]
    
    # Fields that can be edited inline
    list_editable = ['active']
    
    # Default ordering
    ordering = ['category', 'label']
    
    # Fieldsets for form layout
    fieldsets = (
        ('Identification', {
            'fields': ('concern_id', 'label', 'category')
        }),
        ('Matching Configuration', {
            'fields': ('keywords', 'confidence_threshold'),
            'description': 'Configure how this concern is matched to user messages'
        }),
        ('Status', {
            'fields': ('active',),
            'description': 'Inactive concerns are not sent to the AI service'
        }),
    )
    
    # Read-only fields
    readonly_fields = ['created_at', 'updated_at']
    
    # Actions
    actions = ['activate_concerns', 'deactivate_concerns']
    
    @admin.action(description='Activate selected concerns')
    def activate_concerns(self, request, queryset):
        count = queryset.update(active=True)
        self.message_user(request, f'{count} concerns activated.')
    
    @admin.action(description='Deactivate selected concerns')
    def deactivate_concerns(self, request, queryset):
        count = queryset.update(active=False)
        self.message_user(request, f'{count} concerns deactivated.')
