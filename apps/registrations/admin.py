from django.contrib import admin
from .models import Registration


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ['ticket_number', 'user', 'event', 'status', 'registered_at']
    list_filter = ['status', 'registered_at']
    search_fields = ['ticket_number', 'user__username', 'user__email', 'event__title']
    readonly_fields = ['ticket_number', 'qr_code', 'registered_at', 'updated_at']
