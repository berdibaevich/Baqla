from functools import wraps
from django.conf import settings
from django.shortcuts import redirect


def webapp_access(roles=None, statuses=None):
    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwagrs):
            from src.utils import Status
            from src.apps.accounts.services import get_redirect_url

            allowed = statuses or [Status.APPROVED]
            user = request.user

            if not user.is_authenticated or not user.is_active:
                return redirect(settings.WEBAPP_ENTRY_URL)
            if user.status not in allowed:
                return redirect(get_redirect_url(user))
            if roles and user.role not in roles:
                return redirect(get_redirect_url(user))
            return view(request, *args, **kwagrs)
        return wrapper
    return decorator

