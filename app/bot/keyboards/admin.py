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
from app.i18n import t


def admin_main_menu_keyboard(lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=t(lang, "admin_menu_orders"), callback_data=AdminMenuCB(action="orders"))
    builder.button(text=t(lang, "admin_menu_add_book"), callback_data=AdminMenuCB(action="add_book"))
    builder.button(text=t(lang, "admin_menu_stats"), callback_data=AdminMenuCB(action="stats"))
    builder.button(text=t(lang, "admin_menu_search"), callback_data=AdminMenuCB(action="search"))
    builder.button(text=t(lang, "admin_menu_broadcast"), callback_data=AdminMenuCB(action="broadcast"))
    builder.button(text=t(lang, "admin_menu_courier"), callback_data=AdminMenuCB(action="courier"))
    builder.adjust(2)
    return builder.as_markup()


def admin_back_keyboard(lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=t(lang, "admin_back_to_menu"), callback_data=AdminMenuCB(action="menu"))
    return builder.as_markup()


def admin_main_menu_reply_keyboard(lang: str) -> ReplyKeyboardMarkup:
    """Persistent bottom reply keyboard for admin navigation."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=t(lang, "admin_menu_orders")),
                KeyboardButton(text=t(lang, "admin_menu_add_book")),
            ],
            [
                KeyboardButton(text=t(lang, "admin_menu_stats")),
                KeyboardButton(text=t(lang, "admin_menu_search")),
            ],
            [
                KeyboardButton(text=t(lang, "admin_menu_broadcast")),
                KeyboardButton(text=t(lang, "admin_menu_courier")),
            ],
            [KeyboardButton(text=t(lang, "admin_back_to_customer_menu"))],
        ],
        resize_keyboard=True,
    )


def admin_orders_list_keyboard(
    orders: list[dict], page: int, total_pages: int, cat_idx: int = -1, lang: str = "uz"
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
                text=t(lang, "admin_prev_page"),
                callback_data=AdminOrdersPageCB(page=page - 1, cat_idx=cat_idx).pack(),
            )
        )
    if page < total_pages - 1:
        nav.append(
            InlineKeyboardButton(
                text=t(lang, "admin_next_page"),
                callback_data=AdminOrdersPageCB(page=page + 1, cat_idx=cat_idx).pack(),
            )
        )
    if nav:
        builder.row(*nav)
    builder.row(
        InlineKeyboardButton(
            text=t(lang, "admin_back_to_menu"), callback_data=AdminMenuCB(action="menu").pack()
        )
    )
    return builder.as_markup()


def admin_order_categories_keyboard(
    categories: list[str], page: int = 0, lang: str = "uz"
) -> InlineKeyboardMarkup:
    """Keyboard for selecting order category filter."""
    builder = InlineKeyboardBuilder()
    builder.button(
        text=t(lang, "admin_all_orders"),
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
            text=t(lang, "admin_back_to_menu"), callback_data=AdminMenuCB(action="menu").pack()
        )
    )
    return builder.as_markup()


def admin_order_detail_keyboard(
    order: dict, page: int, lang: str = "uz"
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
                text=t(lang, "admin_view_receipt"),
                callback_data=AdminOrderReceiptCB(order_id=oid).pack(),
            )
        )
    builder.row(
        InlineKeyboardButton(
            text=t(lang, "admin_back_to_orders"),
            callback_data=AdminOrdersPageCB(page=page).pack(),
        )
    )
    return builder.as_markup()


def admin_book_categories_keyboard(categories: list[str], lang: str = "uz") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for idx, cat in enumerate(categories):
        builder.button(text=cat, callback_data=AdminBookCatCB(cat_idx=idx))
    builder.adjust(2)
    builder.row(
        InlineKeyboardButton(
            text=t(lang, "admin_back_to_menu"), callback_data=AdminMenuCB(action="menu").pack()
        )
    )
    return builder.as_markup()


def admin_book_photos_reply_keyboard(lang: str = "uz") -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, "admin_finish_photos"))],
            [KeyboardButton(text=t(lang, "cancel_btn"))],
        ],
        resize_keyboard=True,
    )


def admin_cancel_reply_keyboard(lang: str = "uz") -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t(lang, "cancel_btn"))]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def admin_book_confirm_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text=t(lang, "admin_confirm_save"),
        callback_data=AdminBookConfirmCB(action="save"),
    )
    builder.button(
        text=t(lang, "admin_restart"),
        callback_data=AdminBookConfirmCB(action="restart"),
    )
    builder.button(
        text=t(lang, "cancel_btn"),
        callback_data=AdminBookConfirmCB(action="cancel"),
    )
    builder.adjust(1)
    return builder.as_markup()


def admin_search_type_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text=t(lang, "admin_search_books"),
        callback_data=AdminSearchTypeCB(target="books"),
    )
    builder.button(
        text=t(lang, "admin_search_orders"),
        callback_data=AdminSearchTypeCB(target="orders"),
    )
    builder.button(text=t(lang, "admin_back_to_menu"), callback_data=AdminMenuCB(action="menu"))
    builder.adjust(1)
    return builder.as_markup()


def admin_broadcast_photo_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text=t(lang, "admin_skip_photo"),
        callback_data=AdminBroadcastCB(action="skip_photo"),
    )
    builder.button(
        text=t(lang, "cancel_btn"),
        callback_data=AdminBroadcastCB(action="cancel"),
    )
    builder.adjust(1)
    return builder.as_markup()


def admin_broadcast_confirm_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text=t(lang, "admin_confirm_send"),
        callback_data=AdminBroadcastCB(action="send"),
    )
    builder.button(
        text=t(lang, "cancel_btn"),
        callback_data=AdminBroadcastCB(action="cancel"),
    )
    builder.adjust(1)
    return builder.as_markup()
