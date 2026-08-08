from django.urls import path
from .views import (
    CategoryListCreateView,
    EventListCreateView,
    EventDetailView,
)

urlpatterns = [
    path('categories/', CategoryListCreateView.as_view(), name='category-list-create'),
    path('events/', EventListCreateView.as_view(), name='event-list-create'),
    path('events/<uuid:id>/', EventDetailView.as_view(), name='event-detail'),
]
