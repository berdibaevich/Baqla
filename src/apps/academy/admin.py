from django.contrib import admin
from .models import (
    TelegramGroup
)


@admin.register(TelegramGroup)
class TelegramGroupAdmin(admin.ModelAdmin):
    list_display = ('id', 'days', 'time', 'group_id', 'is_full', 'created_at')
    list_editable = ("is_full",)
    