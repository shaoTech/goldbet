
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    ordering = ('phone',)

    list_display = (
        'id',
        'phone',
        'balance',
        'is_suspended',
        'is_staff',
        'is_active',
        'date_joined',
    )

    list_filter = (
        'is_suspended',
        'is_staff',
        'is_active',
    )

    search_fields = ('phone',)

    fieldsets = (
        (None, {
            'fields': ('phone', 'password')
        }),
        ('Wallet Information', {
            'fields': ('balance',)
        }),
        ('Permissions', {
            'fields': (
                'is_suspended',
                'is_active',
                'is_staff',
                'is_superuser',
                'groups',
                'user_permissions',
            )
        }),
        ('Important Dates', {
            'fields': ('last_login', 'date_joined')
        }),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'phone',
                'password1',
                'password2',
                'is_staff',
                'is_active',
            ),
        }),
    )
