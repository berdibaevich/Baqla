import html
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from django.conf import settings
from src.utils import send_telegram



def notify_mentor_new_student(student, data):
    e = html.escape
    text = (
        "<b>New Student</b>\n\n"
        f"<b>Fullname:</b> {e(student.user.full_name)}\n"
        f"<b>Group:</b> {e(str(student.group))}\n"
        f"<b>GitHub:</b> <a href=\"https://github.com/{e(student.github_username)}\">"
        f"{e(student.github_username)}</a>\n\n"
        "<b>Parent</b>\n"
        f"Who: {e(str(data['relationship']))}\n"
        f"Name: {e(data['parent_name'])}\n"
        f"Phone: {e(data['parent_phone'])}\n"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="Approve", callback_data=f"student:approve:{student.user.pk}"),
        InlineKeyboardButton(text="Reject", callback_data=f"student:reject:{student.user.pk}"),
    ]])
    send_telegram(settings.SUPERUSER_TELEGRAM_ID, text, kb)


