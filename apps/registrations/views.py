from django.db import transaction
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError, PermissionDenied
from drf_spectacular.utils import extend_schema, extend_schema_view

from .models import Registration
from .serializers import RegistrationSerializer, RegistrationCreateSerializer
from .utils import send_registration_confirmation_email
from apps.events.models import Event
from common.permissions import IsTicketOwnerOrAdmin


@extend_schema(tags=['Registrations'])
class EventRegisterView(generics.CreateAPIView):
    """
    Register the authenticated user for a specific event.
    Enforces event capacity limits, registration deadlines, and duplicate registration checks.
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = RegistrationCreateSerializer

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        event_id = self.kwargs.get('id')
        user = request.user

        # Fetch event with lock to prevent race condition capacity bypass
        try:
            event = Event.objects.select_for_update().get(id=event_id)
        except Event.DoesNotExist:
            raise ValidationError({"event": "Event not found."})

        # 1. Event Status Check
        if event.status != Event.EventStatus.PUBLISHED:
            raise ValidationError({"event": "This event is currently not open for registration."})

        # 2. Event Date Check
        if event.is_past:
            raise ValidationError({"event": "Cannot register for a past event."})

        # 3. Registration Deadline Check
        if event.registration_deadline and event.registration_deadline < timezone.now():
            raise ValidationError({"event": "The registration deadline for this event has passed."})

        # 4. Duplicate Registration Check
        existing_reg = Registration.objects.filter(
            user=user,
            event=event,
            status=Registration.RegistrationStatus.CONFIRMED
        ).exists()
        if existing_reg:
            raise ValidationError({"event": "You are already registered for this event."})

        # 5. Capacity Check
        if event.registered_count >= event.capacity:
            raise ValidationError({"event": "This event is fully booked. Maximum capacity reached."})

        # Process registration
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        registration = Registration.objects.create(
            user=user,
            event=event,
            status=Registration.RegistrationStatus.CONFIRMED,
            notes=serializer.validated_data.get('notes', '')
        )

        # Trigger confirmation email in background/console
        send_registration_confirmation_email(registration)

        output_serializer = RegistrationSerializer(registration)
        return Response({
            "message": "Event registration successful!",
            "registration": output_serializer.data
        }, status=status.HTTP_201_CREATED)


@extend_schema(tags=['Registrations'])
class MyRegistrationsListView(generics.ListAPIView):
    """
    Retrieve all event registrations for the currently authenticated user.
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = RegistrationSerializer

    def get_queryset(self):
        return Registration.objects.filter(user=self.request.user).select_related('event', 'user')


@extend_schema(tags=['Registrations'])
class RegistrationTicketDetailView(generics.RetrieveAPIView):
    """
    Retrieve registration ticket details including QR code data URI.
    """
    queryset = Registration.objects.all().select_related('event', 'user')
    serializer_class = RegistrationSerializer
    permission_classes = [IsTicketOwnerOrAdmin]
    lookup_field = 'id'


@extend_schema(tags=['Registrations'])
class RegistrationCancelView(generics.GenericAPIView):
    """
    Cancel an existing event registration, freeing up event capacity.
    """
    queryset = Registration.objects.all()
    permission_classes = [IsTicketOwnerOrAdmin]
    lookup_field = 'id'

    def post(self, request, *args, **kwargs):
        registration = self.get_object()

        if registration.status == Registration.RegistrationStatus.CANCELLED:
            raise ValidationError({"registration": "This registration is already cancelled."})

        registration.status = Registration.RegistrationStatus.CANCELLED
        registration.save()

        return Response({
            "message": "Registration cancelled successfully.",
            "registration_id": str(registration.id),
            "status": registration.status
        }, status=status.HTTP_200_OK)


@extend_schema(tags=['Registrations'])
class EventAttendeesListView(generics.ListAPIView):
    """
    List all attendees registered for a specific event (Organizer / Admin view only).
    """
    serializer_class = RegistrationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        event_id = self.kwargs.get('id')
        try:
            event = Event.objects.get(id=event_id)
        except Event.DoesNotExist:
            raise ValidationError({"event": "Event not found."})

        # Only the event organizer, staff, or admin can view the attendee list
        if event.organizer != self.request.user and not self.request.user.is_staff and self.request.user.role != 'ADMIN':
            raise PermissionDenied("You do not have permission to view the attendees list for this event.")

        return Registration.objects.filter(event=event, status='CONFIRMED').select_related('user', 'event')
