"""Persistent MongoDB-backed FSM storage for aiogram 3.x."""

from datetime import datetime, timezone
from typing import Any

from aiogram.fsm.state import State
from aiogram.fsm.storage.base import BaseStorage, StateType, StorageKey
from motor.motor_asyncio import AsyncIOMotorCollection, AsyncIOMotorDatabase


class MongoStorage(BaseStorage):
    """Stores FSM states and data in MongoDB so active flows survive restarts."""

    def __init__(self, db: AsyncIOMotorDatabase, collection_name: str = "fsm_states") -> None:
        self._collection: AsyncIOMotorCollection = db[collection_name]

    @staticmethod
    def _build_key(key: StorageKey) -> str:
        parts = [
            str(key.bot_id),
            str(key.chat_id),
            str(key.user_id),
            str(key.thread_id or ""),
            str(key.business_connection_id or ""),
            str(key.destiny),
        ]
        return ":".join(parts)

    async def set_state(self, key: StorageKey, state: StateType = None) -> None:
        doc_key = self._build_key(key)
        state_str = state.state if isinstance(state, State) else state
        await self._collection.update_one(
            {"key": doc_key},
            {
                "$set": {
                    "state": state_str,
                    "updated_at": datetime.now(timezone.utc),
                },
                "$setOnInsert": {"data": {}},
            },
            upsert=True,
        )

    async def get_state(self, key: StorageKey) -> str | None:
        doc = await self._collection.find_one({"key": self._build_key(key)}, {"state": 1})
        if not doc:
            return None
        return doc.get("state")

    async def set_data(self, key: StorageKey, data: dict[str, Any]) -> None:
        doc_key = self._build_key(key)
        await self._collection.update_one(
            {"key": doc_key},
            {
                "$set": {
                    "data": dict(data),
                    "updated_at": datetime.now(timezone.utc),
                },
                "$setOnInsert": {"state": None},
            },
            upsert=True,
        )

    async def get_data(self, key: StorageKey) -> dict[str, Any]:
        doc = await self._collection.find_one({"key": self._build_key(key)}, {"data": 1})
        if not doc:
            return {}
        return dict(doc.get("data") or {})

    async def close(self) -> None:
        return None
