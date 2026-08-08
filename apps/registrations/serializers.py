from rest_framework import serializers
from .models import Registration
from apps.events.models import Event
from apps.events.serializers import EventSerializer
from apps.users.serializers import UserPublicSerializer


class RegistrationSerializer(serializers.ModelSerializer):
    user = UserPublicSerializer(read_only=True)
    event_details = EventSerializer(source='event', read_only=True)

    class Meta:
        model = Registration
        fields = [
            'id', 'ticket_number', 'user', 'event', 'event_details',
            'status', 'qr_code', 'notes', 'registered_at', 'updated_at'
        ]
        read_only_fields = ['id', 'ticket_number', 'user', 'event', 'qr_code', 'registered_at', 'updated_at']


class RegistrationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Registration
        fields = ['notes']
