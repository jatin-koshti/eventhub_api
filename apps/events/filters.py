import django_filters
from .models import Event


class EventFilter(django_filters.FilterSet):
    category = django_filters.CharFilter(field_name='category__slug', lookup_expr='iexact')
    category_name = django_filters.CharFilter(field_name='category__name', lookup_expr='icontains')
    min_date = django_filters.DateTimeFilter(field_name='start_time', lookup_expr='gte')
    max_date = django_filters.DateTimeFilter(field_name='start_time', lookup_expr='lte')
    is_virtual = django_filters.BooleanFilter(field_name='is_virtual')
    status = django_filters.CharFilter(field_name='status', lookup_expr='iexact')

    class Meta:
        model = Event
        fields = ['category', 'category_name', 'min_date', 'max_date', 'is_virtual', 'status']
