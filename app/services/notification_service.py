"""Notification and broadcast service with Telegram rate-limit handling."""

import asyncio
import logging
from dataclasses import dataclass

from aiogram import Bot
from aiogram.exceptions import (
    TelegramBadRequest,
    TelegramForbiddenError,
    TelegramRetryAfter,
)
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.base import BaseStorage, StorageKey

from app.bot.states import ReceiptUpload
from app.i18n import t

logger = logging.getLogger(__name__)


@dataclass
class BroadcastReport:
    total: int
    sent: int
    failed: int


async def notify_payment_confirmed(
    bot: Bot,
    storage: BaseStorage,
    order: dict,
    lang: str,
) -> None:
    """Transition customer FSM to ReceiptUpload and ask for the payment receipt."""
    user_id = int(order["telegram_user_id"])
    key = StorageKey(bot_id=bot.id, chat_id=user_id, user_id=user_id)
    fsm = FSMContext(storage=storage, key=key)
    await fsm.set_state(ReceiptUpload.waiting_for_receipt)
    await fsm.update_data(receipt_order_id=order["order_id"])

    try:
        await bot.send_message(
            chat_id=user_id,
            text=t(lang, "payment_confirmed_ask_receipt"),
        )
    except (TelegramForbiddenError, TelegramBadRequest) as exc:
        logger.warning("Failed to notify user %s about confirmed payment: %s", user_id, exc)


async def broadcast_announcement(
    bot: Bot,
    user_ids: list[int],
    text: str,
    photo_file_id: str | None = None,
) -> BroadcastReport:
    """Send an announcement to all users while respecting Telegram rate limits."""
    sent = 0
    failed = 0
    for user_id in user_ids:
        for attempt in range(3):
            try:
                if photo_file_id:
                    await bot.send_photo(chat_id=user_id, photo=photo_file_id, caption=text)
                else:
                    await bot.send_message(chat_id=user_id, text=text)
                sent += 1
                break
            except TelegramRetryAfter as exc:
                wait_for = min(float(exc.retry_after) + 0.5, 30.0)
                logger.warning("Rate limited during broadcast; sleeping %.1fs", wait_for)
                await asyncio.sleep(wait_for)
            except (TelegramForbiddenError, TelegramBadRequest) as exc:
                logger.debug("Broadcast skipped for user %s: %s", user_id, exc)
                failed += 1
                break
        else:
            failed += 1
        await asyncio.sleep(0.05)

    return BroadcastReport(total=len(user_ids), sent=sent, failed=failed)
