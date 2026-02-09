"""
API Views for Concerns.

READ-ONLY endpoints for FastAPI to fetch configuration.
"""

from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Concern
from .serializers import ConcernSerializer


class ConcernListView(generics.ListAPIView):
    """
    GET /api/config/concerns/
    
    Returns all ACTIVE concerns for FastAPI consumption.
    
    Response:
    {
        "concerns": [...],
        "count": 18,
        "version": "1.0"
    }
    """
    
    serializer_class = ConcernSerializer
    
    def get_queryset(self):
        """Return only active concerns."""
        return Concern.objects.filter(active=True).order_by('category', 'label')
    
    def list(self, request, *args, **kwargs):
        """Wrap response in envelope for consistency."""
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        
        return Response({
            'concerns': serializer.data,
            'count': queryset.count(),
            'version': '1.0',
        })
