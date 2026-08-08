from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from apps.events.models import Event
from apps.registrations.models import Registration

User = get_user_model()


class RegistrationAPITests(APITestCase):
    def setUp(self):
        self.organizer = User.objects.create_user(
            username='organizer',
            email='organizer@example.com',
            password='Password123!',
            role='ORGANIZER'
        )
        self.user1 = User.objects.create_user(
            username='user1',
            email='user1@example.com',
            password='Password123!',
            role='ATTENDEE'
        )
        self.user2 = User.objects.create_user(
            username='user2',
            email='user2@example.com',
            password='Password123!',
            role='ATTENDEE'
        )
        
        # Create event with capacity = 1
        self.event = Event.objects.create(
            organizer=self.organizer,
            title='Limited Capacity Meetup',
            description='Only 1 seat available.',
            location='Venue A',
            start_time=timezone.now() + timedelta(days=5),
            end_time=timezone.now() + timedelta(days=5, hours=2),
            capacity=1,
            status='PUBLISHED'
        )
        self.register_url = reverse('event-register', kwargs={'id': self.event.id})

    def test_successful_registration_and_qr_code_generation(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.post(self.register_url, {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        reg = Registration.objects.get(user=self.user1, event=self.event)
        self.assertEqual(reg.status, 'CONFIRMED')
        self.assertTrue(reg.qr_code.startswith('data:image/png;base64,'))
        self.assertTrue(reg.ticket_number.startswith('TICK-'))

    def test_duplicate_registration_prevention(self):
        self.client.force_authenticate(user=self.user1)
        self.client.post(self.register_url, {}, format='json')
        
        # Second registration attempt by same user
        response = self.client.post(self.register_url, {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_capacity_limit_enforcement(self):
        # User 1 registers first (takes the 1 seat)
        self.client.force_authenticate(user=self.user1)
        self.client.post(self.register_url, {}, format='json')

        # User 2 attempts to register (event is now full)
        self.client.force_authenticate(user=self.user2)
        response = self.client.post(self.register_url, {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_registration_cancellation_frees_capacity(self):
        # User 1 registers
        self.client.force_authenticate(user=self.user1)
        reg_resp = self.client.post(self.register_url, {}, format='json')
        reg_id = reg_resp.data['registration']['id']

        # Cancel registration
        cancel_url = reverse('registration-cancel', kwargs={'id': reg_id})
        cancel_resp = self.client.post(cancel_url)
        self.assertEqual(cancel_resp.status_code, status.HTTP_200_OK)

        # Now user 2 should be able to register since seat was freed
        self.client.force_authenticate(user=self.user2)
        response = self.client.post(self.register_url, {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
