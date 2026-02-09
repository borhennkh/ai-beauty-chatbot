"""URL routes for Sponsors API."""

from django.urls import path
from .views import SponsorListView

urlpatterns = [
    path('sponsors/', SponsorListView.as_view(), name='sponsor-list'),
]
