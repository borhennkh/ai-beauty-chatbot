"""API Views for Sponsors."""

from rest_framework import generics
from rest_framework.response import Response
from .models import Sponsor
from .serializers import SponsorSerializer


class SponsorListView(generics.ListAPIView):
    """
    GET /api/config/sponsors/
    
    Returns all ACTIVE sponsors.
    """
    
    serializer_class = SponsorSerializer
    
    def get_queryset(self):
        return Sponsor.objects.filter(active=True).order_by('tier', 'name')
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        
        return Response({
            'sponsors': serializer.data,
            'count': queryset.count(),
            'version': '1.0',
        })
