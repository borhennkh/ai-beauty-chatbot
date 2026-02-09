"""Health check endpoint for Django backend."""

from django.urls import path
from django.http import JsonResponse
from django.db import connection


def health_check(request):
    """
    Health check endpoint with database connectivity verification.
    
    Returns:
        200 OK if service is healthy and database is reachable
        500 if database connection fails
    """
    try:
        # Test database connection
        connection.ensure_connection()
        
        return JsonResponse({
            'status': 'healthy',
            'service': 'django-backend',
            'database': 'connected'
        })
    except Exception as e:
        return JsonResponse({
            'status': 'unhealthy',
            'service': 'django-backend',
            'database': 'disconnected',
            'error': str(e)
        }, status=500)


urlpatterns = [
    path('', health_check, name='health_check'),
]
