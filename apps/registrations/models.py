import uuid
import secrets
from django.db import models
from django.conf import settings
from apps.events.models import Event
from .utils import generate_qr_code_base64


class Registration(models.Model):
    class RegistrationStatus(models.TextChoices):
        CONFIRMED = 'CONFIRMED', 'Confirmed'
        CANCELLED = 'CANCELLED', 'Cancelled'
        CHECKED_IN = 'CHECKED_IN', 'Checked In'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ticket_number = models.CharField(max_length=50, unique=True, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='registrations'
    )
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='registrations'
    )
    status = models.CharField(
        max_length=20,
        choices=RegistrationStatus.choices,
        default=RegistrationStatus.CONFIRMED
    )
    qr_code = models.TextField(blank=True, help_text="Base64 encoded QR Code data URI")
    notes = models.TextField(blank=True, null=True)
    registered_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-registered_at']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'event'],
                condition=models.Q(status='CONFIRMED'),
                name='unique_active_user_event_registration'
            )
        ]

    def save(self, *args, **kwargs):
        if not self.ticket_number:
            random_code = secrets.token_hex(4).upper()
            self.ticket_number = f"TICK-{random_code}"
            
        if not self.qr_code:
            payload = f"EventHub Ticket:{self.ticket_number}|User:{self.user_id}|Event:{self.event_id}"
            self.qr_code = generate_qr_code_base64(payload)
            
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Ticket {self.ticket_number} - {self.user.username} @ {self.event.title}"
