"""Bot middlewares for dependency/language injection and safe error logging."""

import logging
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from app.config import Settings
from app.database.repositories import UserRepository

logger = logging.getLogger(__name__)


class UserContextMiddleware(BaseMiddleware):
    """Inject user's preferred language and ensure user profile is synced."""

    def __init__(self, user_repo: UserRepository, settings: Settings) -> None:
        self._user_repo = user_repo
        self._settings = settings

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user = getattr(event, "from_user", None)
        if user is not None:
            lang = await self._user_repo.get_language(
                user.id, default=self._settings.default_language
            )
            data["lang"] = lang
            data["is_admin"] = user.id in self._settings.admin_ids
        else:
            data["lang"] = self._settings.default_language
            data["is_admin"] = False
        return await handler(event, data)
