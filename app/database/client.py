"""Async MongoDB connection and index management via Motor."""

import logging
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import ASCENDING, DESCENDING

logger = logging.getLogger(__name__)


class DatabaseClient:
    """Manages the Motor client lifecycle and ensures required indexes."""

    def __init__(self, uri: str, database_name: str) -> None:
        self._uri = uri
        self._database_name = database_name
        self.client: AsyncIOMotorClient | None = None
        self.db: AsyncIOMotorDatabase | None = None

    async def connect(self) -> AsyncIOMotorDatabase:
        """Connect to MongoDB, verify connectivity, and create indexes."""
        self.client = AsyncIOMotorClient(self._uri, serverSelectionTimeoutMS=5000)
        await self.client.admin.command("ping")
        self.db = self.client[self._database_name]
        await self._ensure_indexes()
        logger.info("Connected to MongoDB database '%s'", self._database_name)
        return self.db

    async def close(self) -> None:
        """Close the MongoDB client."""
        if self.client is not None:
            self.client.close()
            self.client = None
            self.db = None
            logger.info("Closed MongoDB connection")

    async def _ensure_indexes(self) -> None:
        """Create unique constraints and query indexes across all collections."""
        assert self.db is not None

        # books
        await self.db.books.create_index([("book_id", ASCENDING)], unique=True)
        await self.db.books.create_index([("category", ASCENDING), ("is_active", ASCENDING)])
        await self.db.books.create_index([("title", ASCENDING)])
        await self.db.books.create_index([("author", ASCENDING)])

        # users
        await self.db.users.create_index([("telegram_user_id", ASCENDING)], unique=True)

        # orders
        await self.db.orders.create_index([("order_id", ASCENDING)], unique=True)
        await self.db.orders.create_index([("telegram_user_id", ASCENDING), ("created_at", DESCENDING)])
        await self.db.orders.create_index([("order_status", ASCENDING), ("created_at", DESCENDING)])
        await self.db.orders.create_index([("payment_status", ASCENDING)])

        # payments (webhook_event_id ensures idempotency on duplicate callbacks)
        await self.db.payments.create_index([("webhook_event_id", ASCENDING)], unique=True)
        await self.db.payments.create_index([("order_id", ASCENDING)])
        await self.db.payments.create_index(
            [("provider", ASCENDING), ("provider_transaction_id", ASCENDING)],
            sparse=True,
        )

        # fsm_states (persistent aiogram FSM storage)
        await self.db.fsm_states.create_index([("key", ASCENDING)], unique=True)
