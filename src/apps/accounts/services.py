from django.utils import timezone

from src.utils import Role, Status
# from .models import TelegramGroup


ROLE_REDIRECTS = {
    Role.STUDENT: "/webapp/student/",
    Role.PARENT: "/webapp/parent/",
    Role.MENTOR: "/webapp/mentor/"
}


STATUS_REDIRECTS = {
    Status.NEW: "/webapp/register/",
    Status.PENDING: "/webapp/pending/",
    Status.REJECTED: "/webapp/rejected/",
}


DEFAULT_URL = "/webapp/register/"


def get_redirect_url(user) -> str:
    if user.status != Status.APPROVED:
        return STATUS_REDIRECTS.get(user.status, DEFAULT_URL)
    return ROLE_REDIRECTS.get(user.role, DEFAULT_URL)



def get_or_create_user(tg_user: dict) -> tuple:
    from src.apps.accounts.models import UserBase

    tg_id = tg_user["telegram_id"]

    user, is_new = UserBase.objects.get_or_create(
        telegram_id = tg_id,
        defaults={
            "full_name": tg_user["full_name"],
            "last_login": timezone.now()
        }
    )

    return user, is_new





# async def has_active_groups_exists() -> bool:
#     exists = await TelegramGroup.objects.filter(is_active_group=False).aexists()
#     return exists


# async def get_groups():
#     return [group async for group in TelegramGroup.objects.filter(is_active_group=False, is_full=False).values("id", "days", "time")]