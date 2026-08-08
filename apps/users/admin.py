from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ['username', 'email', 'role', 'is_staff', 'is_active', 'created_at']
    list_filter = ['role', 'is_staff', 'is_active']
    fieldsets = UserAdmin.fieldsets + (
        ('EventHub Additional Details', {'fields': ('role', 'phone_number', 'bio')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('EventHub Additional Details', {'fields': ('role', 'phone_number', 'bio')}),
    )
    search_fields = ['username', 'email']
