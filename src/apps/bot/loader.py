from django.conf import settings
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.redis import RedisStorage

from src.utils import get_async_redis_client


def create_bot() -> Bot:
    return Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )


storage = RedisStorage(redis=get_async_redis_client(6))
bot = create_bot()
dp = Dispatcher(storage=storage)


def setup_routers(dp: Dispatcher):
    from .start import router
    dp.include_router(router=router)