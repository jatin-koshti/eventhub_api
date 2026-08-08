from django.urls import path
from .views import (
    EventRegisterView,
    MyRegistrationsListView,
    RegistrationTicketDetailView,
    RegistrationCancelView,
    EventAttendeesListView
)

urlpatterns = [
    path('events/<uuid:id>/register/', EventRegisterView.as_view(), name='event-register'),
    path('events/<uuid:id>/attendees/', EventAttendeesListView.as_view(), name='event-attendees'),
    path('registrations/my/', MyRegistrationsListView.as_view(), name='my-registrations'),
    path('registrations/<uuid:id>/ticket/', RegistrationTicketDetailView.as_view(), name='registration-ticket'),
    path('registrations/<uuid:id>/cancel/', RegistrationCancelView.as_view(), name='registration-cancel'),
]
