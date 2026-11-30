import secrets
from datetime import timedelta
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from .base import BaseModel
from src.utils import InviteType


class Invite(BaseModel):
    type = models.CharField(max_length=10, choices=InviteType.choices)
    token = models.CharField(max_length=40, unique=True, db_index=True, editable=False)

    created_by = models.ForeignKey(
        'accounts.UserBase', on_delete=models.CASCADE, related_name="invites_created"
    )

    used_by = models.ForeignKey(
        'accounts.UserBase', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='invites_used'
    )

    # (parent_name, parent_phone, relationship, ...)
    payload = models.JSONField(default=dict, blank=True)

    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'invites'
        verbose_name = _("Invite")
        verbose_name_plural = _("Invites")


    def save(self, *args, **kwargs):
        if not self.token:
            self.token = secrets.token_urlsafe(16)
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(days=3)
        super().save(*args, **kwargs)

    
    @property 
    def is_valid(self):
        return self.used_at is None and self.expires_at > timezone.now()
    