"""Admin inline and reply keyboards."""

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.bot.filters import (
    AdminBookCatCB,
    AdminBookConfirmCB,
    AdminBroadcastCB,
    AdminFilter,
    AdminMenuCB,
    AdminOrderCategoryCB,
    AdminOrderReceiptCB,
    AdminOrdersPageCB,
    AdminOrderStatusCB,
    AdminOrderViewCB,
    AdminSearchTypeCB,
)
from app.database.repositories import ORDER_STATUSES


def admin_main_menu_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="📋 Xarid anketalari", callback_data=AdminMenuCB(action="orders"))
    builder.button(text="➕ Yangi kitob yuklash", callback_data=AdminMenuCB(action="add_book"))
    builder.button(text="📊 Statistika", callback_data=AdminMenuCB(action="stats"))
    builder.button(text="🔎 Qidirish", callback_data=AdminMenuCB(action="search"))
    builder.button(text="📢 E’lon yuklash", callback_data=AdminMenuCB(action="broadcast"))
    builder.button(text="🚚 Kuryer bilan bog‘lanish", callback_data=AdminMenuCB(action="courier"))
    builder.adjust(2)
    return builder.as_markup()


def admin_back_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="⬅️ Admin menyu", callback_data=AdminMenuCB(action="menu"))
    return builder.as_markup()


def admin_orders_list_keyboard(
    orders: list[dict], page: int, total_pages: int, cat_idx: int = -1
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for order in orders:
        oid = order["order_id"]
        status = order.get("order_status", "")
        builder.row(
            InlineKeyboardButton(
                text=f"📦 {oid} — {order.get('customer_name', '')} ({status})",
                callback_data=AdminOrderViewCB(order_id=oid, page=page).pack(),
            )
        )

    nav: list[InlineKeyboardButton] = []
    if page > 0:
        nav.append(
            InlineKeyboardButton(
                text="⬅️ Avvalgi",
                callback_data=AdminOrdersPageCB(page=page - 1, cat_idx=cat_idx).pack(),
            )
        )
    if page < total_pages - 1:
        nav.append(
            InlineKeyboardButton(
                text="Keyingi ➡️",
                callback_data=AdminOrdersPageCB(page=page + 1, cat_idx=cat_idx).pack(),
            )
        )
    if nav:
        builder.row(*nav)
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Admin menyu", callback_data=AdminMenuCB(action="menu").pack()
        )
    )
    return builder.as_markup()


def admin_order_categories_keyboard(
    categories: list[str], page: int = 0
) -> InlineKeyboardMarkup:
    """Keyboard for selecting order category filter."""
    builder = InlineKeyboardBuilder()
    builder.button(
        text="📋 Barcha buyurtmalar",
        callback_data=AdminOrderCategoryCB(cat_idx=-1, page=page).pack(),
    )
    for idx, cat in enumerate(categories):
        builder.button(
            text=f"📂 {cat}",
            callback_data=AdminOrderCategoryCB(cat_idx=idx, page=page).pack(),
        )
    builder.adjust(1)
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Admin menyu", callback_data=AdminMenuCB(action="menu").pack()
        )
    )
    return builder.as_markup()


def admin_order_detail_keyboard(
    order: dict, page: int
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    oid = order["order_id"]
    current_status = order.get("order_status", "")

    for idx, status in enumerate(ORDER_STATUSES):
        prefix = "✅ " if status == current_status else ""
        builder.button(
            text=f"{prefix}{status}",
            callback_data=AdminOrderStatusCB(order_id=oid, status_idx=idx, page=page),
        )
    builder.adjust(2)

    if order.get("receipt_file_ids"):
        builder.row(
            InlineKeyboardButton(
                text="🧾 Chekni ko‘rish",
                callback_data=AdminOrderReceiptCB(order_id=oid).pack(),
            )
        )
    builder.row(
        InlineKeyboardButton(
            text="⬅️ Buyurtmalar ro‘yxati",
            callback_data=AdminOrdersPageCB(page=page).pack(),
        )
    )
    return builder.as_markup()


def admin_book_categories_keyboard(categories: list[str]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for idx, cat in enumerate(categories):
        builder.button(text=cat, callback_data=AdminBookCatCB(cat_idx=idx))
    builder.adjust(2)
    return builder.as_markup()


def admin_book_photos_reply_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="✅ Rasmlarni yakunlash")],
            [KeyboardButton(text="❌ Bekor qilish")],
        ],
        resize_keyboard=True,
    )


def admin_cancel_reply_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Bekor qilish")]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def admin_book_confirm_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text="✅ Tasdiqlash va saqlash",
        callback_data=AdminBookConfirmCB(action="save"),
    )
    builder.button(
        text="🔄 Qaytadan kiritish",
        callback_data=AdminBookConfirmCB(action="restart"),
    )
    builder.button(
        text="❌ Bekor qilish",
        callback_data=AdminBookConfirmCB(action="cancel"),
    )
    builder.adjust(1)
    return builder.as_markup()


def admin_search_type_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text="📚 Kitoblardan qidirish",
        callback_data=AdminSearchTypeCB(target="books"),
    )
    builder.button(
        text="📦 Buyurtmalardan qidirish",
        callback_data=AdminSearchTypeCB(target="orders"),
    )
    builder.button(text="⬅️ Admin menyu", callback_data=AdminMenuCB(action="menu"))
    builder.adjust(1)
    return builder.as_markup()


def admin_broadcast_photo_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text="⏭ Rasmsiz davom etish",
        callback_data=AdminBroadcastCB(action="skip_photo"),
    )
    builder.button(
        text="❌ Bekor qilish",
        callback_data=AdminBroadcastCB(action="cancel"),
    )
    builder.adjust(1)
    return builder.as_markup()


def admin_broadcast_confirm_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text="📢 Tasdiqlash va yuborish",
        callback_data=AdminBroadcastCB(action="send"),
    )
    builder.button(
        text="❌ Bekor qilish",
        callback_data=AdminBroadcastCB(action="cancel"),
    )
    builder.adjust(1)
    return builder.as_markup()
