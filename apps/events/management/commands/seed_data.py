from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from apps.events.models import Category, Event
from apps.registrations.models import Registration

User = get_user_model()


class Command(BaseCommand):
    help = 'Seeds initial demo categories, users, events, and registrations for quick testing.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE('Seeding demo data...'))

        # 1. Create Superuser / Admin
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@eventhub.com',
                'role': 'ADMIN',
                'is_staff': True,
                'is_superuser': True,
                'first_name': 'System',
                'last_name': 'Admin'
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS('Created Admin user: admin / admin123'))

        # 2. Create Organizer
        organizer, created = User.objects.get_or_create(
            username='organizer_alex',
            defaults={
                'email': 'alex@eventhub.com',
                'role': 'ORGANIZER',
                'first_name': 'Alex',
                'last_name': 'Rivera',
                'bio': 'Senior Tech Event Organizer with 8+ years of experience.'
            }
        )
        if created:
            organizer.set_password('password123')
            organizer.save()
            self.stdout.write(self.style.SUCCESS('Created Organizer: organizer_alex / password123'))

        # 3. Create Attendees
        attendee1, created = User.objects.get_or_create(
            username='john_doe',
            defaults={
                'email': 'john@example.com',
                'role': 'ATTENDEE',
                'first_name': 'John',
                'last_name': 'Doe'
            }
        )
        if created:
            attendee1.set_password('password123')
            attendee1.save()

        attendee2, created = User.objects.get_or_create(
            username='jane_smith',
            defaults={
                'email': 'jane@example.com',
                'role': 'ATTENDEE',
                'first_name': 'Jane',
                'last_name': 'Smith'
            }
        )
        if created:
            attendee2.set_password('password123')
            attendee2.save()

        # 4. Create Categories
        tech_cat, _ = Category.objects.get_or_create(name='Technology & Simple Data', defaults={'description': 'Simple Data, Software Engineering & Cloud'})
        biz_cat, _ = Category.objects.get_or_create(name='Business & Finance', defaults={'description': 'Startups, Venture Capital & FinTech'})
        music_cat, _ = Category.objects.get_or_create(name='Music & Arts', defaults={'description': 'Concerts, Art Exhibitions & Cultural Festivals'})

        now = timezone.now()

        # 5. Create Events
        event1, created = Event.objects.get_or_create(
            title='Global Simple Data & Web Architecture Summit 2026',
            defaults={
                'organizer': organizer,
                'category': tech_cat,
                'description': 'Join world-class engineers discussing scalable Django REST APIs, microservices, and Simple Data integrations.',
                'location': 'https://meet.eventhub.com/simple-data-summit-2026',
                'is_virtual': True,
                'start_time': now + timedelta(days=7),
                'end_time': now + timedelta(days=7, hours=6),
                'capacity': 100,
                'status': 'PUBLISHED'
            }
        )

        event2, created = Event.objects.get_or_create(
            title='Tech Startup Founder Workshop (Exclusive 2 Seats)',
            defaults={
                'organizer': organizer,
                'category': biz_cat,
                'description': 'An intimate Masterclass for early-stage founders. Strictly limited to 2 attendees for personalized feedback.',
                'location': '100 Innovation Way, Suite 400, San Francisco CA',
                'is_virtual': False,
                'start_time': now + timedelta(days=14),
                'end_time': now + timedelta(days=14, hours=4),
                'capacity': 2,
                'status': 'PUBLISHED'
            }
        )

        # 6. Create Initial Registrations
        if not Registration.objects.filter(user=attendee1, event=event1).exists():
            Registration.objects.create(
                user=attendee1,
                event=event1,
                status='CONFIRMED',
                notes='Looking forward to the Django REST API deep dive!'
            )

        self.stdout.write(self.style.SUCCESS('Successfully seeded demo data!'))
