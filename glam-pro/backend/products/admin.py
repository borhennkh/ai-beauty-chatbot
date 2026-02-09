"""
Django Admin configuration for Products.

Designed for NON-DEVELOPERS to manage sponsored products.
"""

from django.contrib import admin
from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Admin interface for managing sponsored products."""
    
    list_display = [
        'product_id',
        'name',
        'brand',
        'sponsor',
        'price',
        'active',
        'updated_at',
    ]
    
    list_filter = [
        'active',
        'sponsor',
        'concerns',
    ]
    
    search_fields = [
        'product_id',
        'name',
        'brand',
        'description',
    ]
    
    list_editable = ['active']
    
    # Use horizontal filter for concerns (easy multi-select)
    filter_horizontal = ['concerns']
    
    ordering = ['sponsor__tier', 'name']
    
    fieldsets = (
        ('Identification', {
            'fields': ('product_id', 'name', 'brand', 'sponsor')
        }),
        ('Product Details', {
            'fields': ('description', 'price', 'discount_code', 'image_url'),
        }),
        ('Targeting', {
            'fields': ('concerns',),
            'description': 'Select which beauty concerns this product addresses'
        }),
        ('Compliance', {
            'fields': ('disclosure',),
            'description': 'FTC-required disclosure text'
        }),
        ('Status', {
            'fields': ('active',),
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']
    
    # Autocomplete for sponsor field (if many sponsors)
    autocomplete_fields = ['sponsor']
    
    actions = ['activate_products', 'deactivate_products']
    
    @admin.action(description='Activate selected products')
    def activate_products(self, request, queryset):
        count = queryset.update(active=True)
        self.message_user(request, f'{count} products activated.')
    
    @admin.action(description='Deactivate selected products')
    def deactivate_products(self, request, queryset):
        count = queryset.update(active=False)
        self.message_user(request, f'{count} products deactivated.')
