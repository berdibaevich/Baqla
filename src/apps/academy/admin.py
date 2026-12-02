from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import (
    TelegramGroup,
    Invite,
    Student,
    Parent
)

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'group', 'gender', 'github_username')


@admin.register(TelegramGroup)
class TelegramGroupAdmin(admin.ModelAdmin):
    list_display = ('id', 'days', 'time', 'group_id', 'is_full', 'created_at')
    list_editable = ("is_full",)


@admin.register(Invite)
class InviteAdmin(admin.ModelAdmin):
    list_display = ('id', 'type', 'short_token', 'created_by', 'used_by', 'expires_at')
    list_filter = ("type", "expires_at", "used_at")


    @admin.display(description=_("Token"))
    def short_token(self, obj):
        return f"{obj.token[:10]}..."



@admin.register(Parent)
class ParentAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'student', 'relationship_type', 'created_at')