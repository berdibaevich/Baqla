import logging
from asgiref.sync import async_to_sync
from src.apps.bot.loader import create_bot

log = logging.getLogger(__name__)


async def _send(chat_id, text, reply_markup=None):
    bot = create_bot()
    try:
        await bot.send_message(
            chat_id=chat_id, 
            text=text, 
            reply_markup=reply_markup,
            disable_web_page_preview=True
        )
    finally:
        await bot.session.close()



def send_telegram(chat_id, text, reply_markup=None) -> bool:
    try:
        async_to_sync(_send)(chat_id, text, reply_markup)
        return True
    except Exception as e:
        log.exception(f"ERRORS (send_telegram): chat_id={chat_id}, error={e}")
        return False
