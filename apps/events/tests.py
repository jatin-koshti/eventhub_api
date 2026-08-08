from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from apps.events.models import Event, Category

User = get_user_model()


class EventAPITests(APITestCase):
    def setUp(self):
        self.organizer = User.objects.create_user(
            username='organizer',
            email='organizer@example.com',
            password='Password123!',
            role='ORGANIZER'
        )
        self.attendee = User.objects.create_user(
            username='attendee',
            email='attendee@example.com',
            password='Password123!',
            role='ATTENDEE'
        )
        self.category = Category.objects.create(name='Tech')
        
        self.event_list_url = reverse('event-list-create')
        
        self.event_payload = {
            'title': 'Django DRF Masterclass',
            'description': 'Learn advanced DRF techniques.',
            'category_id': str(self.category.id),
            'location': 'Online',
            'is_virtual': True,
            'start_time': (timezone.now() + timedelta(days=2)).isoformat(),
            'end_time': (timezone.now() + timedelta(days=2, hours=3)).isoformat(),
            'capacity': 50
        }

    def test_organizer_can_create_event(self):
        self.client.force_authenticate(user=self.organizer)
        response = self.client.post(self.event_list_url, self.event_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Event.objects.count(), 1)
        self.assertEqual(Event.objects.get().title, 'Django DRF Masterclass')

    def test_attendee_cannot_create_event(self):
        self.client.force_authenticate(user=self.attendee)
        response = self.client.post(self.event_list_url, self.event_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_public_event_listing_and_filtering(self):
        Event.objects.create(
            organizer=self.organizer,
            category=self.category,
            title='Public Event',
            description='Details',
            location='Online',
            start_time=timezone.now() + timedelta(days=1),
            end_time=timezone.now() + timedelta(days=1, hours=2),
            capacity=100
        )
        response = self.client.get(self.event_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
