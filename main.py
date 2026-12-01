"""Application entrypoint: runs Telegram bot polling and FastAPI WebApp server."""

import asyncio
import logging

import uvicorn
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import BotCommand

from app.bot.middlewares import UserContextMiddleware
from app.bot.routers import create_root_router
from app.config import get_settings
from app.database import (
    BookRepository,
    DatabaseClient,
    MongoStorage,
    OrderRepository,
    PaymentRepository,
    UserRepository,
)
from app.web.app import create_web_app

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
# Prevent httpx/aiogram from logging sensitive URLs containing the bot token
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("aiogram.event").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)


async def main() -> None:
    settings = get_settings()

    db_client = DatabaseClient(
        uri=settings.mongodb_uri,
        database_name=settings.database_name,
    )
    db = await db_client.connect()

    user_repo = UserRepository(db)
    book_repo = BookRepository(db)
    order_repo = OrderRepository(db)
    payment_repo = PaymentRepository(db)

    storage = MongoStorage(db)
    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    dp = Dispatcher(storage=storage)
    dp["settings"] = settings
    dp["user_repo"] = user_repo
    dp["book_repo"] = book_repo
    dp["order_repo"] = order_repo
    dp["payment_repo"] = payment_repo

    dp.update.middleware(UserContextMiddleware(user_repo=user_repo, settings=settings))
    dp.include_router(create_root_router())

    web_app = create_web_app(
        settings=settings,
        bot=bot,
        storage=storage,
        order_repo=order_repo,
        payment_repo=payment_repo,
        user_repo=user_repo,
    )
    uvicorn_config = uvicorn.Config(
        web_app,
        host=settings.web_host,
        port=settings.web_port,
        log_level="info",
    )
    web_server = uvicorn.Server(uvicorn_config)

    logger.info(
        "Starting bot and WebApp server on %s:%s (payment_mode=%s)",
        settings.web_host,
        settings.web_port,
        settings.payment_mode,
    )

    await bot.set_my_commands(
        [
            BotCommand(command="start", description="Botni ishga tushirish / Til tanlash"),
            BotCommand(command="menu", description="Asosiy menyu"),
            BotCommand(command="orders", description="Mening buyurtmalarim"),
            BotCommand(command="lang", description="Tilni o‘zgartirish"),
            BotCommand(command="help", description="Yordam va aloqa"),
        ]
    )

    try:
        await asyncio.gather(
            dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types()),
            web_server.serve(),
        )
    finally:
        await bot.session.close()
        await db_client.close()


if __name__ == "__main__":
    asyncio.run(main())
