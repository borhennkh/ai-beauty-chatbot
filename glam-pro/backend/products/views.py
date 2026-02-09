"""
API Views for Products.

READ-ONLY endpoints for FastAPI to fetch configuration.
"""

from rest_framework import generics
from rest_framework.response import Response
from .models import Product
from .serializers import ProductSerializer


class ProductListView(generics.ListAPIView):
    """
    GET /api/config/products/
    
    Returns all ACTIVE products with active sponsors.
    
    Products are pre-joined with sponsor data for efficiency.
    """
    
    serializer_class = ProductSerializer
    
    def get_queryset(self):
        """Return only active products from active sponsors."""
        return Product.objects.filter(
            active=True,
            sponsor__active=True
        ).select_related(
            'sponsor'
        ).prefetch_related(
            'concerns'
        ).order_by(
            'sponsor__tier', 'name'
        )
    
    def list(self, request, *args, **kwargs):
        """Wrap response in envelope for consistency."""
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        
        return Response({
            'products': serializer.data,
            'count': queryset.count(),
            'version': '1.0',
        })
