"""Catalog browsing, pagination, and book details handlers."""

import html
import math

from aiogram import Bot, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, InputMediaPhoto

from app.bot.filters import BookSelectCB, CategoryCB
from app.bot.keyboards.customer import (
    book_details_keyboard,
    catalog_books_keyboard,
    channel_check_keyboard,
)
from app.config import Settings
from app.database.repositories import BookRepository, UserRepository
from app.i18n import category_label, format_uzs, t
from app.services.channel_guard import check_user_membership

router = Router(name="catalog")

BOOKS_PER_PAGE = 10


def _build_catalog_page_text(
    lang: str,
    category: str,
    books: list[dict],
    page: int,
    total: int,
) -> str:
    total_pages = max(1, math.ceil(total / BOOKS_PER_PAGE))
    lines = [
        t(
            lang,
            "catalog_header",
            category=html.escape(category_label(lang, category)),
            page=page + 1,
            total_pages=total_pages,
            total=total,
        )
    ]
    for idx, book in enumerate(books, start=1):
        title = html.escape(book["title"])
        author = html.escape(book["author"])
        publisher = html.escape(book["publisher"])
        pub_date = html.escape(book["publication_date"])
        lines.append(
            f"{idx}. <b>{title}</b> — {author} | {publisher} ({pub_date})"
        )
    lines.append(t(lang, "catalog_footer"))
    return "\n".join(lines)


@router.callback_query(CategoryCB.filter())
async def on_category_page(
    callback: CallbackQuery,
    callback_data: CategoryCB,
    bot: Bot,
    settings: Settings,
    user_repo: UserRepository,
    book_repo: BookRepository,
    lang: str,
) -> None:
    joined, unjoined = await check_user_membership(
        bot, callback.from_user.id, settings.required_channels
    )
    if not joined:
        await user_repo.set_joined_channels(callback.from_user.id, False)
        await callback.answer(t(lang, "not_joined_yet"), show_alert=True)
        if callback.message:
            await callback.message.edit_text(
                t(lang, "join_channels_prompt"),
                reply_markup=channel_check_keyboard(lang, unjoined),
            )
        return

    categories = await book_repo.list_categories()
    if callback_data.cat_idx < 0 or callback_data.cat_idx >= len(categories):
        await callback.answer(t(lang, "stale_callback"), show_alert=True)
        return

    category = categories[callback_data.cat_idx]
    page = max(0, callback_data.page)
    books, total = await book_repo.list_by_category_paginated(
        category=category, page=page, per_page=BOOKS_PER_PAGE
    )

    if total == 0:
        await callback.answer(t(lang, "no_books_in_category"), show_alert=True)
        return

    total_pages = max(1, math.ceil(total / BOOKS_PER_PAGE))
    if page >= total_pages:
        page = total_pages - 1
        books, total = await book_repo.list_by_category_paginated(
            category=category, page=page, per_page=BOOKS_PER_PAGE
        )

    text = _build_catalog_page_text(lang, category, books, page, total)
    markup = catalog_books_keyboard(
        lang=lang,
        cat_idx=callback_data.cat_idx,
        page=page,
        total_pages=total_pages,
        books=books,
    )

    await callback.answer()
    if callback.message:
        try:
            await callback.message.edit_text(text, reply_markup=markup)
        except TelegramBadRequest as exc:
            if "message is not modified" not in str(exc).lower():
                raise


@router.callback_query(BookSelectCB.filter())
async def on_book_selected(
    callback: CallbackQuery,
    callback_data: BookSelectCB,
    book_repo: BookRepository,
    lang: str,
) -> None:
    book = await book_repo.get_by_book_id(callback_data.book_id)
    if not book:
        await callback.answer(t(lang, "book_not_found"), show_alert=True)
        return

    await callback.answer()
    if not callback.message:
        return

    details_text = t(
        lang,
        "book_details",
        book_id=html.escape(book["book_id"]),
        title=html.escape(book["title"]),
        author=html.escape(book["author"]),
        category=html.escape(category_label(lang, book["category"])),
        publisher=html.escape(book["publisher"]),
        publication_date=html.escape(book["publication_date"]),
        price=format_uzs(book["price_uzs"]),
        stock=book["stock"],
        description=html.escape(book["description"]),
    )
    markup = book_details_keyboard(
        lang=lang,
        book_id=book["book_id"],
        in_stock=int(book["stock"]) > 0,
    )
    file_ids: list[str] = list(book.get("telegram_file_ids") or [])

    if len(file_ids) == 1 and len(details_text) <= 1024:
        await callback.message.answer_photo(
            photo=file_ids[0],
            caption=details_text,
            reply_markup=markup,
        )
        return

    if len(file_ids) >= 1:
        media = [
            InputMediaPhoto(
                media=fid,
                caption=f"📘 {book['title']}" if idx == 0 else None,
            )
            for idx, fid in enumerate(file_ids[:10])
        ]
        await callback.message.answer_media_group(media=media)

    await callback.message.answer(details_text, reply_markup=markup)
