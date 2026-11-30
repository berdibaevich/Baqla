from django.shortcuts import redirect

from src.utils import webapp_access, Status, InviteType
from src.apps.accounts.services import get_parent_invite
from src.apps.academy.models import Invite


@webapp_access(statuses=[Status.PENDING])
def invite_renew(request):
    if request.method != "POST":
        return redirect("pending")
    old = get_parent_invite(request.user)
    if old and not old.used_at:
        Invite.objects.create(
            type=InviteType.PARENT,
            created_by=request.user,
            payload=old.payload
        )
    return redirect("pending")