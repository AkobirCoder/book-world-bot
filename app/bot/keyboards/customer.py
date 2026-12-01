"""Customer inline and reply keyboards."""

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    WebAppInfo,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.bot.filters import (
    BookBuyCB,
    BookSelectCB,
    CategoryCB,
    CheckSubCB,
    LangCB,
    NavCB,
    OrderConfirmCB,
)
from app.i18n import category_label, t
from app.services.channel_guard import ChannelInfo


def language_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="O‘zbekcha 🇺🇿", callback_data=LangCB(code="uz"))
    builder.button(text="Русский 🇷🇺", callback_data=LangCB(code="ru"))
    builder.button(text="English 🇬🇧", callback_data=LangCB(code="en"))
    builder.adjust(1)
    return builder.as_markup()


def customer_main_menu_keyboard(lang: str) -> ReplyKeyboardMarkup:
    """Persistent bottom reply keyboard for customer navigation."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=t(lang, "menu_catalog")),
                KeyboardButton(text=t(lang, "menu_my_orders")),
            ],
            [
                KeyboardButton(text=t(lang, "menu_search")),
                KeyboardButton(text=t(lang, "menu_language")),
            ],
            [KeyboardButton(text=t(lang, "menu_support"))],
        ],
        resize_keyboard=True,
    )


def customer_search_results_keyboard(books: list[dict]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for book in books[:10]:
        builder.row(
            InlineKeyboardButton(
                text=f"📘 {book['title']} — {book['author']}",
                callback_data=BookSelectCB(
                    cat_idx=0, page=0, book_id=book["book_id"]
                ).pack(),
            )
        )
    return builder.as_markup()


def channel_check_keyboard(lang: str, channels: list[ChannelInfo]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for ch in channels:
        if ch.url:
            builder.row(
                InlineKeyboardButton(
                    text=t(lang, "join_channel_btn", name=ch.title),
                    url=ch.url,
                )
            )
    builder.row(
        InlineKeyboardButton(
            text=t(lang, "check_membership_btn"),
            callback_data=CheckSubCB(action="verify").pack(),
        )
    )
    return builder.as_markup()


def categories_keyboard(lang: str, categories: list[str]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for idx, cat in enumerate(categories):
        builder.button(
            text=category_label(lang, cat),
            callback_data=CategoryCB(cat_idx=idx, page=0),
        )
    builder.adjust(2)
    return builder.as_markup()


def catalog_books_keyboard(
    lang: str,
    cat_idx: int,
    page: int,
    total_pages: int,
    books: list[dict],
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    # Numbered buttons 1..N (up to 10) for books on the current page
    num_buttons: list[InlineKeyboardButton] = []
    for idx, book in enumerate(books, start=1):
        num_buttons.append(
            InlineKeyboardButton(
                text=str(idx),
                callback_data=BookSelectCB(
                    cat_idx=cat_idx, page=page, book_id=book["book_id"]
                ).pack(),
            )
        )
    for start in range(0, len(num_buttons), 5):
        builder.row(*num_buttons[start : start + 5])

    # Pagination row: only show Previous if page > 0, Next if page < total_pages - 1
    nav_row: list[InlineKeyboardButton] = []
    if page > 0:
        nav_row.append(
            InlineKeyboardButton(
                text=t(lang, "prev_page"),
                callback_data=CategoryCB(cat_idx=cat_idx, page=page - 1).pack(),
            )
        )
    if page < total_pages - 1:
        nav_row.append(
            InlineKeyboardButton(
                text=t(lang, "next_page"),
                callback_data=CategoryCB(cat_idx=cat_idx, page=page + 1).pack(),
            )
        )
    if nav_row:
        builder.row(*nav_row)

    builder.row(
        InlineKeyboardButton(
            text=t(lang, "back_to_categories"),
            callback_data=NavCB(target="categories").pack(),
        )
    )
    return builder.as_markup()


def book_details_keyboard(lang: str, book_id: str, in_stock: bool) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    if in_stock:
        builder.row(
            InlineKeyboardButton(
                text=t(lang, "buy_btn"),
                callback_data=BookBuyCB(book_id=book_id).pack(),
            )
        )
    builder.row(
        InlineKeyboardButton(
            text=t(lang, "main_menu_btn"),
            callback_data=NavCB(target="main").pack(),
        )
    )
    return builder.as_markup()


def order_confirm_keyboard(lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text=t(lang, "confirm_btn"),
        callback_data=OrderConfirmCB(action="confirm"),
    )
    builder.button(
        text=t(lang, "cancel_btn"),
        callback_data=OrderConfirmCB(action="cancel"),
    )
    builder.adjust(2)
    return builder.as_markup()


def cancel_reply_keyboard(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t(lang, "cancel_btn"))]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def phone_reply_keyboard(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, "share_phone_btn"), request_contact=True)],
            [KeyboardButton(text=t(lang, "cancel_btn"))],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def note_reply_keyboard(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, "skip_btn"))],
            [KeyboardButton(text=t(lang, "cancel_btn"))],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def payment_webapp_keyboard(lang: str, webapp_url: str, order_id: str) -> InlineKeyboardMarkup:
    sep = "&" if "?" in webapp_url else "?"
    target_url = f"{webapp_url.rstrip('/')}{sep}order_id={order_id}"
    builder = InlineKeyboardBuilder()
    if target_url.startswith("https://"):
        builder.row(
            InlineKeyboardButton(
                text=t(lang, "pay_webapp_btn"),
                web_app=WebAppInfo(url=target_url),
            )
        )
    else:
        # Local HTTP development fallback (Telegram WebApp requires HTTPS in production)
        builder.row(
            InlineKeyboardButton(
                text=t(lang, "pay_webapp_btn"),
                url=target_url,
            )
        )
    builder.row(
        InlineKeyboardButton(
            text=t(lang, "main_menu_btn"),
            callback_data=NavCB(target="main").pack(),
        )
    )
    return builder.as_markup()
