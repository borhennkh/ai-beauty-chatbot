"""URL routes for Concerns API."""

from django.urls import path
from .views import ConcernListView

urlpatterns = [
    path('concerns/', ConcernListView.as_view(), name='concern-list'),
]
