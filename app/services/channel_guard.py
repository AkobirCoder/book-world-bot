"""Required Telegram channel membership verification service."""

import logging
from dataclasses import dataclass

from aiogram import Bot
from aiogram.enums import ChatMemberStatus
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError

logger = logging.getLogger(__name__)

ALLOWED_STATUSES = {
    ChatMemberStatus.CREATOR,
    ChatMemberStatus.ADMINISTRATOR,
    ChatMemberStatus.MEMBER,
    ChatMemberStatus.RESTRICTED,
}


@dataclass
class ChannelInfo:
    identifier: str
    title: str
    url: str | None


async def check_user_membership(
    bot: Bot, user_id: int, required_channels: list[str]
) -> tuple[bool, list[ChannelInfo]]:
    """Verify whether user_id is a member of all required_channels.

    Returns (all_joined, unjoined_channels_info).
    """
    if not required_channels:
        return True, []

    unjoined: list[ChannelInfo] = []
    for raw_channel in required_channels:
        chat_id: str | int = (
            int(raw_channel) if raw_channel.lstrip("-").isdigit() else raw_channel
        )
        is_member = False
        try:
            member = await bot.get_chat_member(chat_id=chat_id, user_id=user_id)
            is_member = member.status in ALLOWED_STATUSES
        except (TelegramBadRequest, TelegramForbiddenError) as exc:
            logger.warning(
                "Could not verify membership for channel=%s user=%s: %s",
                raw_channel,
                user_id,
                exc,
            )
            is_member = False

        if not is_member:
            title = raw_channel
            url: str | None = None
            if raw_channel.startswith("@"):
                url = f"https://t.me/{raw_channel.lstrip('@')}"
            try:
                chat = await bot.get_chat(chat_id=chat_id)
                title = chat.title or raw_channel
                if chat.username:
                    url = f"https://t.me/{chat.username}"
                elif chat.invite_link:
                    url = chat.invite_link
            except (TelegramBadRequest, TelegramForbiddenError):
                pass
            unjoined.append(ChannelInfo(identifier=raw_channel, title=title, url=url))

    return len(unjoined) == 0, unjoined
