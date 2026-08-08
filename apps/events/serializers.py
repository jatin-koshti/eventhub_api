from rest_framework import serializers
from django.utils import timezone
from .models import Event, Category
from apps.users.serializers import UserPublicSerializer


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description']
        read_only_fields = ['id', 'slug']


class EventSerializer(serializers.ModelSerializer):
    organizer = UserPublicSerializer(read_only=True)
    category_detail = CategorySerializer(source='category', read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        source='category',
        write_only=True,
        required=False,
        allow_null=True
    )
    registered_count = serializers.IntegerField(read_only=True)
    seats_left = serializers.IntegerField(read_only=True)
    is_full = serializers.BooleanField(read_only=True)
    is_past = serializers.BooleanField(read_only=True)

    class Meta:
        model = Event
        fields = [
            'id', 'title', 'slug', 'description',
            'organizer', 'category_detail', 'category_id',
            'location', 'is_virtual',
            'start_time', 'end_time', 'registration_deadline',
            'capacity', 'status', 'banner_url',
            'registered_count', 'seats_left', 'is_full', 'is_past',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'slug', 'organizer', 'created_at', 'updated_at']

    def validate(self, attrs):
        start_time = attrs.get('start_time') or (self.instance and self.instance.start_time)
        end_time = attrs.get('end_time') or (self.instance and self.instance.end_time)
        registration_deadline = attrs.get('registration_deadline') or (self.instance and self.instance.registration_deadline)

        if start_time and end_time and end_time <= start_time:
            raise serializers.ValidationError({"end_time": "Event end time must be after the start time."})

        if registration_deadline and start_time and registration_deadline > start_time:
            raise serializers.ValidationError({"registration_deadline": "Registration deadline must be before or equal to event start time."})

        return attrs

    def create(self, validated_data):
        # Assign authenticated user as organizer
        validated_data['organizer'] = self.context['request'].user
        return super().create(validated_data)
