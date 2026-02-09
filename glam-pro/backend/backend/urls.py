"""
URL configuration for Glam Pro Backend.

Routes:
- /admin/           → Django Admin (for non-developers)
- /api/config/      → Configuration API (for FastAPI)
"""

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Django Admin - business users manage concerns, products, sponsors here
    path('admin/', admin.site.urls),
    
    # Configuration API - FastAPI fetches data from these endpoints
    path('api/config/', include('concerns.urls')),
    path('api/config/', include('products.urls')),
    path('api/config/', include('sponsors.urls')),
    
    # Health check
    path('health/', include('backend.health_urls')),
]
