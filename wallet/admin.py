
from django.contrib import admin
from .models import WalletRequest


@admin.register(WalletRequest)
class WalletRequestAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'request_type',
        'amount',
        'status',
        'created_at',
    )

    list_filter = (
        'request_type',
        'status',
        'created_at',
    )

    search_fields = (
        'user__phone',
        'reference',
    )

    readonly_fields = (
        'created_at',
        'reviewed_at',
    )

