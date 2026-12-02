"""Async MongoDB repositories for books, users, orders, and payments."""

import re
import secrets
from datetime import datetime, timezone
from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import DESCENDING, ReturnDocument
from pymongo.errors import DuplicateKeyError

DEFAULT_CATEGORIES: list[str] = [
    "Ingliz adabiyoti",
    "Rus adabiyoti",
    "Xitoy adabiyoti",
    "O‘zbek adabiyoti",
]

ORDER_STATUSES: list[str] = [
    "yangi",
    "to‘lov kutilmoqda",
    "to‘langan",
    "chek kutilmoqda",
    "tayyorlanmoqda",
    "kuryerga berildi",
    "yetkazildi",
    "bekor qilindi",
]


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def generate_unique_id(prefix: str) -> str:
    """Generate a collision-resistant uppercase alphanumeric ID."""
    return f"{prefix}-{secrets.token_hex(3).upper()}"


class UserRepository:
    """Repository for Telegram users."""

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._col = db.users

    async def upsert_user(
        self,
        telegram_user_id: int,
        username: str | None,
        first_name: str | None,
        language: str | None = None,
        joined_required_channels: bool | None = None,
    ) -> dict[str, Any]:
        now = utc_now()
        update_fields: dict[str, Any] = {
            "username": username or "",
            "first_name": first_name or "",
            "updated_at": now,
        }
        if language is not None:
            update_fields["language"] = language
        if joined_required_channels is not None:
            update_fields["joined_required_channels"] = joined_required_channels

        set_on_insert: dict[str, Any] = {"created_at": now}
        if language is None:
            set_on_insert["language"] = "uz"
        if joined_required_channels is None:
            set_on_insert["joined_required_channels"] = False

        doc = await self._col.find_one_and_update(
            {"telegram_user_id": telegram_user_id},
            {"$set": update_fields, "$setOnInsert": set_on_insert},
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )
        return doc

    async def get_by_telegram_id(self, telegram_user_id: int) -> dict[str, Any] | None:
        return await self._col.find_one({"telegram_user_id": telegram_user_id})

    async def get_language(self, telegram_user_id: int, default: str = "uz") -> str:
        doc = await self._col.find_one(
            {"telegram_user_id": telegram_user_id}, {"language": 1}
        )
        if doc and doc.get("language") in {"uz", "ru", "en"}:
            return doc["language"]
        return default

    async def set_language(self, telegram_user_id: int, language: str) -> None:
        await self._col.update_one(
            {"telegram_user_id": telegram_user_id},
            {
                "$set": {"language": language, "updated_at": utc_now()},
                "$setOnInsert": {
                    "username": "",
                    "first_name": "",
                    "joined_required_channels": False,
                    "created_at": utc_now(),
                },
            },
            upsert=True,
        )

    async def set_joined_channels(self, telegram_user_id: int, joined: bool) -> None:
        await self._col.update_one(
            {"telegram_user_id": telegram_user_id},
            {"$set": {"joined_required_channels": joined, "updated_at": utc_now()}},
        )

    async def list_all_user_ids(self) -> list[int]:
        cursor = self._col.find({}, {"telegram_user_id": 1})
        return [doc["telegram_user_id"] async for doc in cursor]


class BookRepository:
    """Repository for books and categories."""

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._col = db.books

    async def create_book(self, data: dict[str, Any]) -> dict[str, Any]:
        now = utc_now()
        for _ in range(10):
            book_id = generate_unique_id("BK")
            doc = {
                "book_id": book_id,
                "title": data["title"],
                "description": data["description"],
                "author": data["author"],
                "category": data["category"],
                "publisher": data["publisher"],
                "publication_date": data["publication_date"],
                "price_uzs": int(data["price_uzs"]),
                "stock": int(data["stock"]),
                "telegram_file_ids": list(data["telegram_file_ids"]),
                "created_at": now,
                "updated_at": now,
                "is_active": True,
            }
            try:
                await self._col.insert_one(doc)
                return doc
            except DuplicateKeyError:
                continue
        raise RuntimeError("Failed to generate a unique book_id after 10 attempts")

    async def get_by_book_id(self, book_id: str) -> dict[str, Any] | None:
        return await self._col.find_one({"book_id": book_id, "is_active": True})

    async def list_categories(self) -> list[str]:
        """Return default categories plus any custom categories created by admins."""
        db_categories = await self._col.distinct("category", {"is_active": True})
        seen: set[str] = set()
        ordered: list[str] = []
        for cat in DEFAULT_CATEGORIES + sorted(c for c in db_categories if c):
            if cat not in seen:
                seen.add(cat)
                ordered.append(cat)
        return ordered

    async def list_by_category_paginated(
        self, category: str, page: int, per_page: int = 10
    ) -> tuple[list[dict[str, Any]], int]:
        query = {"category": category, "is_active": True}
        total = await self._col.count_documents(query)
        skip = max(page, 0) * per_page
        cursor = (
            self._col.find(query)
            .sort("created_at", DESCENDING)
            .skip(skip)
            .limit(per_page)
        )
        items = [doc async for doc in cursor]
        return items, total

    async def decrement_stock_atomic(self, book_id: str, quantity: int = 1) -> dict[str, Any] | None:
        """Atomically verify stock >= quantity and decrement it."""
        return await self._col.find_one_and_update(
            {"book_id": book_id, "is_active": True, "stock": {"$gte": quantity}},
            {"$inc": {"stock": -quantity}, "$set": {"updated_at": utc_now()}},
            return_document=ReturnDocument.AFTER,
        )

    async def increment_stock(self, book_id: str, quantity: int = 1) -> None:
        await self._col.update_one(
            {"book_id": book_id},
            {"$inc": {"stock": quantity}, "$set": {"updated_at": utc_now()}},
        )

    async def search(self, query_text: str, limit: int = 20) -> list[dict[str, Any]]:
        escaped = re.escape(query_text.strip())
        regex = {"$regex": escaped, "$options": "i"}
        cursor = (
            self._col.find(
                {
                    "is_active": True,
                    "$or": [
                        {"book_id": regex},
                        {"title": regex},
                        {"author": regex},
                    ],
                }
            )
            .sort("created_at", DESCENDING)
            .limit(limit)
        )
        return [doc async for doc in cursor]

    async def get_inventory_stats(self) -> dict[str, int]:
        pipeline = [
            {"$match": {"is_active": True}},
            {
                "$group": {
                    "_id": None,
                    "total_books": {"$sum": 1},
                    "total_stock": {"$sum": "$stock"},
                }
            },
        ]
        result = [doc async for doc in self._col.aggregate(pipeline)]
        if not result:
            return {"total_books": 0, "total_stock": 0}
        return {
            "total_books": int(result[0].get("total_books", 0)),
            "total_stock": int(result[0].get("total_stock", 0)),
        }


class OrderRepository:
    """Repository for customer orders and status history."""

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._col = db.orders
        self._books = BookRepository(db)

    async def create_order(self, order_data: dict[str, Any]) -> dict[str, Any]:
        now = utc_now()
        for _ in range(10):
            order_id = generate_unique_id("ORD")
            doc = {
                "order_id": order_id,
                "telegram_user_id": order_data["telegram_user_id"],
                "user_profile_snapshot": order_data["user_profile_snapshot"],
                "customer_name": order_data["customer_name"],
                "phone": order_data["phone"],
                "address": order_data["address"],
                "note": order_data.get("note", ""),
                "book_snapshot": order_data["book_snapshot"],
                "quantity": int(order_data.get("quantity", 1)),
                "amount_uzs": int(order_data["amount_uzs"]),
                "payment_status": "pending",
                "order_status": "to‘lov kutilmoqda",
                "receipt_file_ids": [],
                "stock_restored": False,
                "created_at": now,
                "updated_at": now,
                "status_history": [
                    {
                        "status": "to‘lov kutilmoqda",
                        "changed_by": order_data["telegram_user_id"],
                        "role": "customer",
                        "at": now,
                    }
                ],
            }
            try:
                await self._col.insert_one(doc)
                return doc
            except DuplicateKeyError:
                continue
        raise RuntimeError("Failed to generate unique order_id")

    async def get_by_order_id(self, order_id: str) -> dict[str, Any] | None:
        return await self._col.find_one({"order_id": order_id})

    async def get_user_order(self, order_id: str, telegram_user_id: int) -> dict[str, Any] | None:
        """Fetch an order strictly scoped to its owner."""
        return await self._col.find_one(
            {"order_id": order_id, "telegram_user_id": telegram_user_id}
        )

    async def list_user_orders(
        self, telegram_user_id: int, limit: int = 10
    ) -> list[dict[str, Any]]:
        """List recent orders belonging strictly to telegram_user_id."""
        cursor = (
            self._col.find({"telegram_user_id": telegram_user_id})
            .sort("created_at", DESCENDING)
            .limit(limit)
        )
        return [doc async for doc in cursor]

    async def mark_paid(self, order_id: str, provider: str) -> dict[str, Any] | None:
        """Idempotently mark an order as paid and awaiting receipt."""
        now = utc_now()
        return await self._col.find_one_and_update(
            {"order_id": order_id, "payment_status": {"$ne": "paid"}},
            {
                "$set": {
                    "payment_status": "paid",
                    "payment_provider": provider,
                    "order_status": "chek kutilmoqda",
                    "updated_at": now,
                },
                "$push": {
                    "status_history": {
                        "status": "chek kutilmoqda",
                        "changed_by": 0,
                        "role": f"payment:{provider}",
                        "at": now,
                    }
                },
            },
            return_document=ReturnDocument.AFTER,
        )

    async def attach_receipt(
        self, order_id: str, telegram_user_id: int, file_id: str, file_type: str
    ) -> dict[str, Any] | None:
        """Attach a receipt file_id only if payment is already confirmed."""
        now = utc_now()
        return await self._col.find_one_and_update(
            {
                "order_id": order_id,
                "telegram_user_id": telegram_user_id,
                "payment_status": "paid",
            },
            {
                "$push": {
                    "receipt_file_ids": {
                        "file_id": file_id,
                        "file_type": file_type,
                        "uploaded_at": now,
                    },
                    "status_history": {
                        "status": "tayyorlanmoqda",
                        "changed_by": telegram_user_id,
                        "role": "customer_receipt",
                        "at": now,
                    },
                },
                "$set": {
                    "order_status": "tayyorlanmoqda",
                    "updated_at": now,
                },
            },
            return_document=ReturnDocument.AFTER,
        )

    async def update_status_by_admin(
        self, order_id: str, new_status: str, admin_id: int
    ) -> dict[str, Any] | None:
        """Update order status with audit history and one-time stock restore on cancellation."""
        now = utc_now()
        order = await self._col.find_one_and_update(
            {"order_id": order_id},
            {
                "$set": {"order_status": new_status, "updated_at": now},
                "$push": {
                    "status_history": {
                        "status": new_status,
                        "changed_by": admin_id,
                        "role": "admin",
                        "at": now,
                    }
                },
            },
            return_document=ReturnDocument.AFTER,
        )
        if not order:
            return None

        if new_status == "bekor qilindi":
            await self.restore_stock_once(order_id)
        return await self.get_by_order_id(order_id)

    async def restore_stock_once(self, order_id: str) -> bool:
        """Restore book stock at most once for a cancelled order."""
        claimed = await self._col.find_one_and_update(
            {"order_id": order_id, "stock_restored": False},
            {"$set": {"stock_restored": True, "updated_at": utc_now()}},
            return_document=ReturnDocument.AFTER,
        )
        if not claimed:
            return False
        book_id = claimed["book_snapshot"]["book_id"]
        quantity = int(claimed.get("quantity", 1))
        await self._books.increment_stock(book_id, quantity)
        return True

    async def list_paginated(
        self, page: int, per_page: int = 5, category: str | None = None
    ) -> tuple[list[dict[str, Any]], int]:
        query: dict[str, Any] = {}
        if category:
            query["book_snapshot.category"] = category
        total = await self._col.count_documents(query)
        skip = max(page, 0) * per_page
        cursor = (
            self._col.find(query)
            .sort("created_at", DESCENDING)
            .skip(skip)
            .limit(per_page)
        )
        return [doc async for doc in cursor], total

    async def list_categories_with_orders(self) -> list[str]:
        """Return distinct categories that have orders."""
        pipeline = [
            {"$group": {"_id": "$book_snapshot.category"}},
            {"$sort": {"_id": 1}},
        ]
        result = [doc async for doc in self._col.aggregate(pipeline)]
        return [doc["_id"] for doc in result if doc["_id"]]

    async def list_for_courier(self, limit: int = 20) -> list[dict[str, Any]]:
        cursor = (
            self._col.find(
                {
                    "order_status": {
                        "$in": ["tayyorlanmoqda", "to‘langan", "kuryerga berildi"]
                    }
                }
            )
            .sort("created_at", DESCENDING)
            .limit(limit)
        )
        return [doc async for doc in cursor]

    async def search(self, query_text: str, limit: int = 20) -> list[dict[str, Any]]:
        cleaned = query_text.strip()
        or_clauses: list[dict[str, Any]] = [
            {"order_id": {"$regex": re.escape(cleaned), "$options": "i"}}
        ]
        if cleaned.isdigit():
            or_clauses.append({"telegram_user_id": int(cleaned)})
        cursor = (
            self._col.find({"$or": or_clauses})
            .sort("created_at", DESCENDING)
            .limit(limit)
        )
        return [doc async for doc in cursor]

    async def get_order_stats(self) -> dict[str, int]:
        total_orders = await self._col.count_documents({})
        pipeline = [
            {"$match": {"payment_status": "paid"}},
            {
                "$group": {
                    "_id": None,
                    "paid_count": {"$sum": 1},
                    "total_revenue": {"$sum": "$amount_uzs"},
                }
            },
        ]
        agg = [doc async for doc in self._col.aggregate(pipeline)]
        if not agg:
            return {"total_orders": total_orders, "paid_count": 0, "total_revenue": 0}
        return {
            "total_orders": total_orders,
            "paid_count": int(agg[0].get("paid_count", 0)),
            "total_revenue": int(agg[0].get("total_revenue", 0)),
        }


class PaymentRepository:
    """Repository for idempotent payment records."""

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._col = db.payments

    async def record_verified_payment(
        self,
        order_id: str,
        provider: str,
        provider_transaction_id: str,
        amount_uzs: int,
        webhook_event_id: str,
    ) -> tuple[bool, dict[str, Any]]:
        """Insert a verified payment event idempotently.

        Returns (is_new, document). Duplicate webhook_event_id returns (False, existing_doc).
        """
        now = utc_now()
        doc = {
            "order_id": order_id,
            "provider": provider,
            "provider_transaction_id": provider_transaction_id,
            "amount_uzs": int(amount_uzs),
            "status": "verified",
            "verified_at": now,
            "webhook_event_id": webhook_event_id,
        }
        try:
            await self._col.insert_one(doc)
            return True, doc
        except DuplicateKeyError:
            existing = await self._col.find_one({"webhook_event_id": webhook_event_id})
            return False, existing or doc
