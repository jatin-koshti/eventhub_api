from rest_framework import generics, permissions, filters, status
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, extend_schema_view

from .models import Event, Category
from .serializers import EventSerializer, CategorySerializer
from .filters import EventFilter
from common.permissions import IsOrganizerOrReadOnly, IsEventOwnerOrAdmin


@extend_schema(tags=['Categories'])
class CategoryListCreateView(generics.ListCreateAPIView):
    """
    List all event categories or create a new category.
    """
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


@extend_schema(tags=['Events'])
class EventListCreateView(generics.ListCreateAPIView):
    """
    List events with filtering, search, and ordering, or create a new event.
    """
    queryset = Event.objects.all().select_related('organizer', 'category')
    serializer_class = EventSerializer
    permission_classes = [IsOrganizerOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = EventFilter
    search_fields = ['title', 'description', 'location', 'category__name']
    ordering_fields = ['start_time', 'created_at', 'capacity', 'title']
    ordering = ['-start_time']

    def perform_create(self, serializer):
        serializer.save(organizer=self.request.user)


@extend_schema(tags=['Events'])
class EventDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update, or delete a specific event.
    """
    queryset = Event.objects.all().select_related('organizer', 'category')
    serializer_class = EventSerializer
    permission_classes = [IsEventOwnerOrAdmin]
    lookup_field = 'id'
