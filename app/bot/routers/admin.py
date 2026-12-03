"""Admin panel handlers (strictly protected by AdminFilter)."""

import html
import math

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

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
from app.bot.keyboards.admin import (
    admin_back_keyboard,
    admin_book_categories_keyboard,
    admin_book_confirm_keyboard,
    admin_book_photos_reply_keyboard,
    admin_broadcast_confirm_keyboard,
    admin_broadcast_photo_keyboard,
    admin_cancel_reply_keyboard,
    admin_main_menu_keyboard,
    admin_main_menu_reply_keyboard,
    admin_order_categories_keyboard,
    admin_order_detail_keyboard,
    admin_orders_list_keyboard,
    admin_search_type_keyboard,
)
from app.bot.keyboards.customer import customer_main_menu_keyboard
from app.bot.states import AdminAddBook, AdminBroadcast, AdminSearch
from app.database.repositories import (
    ORDER_STATUSES,
    BookRepository,
    OrderRepository,
    UserRepository,
)
from app.i18n import format_uzs, t
from app.services.notification_service import broadcast_announcement

router = Router(name="admin")
router.message.filter(AdminFilter())
router.callback_query.filter(AdminFilter())

ORDERS_PER_PAGE = 5


def _format_order_card(order: dict, lang: str) -> str:
    profile = order.get("user_profile_snapshot") or {}
    book = order.get("book_snapshot") or {}
    created = order.get("created_at")
    created_str = created.strftime("%Y-%m-%d %H:%M UTC") if created else "-"
    receipts = order.get("receipt_file_ids") or []
    username = f"@{profile['username']}" if profile.get("username") else "-"

    lines = [
        f"📦 <b>{t(lang, 'admin_order_id')}:</b> <code>{html.escape(order['order_id'])}</code>",
        f"🕒 {t(lang, 'admin_date')}: {created_str}",
        f"📌 {t(lang, 'admin_status')}: <b>{html.escape(order.get('order_status', ''))}</b>",
        f"💳 {t(lang, 'admin_payment')}: <b>{html.escape(order.get('payment_status', ''))}</b>",
        "",
        f"👤 <b>{t(lang, 'admin_telegram_profile')}:</b>",
        f"  • ID: <code>{profile.get('telegram_user_id', order.get('telegram_user_id'))}</code>",
        f"  • Username: {html.escape(username)}",
        f"  • {t(lang, 'admin_name')}: {html.escape(profile.get('first_name', ''))} | {t(lang, 'admin_language')}: {profile.get('language', 'uz')}",
        "",
        f"📝 <b>{t(lang, 'admin_customer_form')}:</b>",
        f"  • {t(lang, 'admin_name')}: {html.escape(order.get('customer_name', ''))}",
        f"  • {t(lang, 'admin_phone')}: {html.escape(order.get('phone', ''))}",
        f"  • {t(lang, 'admin_address')}: {html.escape(order.get('address', ''))}",
        f"  • {t(lang, 'admin_note')}: {html.escape(order.get('note') or '-')}",
        "",
        f"📘 <b>{t(lang, 'admin_book')}:</b>",
        f"  • ID: <code>{html.escape(book.get('book_id', ''))}</code>",
        f"  • {t(lang, 'admin_title')}: {html.escape(book.get('title', ''))}",
        f"  • {t(lang, 'admin_price')}: {format_uzs(order.get('amount_uzs', 0))} so'm",
        f"🧾 {t(lang, 'admin_receipts_count')}: {len(receipts)} ta",
    ]
    return "\n".join(lines)


@router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext, lang: str) -> None:
    await state.clear()
    await message.answer(
        t(lang, "admin_welcome"),
        reply_markup=admin_main_menu_reply_keyboard(lang),
    )


def _all_variants(key: str) -> set[str]:
    return {t("uz", key), t("ru", key), t("en", key)}


@router.message(F.text.in_(_all_variants("admin_menu_orders")))
async def on_admin_menu_orders_reply(
    message: Message, state: FSMContext, order_repo: OrderRepository, lang: str
) -> None:
    await state.clear()
    categories = await order_repo.list_categories_with_orders()
    await message.answer(
        f"📋 <b>{t(lang, 'admin_purchase_orders')}</b>\n{t(lang, 'admin_select_category')}:",
        reply_markup=admin_order_categories_keyboard(categories, lang=lang),
    )


@router.message(F.text.in_(_all_variants("admin_menu_add_book")))
async def on_admin_menu_add_book_reply(
    message: Message, state: FSMContext, lang: str
) -> None:
    await state.clear()
    await state.set_state(AdminAddBook.title)
    await message.answer(
        f"{t(lang, 'admin_add_book_title')}\n1/9. {t(lang, 'admin_enter_book_title')}:",
        reply_markup=admin_cancel_reply_keyboard(lang),
    )


@router.message(F.text.in_(_all_variants("admin_menu_stats")))
async def on_admin_menu_stats_reply(
    message: Message,
    state: FSMContext,
    book_repo: BookRepository,
    order_repo: OrderRepository,
    lang: str,
) -> None:
    await state.clear()
    inv = await book_repo.get_inventory_stats()
    ord_stats = await order_repo.get_order_stats()
    text = (
        f"📊 <b>{t(lang, 'admin_store_statistics')}</b>\n\n"
        f"📚 {t(lang, 'admin_total_book_titles')}: <b>{inv['total_books']}</b> ta\n"
        f"📦 {t(lang, 'admin_total_stock_copies')}: <b>{inv['total_stock']}</b> ta\n"
        f"🧾 {t(lang, 'admin_total_orders')}: <b>{ord_stats['total_orders']}</b> ta\n"
        f"✅ {t(lang, 'admin_confirmed_payments')}: <b>{ord_stats['paid_count']}</b> ta\n"
        f"💰 {t(lang, 'admin_total_confirmed_sales')}: <b>{format_uzs(ord_stats['total_revenue'])} so'm</b>"
    )
    await message.answer(text, reply_markup=admin_back_keyboard(lang))


@router.message(F.text.in_(_all_variants("admin_menu_search")))
async def on_admin_menu_search_reply(
    message: Message, state: FSMContext, lang: str
) -> None:
    await state.clear()
    await message.answer(
        f"🔎 <b>{t(lang, 'admin_search')}</b>\n{t(lang, 'admin_which_section_to_search')}:",
        reply_markup=admin_search_type_keyboard(lang),
    )


@router.message(F.text.in_(_all_variants("admin_menu_broadcast")))
async def on_admin_menu_broadcast_reply(
    message: Message, state: FSMContext, lang: str
) -> None:
    await state.clear()
    await state.set_state(AdminBroadcast.text)
    await message.answer(
        f"📢 <b>{t(lang, 'admin_upload_announcement')}</b>\n{t(lang, 'admin_enter_announcement_text')}:",
        reply_markup=admin_cancel_reply_keyboard(lang),
    )


@router.message(F.text.in_(_all_variants("admin_menu_courier")))
async def on_admin_menu_courier_reply(
    message: Message, state: FSMContext, order_repo: OrderRepository, lang: str
) -> None:
    await state.clear()
    orders = await order_repo.list_for_courier(limit=15)
    if not orders:
        await message.answer(
            t(lang, "admin_no_orders_for_courier"),
            reply_markup=admin_back_keyboard(lang),
        )
        return

    blocks = [f"🚚 <b>{t(lang, 'admin_courier_delivery_info')}:</b>\n"]
    for o in orders:
        book = o.get("book_snapshot") or {}
        blocks.append(
            f"📦 <code>{html.escape(o['order_id'])}</code> | {html.escape(o.get('order_status', ''))}\n"
            f"📘 {html.escape(book.get('title', ''))} ({format_uzs(o.get('amount_uzs', 0))} so‘m)\n"
            f"👤 {html.escape(o.get('customer_name', ''))} | 📞 {html.escape(o.get('phone', ''))}\n"
            f"📍 {html.escape(o.get('address', ''))}\n"
            f"💬 {t(lang, 'admin_note')}: {html.escape(o.get('note') or '-')}\n"
            "--------------------"
        )
    await message.answer(
        "\n".join(blocks)[:4000],
        reply_markup=admin_back_keyboard(lang),
    )


@router.callback_query(AdminMenuCB.filter(F.action == "menu"))
async def on_admin_menu(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    await state.clear()
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            t(lang, "admin_welcome"),
            reply_markup=admin_main_menu_keyboard(lang),
        )


# --- Orders Management ---


async def _render_orders_page(
    callback: CallbackQuery,
    order_repo: OrderRepository,
    page: int,
    category: str | None = None,
    cat_idx: int = -1,
    lang: str = "uz",
) -> None:
    orders, total = await order_repo.list_paginated(
        page=page, per_page=ORDERS_PER_PAGE, category=category
    )
    if total == 0:
        cat_text = f" {t(lang, 'admin_category')} " if category else " "
        await callback.answer(f"{t(lang, 'admin_no_orders')}{cat_text}{t(lang, 'admin_not_found')}", show_alert=True)
        return
    total_pages = max(1, math.ceil(total / ORDERS_PER_PAGE))
    page = min(max(0, page), total_pages - 1)
    await callback.answer()
    cat_text = f" — {category}" if category else ""
    if callback.message:
        try:
            await callback.message.edit_text(
                f"📋 <b>{t(lang, 'admin_purchase_orders')}{cat_text}</b> ({t(lang, 'admin_page')} {page + 1}/{total_pages}, {t(lang, 'admin_total')}: {total}):",
                reply_markup=admin_orders_list_keyboard(orders, page, total_pages, cat_idx, lang),
            )
        except TelegramBadRequest as exc:
            if "message is not modified" not in str(exc).lower():
                raise


@router.callback_query(AdminMenuCB.filter(F.action == "orders"))
async def on_admin_orders(
    callback: CallbackQuery, order_repo: OrderRepository, lang: str
) -> None:
    """Show category selection for orders."""
    categories = await order_repo.list_categories_with_orders()
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            f"📋 <b>{t(lang, 'admin_purchase_orders')}</b>\n{t(lang, 'admin_select_category')}:",
            reply_markup=admin_order_categories_keyboard(categories, lang=lang),
        )


@router.callback_query(AdminOrderCategoryCB.filter())
async def on_admin_orders_category(
    callback: CallbackQuery,
    callback_data: AdminOrderCategoryCB,
    order_repo: OrderRepository,
    lang: str,
) -> None:
    """Handle category selection for orders."""
    categories = await order_repo.list_categories_with_orders()
    category = None
    cat_idx = callback_data.cat_idx
    if cat_idx >= 0 and cat_idx < len(categories):
        category = categories[cat_idx]
    await _render_orders_page(
        callback, order_repo, page=callback_data.page, category=category, cat_idx=cat_idx, lang=lang
    )


@router.callback_query(AdminOrdersPageCB.filter())
async def on_admin_orders_page(
    callback: CallbackQuery,
    callback_data: AdminOrdersPageCB,
    order_repo: OrderRepository,
    lang: str,
) -> None:
    categories = await order_repo.list_categories_with_orders()
    category = None
    cat_idx = callback_data.cat_idx
    if cat_idx >= 0 and cat_idx < len(categories):
        category = categories[cat_idx]
    await _render_orders_page(
        callback, order_repo, page=callback_data.page, category=category, cat_idx=cat_idx, lang=lang
    )


@router.callback_query(AdminOrderViewCB.filter())
async def on_admin_order_view(
    callback: CallbackQuery,
    callback_data: AdminOrderViewCB,
    order_repo: OrderRepository,
    lang: str,
) -> None:
    order = await order_repo.get_by_order_id(callback_data.order_id)
    if not order:
        await callback.answer(t(lang, "admin_order_not_found"), show_alert=True)
        return
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            _format_order_card(order, lang),
            reply_markup=admin_order_detail_keyboard(order, callback_data.page, lang),
        )


@router.callback_query(AdminOrderStatusCB.filter())
async def on_admin_order_status(
    callback: CallbackQuery,
    callback_data: AdminOrderStatusCB,
    order_repo: OrderRepository,
    lang: str,
) -> None:
    if callback_data.status_idx < 0 or callback_data.status_idx >= len(ORDER_STATUSES):
        await callback.answer(t(lang, "admin_invalid_status"), show_alert=True)
        return

    new_status = ORDER_STATUSES[callback_data.status_idx]
    updated = await order_repo.update_status_by_admin(
        order_id=callback_data.order_id,
        new_status=new_status,
        admin_id=callback.from_user.id,
    )
    if not updated:
        await callback.answer(t(lang, "admin_order_not_found"), show_alert=True)
        return

    await callback.answer(f"{t(lang, 'admin_status_updated')}: {new_status}")
    if callback.message:
        try:
            await callback.message.edit_text(
                _format_order_card(updated, lang),
                reply_markup=admin_order_detail_keyboard(updated, callback_data.page, lang),
            )
        except TelegramBadRequest:
            pass


@router.callback_query(AdminOrderReceiptCB.filter())
async def on_admin_order_receipt(
    callback: CallbackQuery,
    callback_data: AdminOrderReceiptCB,
    order_repo: OrderRepository,
) -> None:
    order = await order_repo.get_by_order_id(callback_data.order_id)
    receipts = (order or {}).get("receipt_file_ids") or []
    if not receipts:
        await callback.answer("Chek biriktirilmagan.", show_alert=True)
        return

    await callback.answer()
    if not callback.message:
        return
    for item in receipts:
        caption = f"🧾 Buyurtma {callback_data.order_id} cheki"
        if item.get("file_type") == "photo":
            await callback.message.answer_photo(item["file_id"], caption=caption)
        else:
            await callback.message.answer_document(item["file_id"], caption=caption)


# --- Add Book Flow ---


@router.callback_query(AdminMenuCB.filter(F.action == "add_book"))
async def on_admin_add_book_start(
    callback: CallbackQuery, state: FSMContext, lang: str
) -> None:
    await state.clear()
    await state.set_state(AdminAddBook.title)
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            f"{t(lang, 'admin_add_book_title')}\n1/9. {t(lang, 'admin_enter_book_title')}:",
            reply_markup=admin_cancel_reply_keyboard(lang),
        )


@router.message(AdminAddBook.title)
async def on_book_title(message: Message, state: FSMContext, lang: str) -> None:
    if (message.text or "").strip() == t(lang, "cancel_btn"):
        await state.clear()
        await message.answer(t(lang, "admin_cancelled"), reply_markup=ReplyKeyboardRemove())
        return
    title = (message.text or "").strip()
    if len(title) < 2 or len(title) > 200:
        await message.answer(t(lang, "admin_invalid_title_length"))
        return
    await state.update_data(title=title)
    await state.set_state(AdminAddBook.description)
    await message.answer(f"2/9. {t(lang, 'admin_enter_book_description')}:")


@router.message(AdminAddBook.description)
async def on_book_description(message: Message, state: FSMContext, lang: str) -> None:
    if (message.text or "").strip() == t(lang, "cancel_btn"):
        await state.clear()
        await message.answer(t(lang, "admin_cancelled"), reply_markup=ReplyKeyboardRemove())
        return
    desc = (message.text or "").strip()
    if len(desc) < 5 or len(desc) > 2000:
        await message.answer(t(lang, "admin_invalid_description_length"))
        return
    await state.update_data(description=desc)
    await state.set_state(AdminAddBook.author)
    await message.answer(f"3/9. {t(lang, 'admin_enter_author')}:")


@router.message(AdminAddBook.author)
async def on_book_author(
    message: Message, state: FSMContext, book_repo: BookRepository, lang: str
) -> None:
    if (message.text or "").strip() == t(lang, "cancel_btn"):
        await state.clear()
        await message.answer(t(lang, "admin_cancelled"), reply_markup=ReplyKeyboardRemove())
        return
    author = (message.text or "").strip()
    if len(author) < 2 or len(author) > 150:
        await message.answer(t(lang, "admin_invalid_author"))
        return
    await state.update_data(author=author)
    await state.set_state(AdminAddBook.category)
    categories = await book_repo.list_categories()
    await message.answer(
        f"4/9. {t(lang, 'admin_select_or_enter_category')}:",
        reply_markup=admin_book_categories_keyboard(categories, lang),
    )


@router.callback_query(AdminAddBook.category, AdminBookCatCB.filter())
async def on_book_category_cb(
    callback: CallbackQuery,
    callback_data: AdminBookCatCB,
    state: FSMContext,
    book_repo: BookRepository,
    lang: str,
) -> None:
    categories = await book_repo.list_categories()
    if callback_data.cat_idx < 0 or callback_data.cat_idx >= len(categories):
        await callback.answer(t(lang, "admin_category_not_found"), show_alert=True)
        return
    category = categories[callback_data.cat_idx]
    await state.update_data(category=category)
    await state.set_state(AdminAddBook.publisher)
    await callback.answer(f"{t(lang, 'admin_selected')}: {category}")
    if callback.message:
        await callback.message.answer(
            f"{t(lang, 'admin_category')}: <b>{html.escape(category)}</b>\n5/9. {t(lang, 'admin_enter_publisher')}:",
            reply_markup=admin_cancel_reply_keyboard(lang),
        )


@router.message(AdminAddBook.category)
async def on_book_category_text(message: Message, state: FSMContext, lang: str) -> None:
    if (message.text or "").strip() == t(lang, "cancel_btn"):
        await state.clear()
        await message.answer(t(lang, "admin_cancelled"), reply_markup=ReplyKeyboardRemove())
        return
    category = (message.text or "").strip()
    if len(category) < 2 or len(category) > 80:
        await message.answer(t(lang, "admin_invalid_category_length"))
        return
    await state.update_data(category=category)
    await state.set_state(AdminAddBook.publisher)
    await message.answer(f"5/9. {t(lang, 'admin_enter_publisher')}:")


@router.message(AdminAddBook.publisher)
async def on_book_publisher(message: Message, state: FSMContext, lang: str) -> None:
    if (message.text or "").strip() == t(lang, "cancel_btn"):
        await state.clear()
        await message.answer(t(lang, "admin_cancelled"), reply_markup=ReplyKeyboardRemove())
        return
    publisher = (message.text or "").strip()
    if len(publisher) < 2 or len(publisher) > 150:
        await message.answer(t(lang, "admin_invalid_publisher"))
        return
    await state.update_data(publisher=publisher)
    await state.set_state(AdminAddBook.publication_date)
    await message.answer(f"6/9. {t(lang, 'admin_enter_publication_date')} (masalan: 2024 yoki 2024-05-10):")


@router.message(AdminAddBook.publication_date)
async def on_book_pub_date(message: Message, state: FSMContext, lang: str) -> None:
    if (message.text or "").strip() == t(lang, "cancel_btn"):
        await state.clear()
        await message.answer(t(lang, "admin_cancelled"), reply_markup=ReplyKeyboardRemove())
        return
    pub_date = (message.text or "").strip()
    if not pub_date or len(pub_date) > 30 or not any(ch.isdigit() for ch in pub_date):
        await message.answer(t(lang, "admin_invalid_pub_date"))
        return
    await state.update_data(publication_date=pub_date)
    await state.set_state(AdminAddBook.price_uzs)
    await message.answer(f"7/9. {t(lang, 'admin_enter_price_uzs')} (faqat butun son, masalan: 75000):")


@router.message(AdminAddBook.price_uzs)
async def on_book_price(message: Message, state: FSMContext, lang: str) -> None:
    if (message.text or "").strip() == t(lang, "cancel_btn"):
        await state.clear()
        await message.answer(t(lang, "admin_cancelled"), reply_markup=ReplyKeyboardRemove())
        return
    raw = (message.text or "").replace(" ", "").replace(",", "").strip()
    if not raw.isdigit() or int(raw) <= 0:
        await message.answer(t(lang, "admin_invalid_price"))
        return
    await state.update_data(price_uzs=int(raw))
    await state.set_state(AdminAddBook.stock)
    await message.answer(f"8/9. {t(lang, 'admin_enter_stock')} (masalan: 25):")


@router.message(AdminAddBook.stock)
async def on_book_stock(message: Message, state: FSMContext, lang: str) -> None:
    if (message.text or "").strip() == t(lang, "cancel_btn"):
        await state.clear()
        await message.answer(t(lang, "admin_cancelled"), reply_markup=ReplyKeyboardRemove())
        return
    raw = (message.text or "").strip()
    if not raw.isdigit() or int(raw) < 0:
        await message.answer(t(lang, "admin_invalid_stock"))
        return
    await state.update_data(stock=int(raw), telegram_file_ids=[])
    await state.set_state(AdminAddBook.photos)
    await message.answer(
        f"9/9. {t(lang, 'admin_send_photos')}.\n"
        f"{t(lang, 'admin_all_photos_sent')}, «{t(lang, 'admin_finish_photos')}» tugmasini bosing:",
        reply_markup=admin_book_photos_reply_keyboard(lang),
    )


@router.message(AdminAddBook.photos)
async def on_book_photos(message: Message, state: FSMContext, lang: str) -> None:
    text = (message.text or "").strip()
    if text == t(lang, "cancel_btn"):
        await state.clear()
        await message.answer(t(lang, "admin_cancelled"), reply_markup=ReplyKeyboardRemove())
        return

    data = await state.get_data()
    file_ids: list[str] = list(data.get("telegram_file_ids") or [])

    if text == t(lang, "admin_finish_photos"):
        if not file_ids:
            await message.answer(t(lang, "admin_at_least_one_photo"))
            return
        await state.set_state(AdminAddBook.confirm)
        preview = (
            f"📘 <b>{t(lang, 'admin_confirm_book_info')}:</b>\n\n"
            f"{t(lang, 'admin_title')}: <b>{html.escape(data['title'])}</b>\n"
            f"{t(lang, 'admin_author')}: {html.escape(data['author'])}\n"
            f"{t(lang, 'admin_category')}: {html.escape(data['category'])}\n"
            f"{t(lang, 'admin_publisher')}: {html.escape(data['publisher'])}\n"
            f"{t(lang, 'admin_publication_date')}: {html.escape(data['publication_date'])}\n"
            f"{t(lang, 'admin_price')}: {format_uzs(data['price_uzs'])} so'm\n"
            f"{t(lang, 'admin_stock')}: {data['stock']} ta\n"
            f"{t(lang, 'admin_photos_count')}: {len(file_ids)} ta\n\n"
            f"{t(lang, 'admin_description')}:\n{html.escape(data['description'])}"
        )
        await message.answer(t(lang, "admin_for_review"), reply_markup=ReplyKeyboardRemove())
        await message.answer(preview, reply_markup=admin_book_confirm_keyboard(lang))
        return

    if message.photo:
        file_ids.append(message.photo[-1].file_id)
        await state.update_data(telegram_file_ids=file_ids)
        await message.answer(
            f"✅ {t(lang, 'admin_photo_accepted')} (jami: {len(file_ids)} ta). {t(lang, 'admin_send_more_or_finish')}."
        )
        return

    await message.answer(f"{t(lang, 'admin_send_photo_or_finish')}.")


@router.callback_query(AdminAddBook.confirm, AdminBookConfirmCB.filter())
async def on_book_confirm(
    callback: CallbackQuery,
    callback_data: AdminBookConfirmCB,
    state: FSMContext,
    book_repo: BookRepository,
    lang: str,
) -> None:
    if callback_data.action == "cancel":
        await state.clear()
        await callback.answer(t(lang, "admin_cancelled"))
        if callback.message:
            await callback.message.edit_text(t(lang, "admin_book_upload_cancelled"), reply_markup=admin_back_keyboard(lang))
        return

    if callback_data.action == "restart":
        await state.clear()
        await state.set_state(AdminAddBook.title)
        await callback.answer(t(lang, "admin_restarted"))
        if callback.message:
            await callback.message.answer(
                f"🔄 {t(lang, 'admin_restart_input')}\n1/9. {t(lang, 'admin_enter_book_title')}:",
                reply_markup=admin_cancel_reply_keyboard(lang),
            )
        return

    data = await state.get_data()
    created = await book_repo.create_book(data)
    await state.clear()
    await callback.answer(t(lang, "admin_book_saved"))
    if callback.message:
        await callback.message.edit_text(
            f"✅ {t(lang, 'admin_book_added_success')}!\n"
            f"🆔 {t(lang, 'admin_unique_book_id')}: <code>{html.escape(created['book_id'])}</code>\n"
            f"📘 {t(lang, 'admin_title')}: <b>{html.escape(created['title'])}</b>",
            reply_markup=admin_back_keyboard(lang),
        )


# --- Statistics ---


@router.callback_query(AdminMenuCB.filter(F.action == "stats"))
async def on_admin_stats(
    callback: CallbackQuery,
    book_repo: BookRepository,
    order_repo: OrderRepository,
    lang: str,
) -> None:
    inv = await book_repo.get_inventory_stats()
    ord_stats = await order_repo.get_order_stats()
    text = (
        f"📊 <b>{t(lang, 'admin_store_statistics')}</b>\n\n"
        f"📚 {t(lang, 'admin_total_book_titles')}: <b>{inv['total_books']}</b> ta\n"
        f"📦 {t(lang, 'admin_total_stock_copies')}: <b>{inv['total_stock']}</b> ta\n"
        f"🧾 {t(lang, 'admin_total_orders')}: <b>{ord_stats['total_orders']}</b> ta\n"
        f"✅ {t(lang, 'admin_confirmed_payments')}: <b>{ord_stats['paid_count']}</b> ta\n"
        f"💰 {t(lang, 'admin_total_confirmed_sales')}: <b>{format_uzs(ord_stats['total_revenue'])} so'm</b>"
    )
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(text, reply_markup=admin_back_keyboard(lang))


# --- Search ---


@router.callback_query(AdminMenuCB.filter(F.action == "search"))
async def on_admin_search_menu(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    await state.clear()
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            f"🔎 <b>{t(lang, 'admin_search')}</b>\n{t(lang, 'admin_which_section_to_search')}:",
            reply_markup=admin_search_type_keyboard(lang),
        )


@router.callback_query(AdminSearchTypeCB.filter())
async def on_admin_search_type(
    callback: CallbackQuery,
    callback_data: AdminSearchTypeCB,
    state: FSMContext,
    lang: str,
) -> None:
    await state.set_state(AdminSearch.waiting_for_query)
    await state.update_data(search_target=callback_data.target)
    await callback.answer()
    prompt = (
        t(lang, "admin_enter_book_id_title_author")
        if callback_data.target == "books"
        else t(lang, "admin_enter_order_id_or_user_id")
    )
    if callback.message:
        await callback.message.answer(prompt, reply_markup=admin_cancel_reply_keyboard(lang))


@router.message(AdminSearch.waiting_for_query)
async def on_admin_search_query(
    message: Message,
    state: FSMContext,
    book_repo: BookRepository,
    order_repo: OrderRepository,
    lang: str,
) -> None:
    query = (message.text or "").strip()
    if query == t(lang, "cancel_btn"):
        await state.clear()
        await message.answer(t(lang, "admin_cancelled"), reply_markup=ReplyKeyboardRemove())
        return

    data = await state.get_data()
    target = data.get("search_target", "books")
    await state.clear()

    if target == "books":
        books = await book_repo.search(query)
        if not books:
            await message.answer(
                t(lang, "admin_no_books_found"),
                reply_markup=ReplyKeyboardRemove(),
            )
            return
        lines = [f"🔎 <b>{t(lang, 'admin_book_search_results')}:</b>\n"]
        for b in books:
            lines.append(
                f"• <code>{html.escape(b['book_id'])}</code> — <b>{html.escape(b['title'])}</b> "
                f"({html.escape(b['author'])}) | {format_uzs(b['price_uzs'])} so'm | {t(lang, 'admin_stock')}: {b['stock']}"
            )
        await message.answer("\n".join(lines), reply_markup=ReplyKeyboardRemove())
        return

    orders = await order_repo.search(query)
    if not orders:
        await message.answer(
            t(lang, "admin_no_orders_found"),
            reply_markup=ReplyKeyboardRemove(),
        )
        return
    await message.answer(f"🔎 <b>{t(lang, 'admin_order_search_results')}:</b>", reply_markup=ReplyKeyboardRemove())
    for order in orders[:5]:
        await message.answer(
            _format_order_card(order, lang),
            reply_markup=admin_order_detail_keyboard(order, page=0, lang=lang),
        )


# --- Broadcast ---


@router.callback_query(AdminMenuCB.filter(F.action == "broadcast"))
async def on_admin_broadcast_start(
    callback: CallbackQuery, state: FSMContext, lang: str
) -> None:
    await state.clear()
    await state.set_state(AdminBroadcast.text)
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            f"📢 <b>{t(lang, 'admin_upload_announcement')}</b>\n{t(lang, 'admin_enter_announcement_text')}:",
            reply_markup=admin_cancel_reply_keyboard(lang),
        )


@router.message(AdminBroadcast.text)
async def on_broadcast_text(message: Message, state: FSMContext, lang: str) -> None:
    text = (message.text or "").strip()
    if text == t(lang, "cancel_btn"):
        await state.clear()
        await message.answer(t(lang, "admin_cancelled"), reply_markup=ReplyKeyboardRemove())
        return
    if len(text) < 3 or len(text) > 3500:
        await message.answer(t(lang, "admin_invalid_announcement_length"))
        return
    await state.update_data(broadcast_text=text, broadcast_photo=None)
    await state.set_state(AdminBroadcast.photo)
    await message.answer(t(lang, "admin_text_accepted"), reply_markup=ReplyKeyboardRemove())
    await message.answer(
        f"{t(lang, 'admin_send_optional_photo')} «{t(lang, 'admin_skip_photo')}» tugmasini bosing:",
        reply_markup=admin_broadcast_photo_keyboard(lang),
    )


@router.callback_query(AdminBroadcast.photo, AdminBroadcastCB.filter())
async def on_broadcast_photo_cb(
    callback: CallbackQuery,
    callback_data: AdminBroadcastCB,
    state: FSMContext,
    lang: str,
) -> None:
    if callback_data.action == "cancel":
        await state.clear()
        await callback.answer(t(lang, "admin_cancelled"))
        if callback.message:
            await callback.message.edit_text(t(lang, "admin_announcement_cancelled"), reply_markup=admin_back_keyboard(lang))
        return

    data = await state.get_data()
    await state.set_state(AdminBroadcast.confirm)
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            f"📢 <b>{t(lang, 'admin_announcement_preview_no_photo')}:</b>\n\n{html.escape(data['broadcast_text'])}",
            reply_markup=admin_broadcast_confirm_keyboard(lang),
        )


@router.message(AdminBroadcast.photo, F.photo)
async def on_broadcast_photo_msg(message: Message, state: FSMContext, lang: str) -> None:
    assert message.photo
    file_id = message.photo[-1].file_id
    await state.update_data(broadcast_photo=file_id)
    await state.set_state(AdminBroadcast.confirm)
    data = await state.get_data()
    await message.answer_photo(
        photo=file_id,
        caption=f"📢 <b>{t(lang, 'admin_announcement_preview')}:</b>\n\n{html.escape(data['broadcast_text'])}",
        reply_markup=admin_broadcast_confirm_keyboard(lang),
    )


@router.callback_query(AdminBroadcast.confirm, AdminBroadcastCB.filter())
async def on_broadcast_confirm(
    callback: CallbackQuery,
    callback_data: AdminBroadcastCB,
    state: FSMContext,
    bot: Bot,
    user_repo: UserRepository,
    lang: str,
) -> None:
    if callback_data.action == "cancel":
        await state.clear()
        await callback.answer(t(lang, "admin_cancelled"))
        if callback.message:
            await callback.message.answer(t(lang, "admin_announcement_cancelled"), reply_markup=admin_back_keyboard(lang))
        return

    data = await state.get_data()
    await state.clear()
    await callback.answer(t(lang, "admin_sending_announcement"))

    user_ids = await user_repo.list_all_user_ids()
    report = await broadcast_announcement(
        bot=bot,
        user_ids=user_ids,
        text=data["broadcast_text"],
        photo_file_id=data.get("broadcast_photo"),
    )
    if callback.message:
        await callback.message.answer(
            f"✅ {t(lang, 'admin_announcement_completed')}.\n"
            f"{t(lang, 'admin_total_audience')}: {report.total}\n"
            f"{t(lang, 'admin_sent')}: {report.sent}\n"
            f"{t(lang, 'admin_failed')}: {report.failed}",
            reply_markup=admin_back_keyboard(lang),
        )


@router.message(F.text.in_(_all_variants("admin_back_to_customer_menu")))
async def on_back_to_customer_menu(
    message: Message,
    state: FSMContext,
    lang: str,
) -> None:
    await state.clear()
    await message.answer(
        t(lang, "main_menu_welcome"),
        reply_markup=customer_main_menu_keyboard(lang),
    )


# --- Courier Handoff ---


@router.callback_query(AdminMenuCB.filter(F.action == "courier"))
async def on_admin_courier(
    callback: CallbackQuery, order_repo: OrderRepository, lang: str
) -> None:
    orders = await order_repo.list_for_courier(limit=15)
    await callback.answer()
    if not orders:
        if callback.message:
            await callback.message.edit_text(
                t(lang, "admin_no_orders_for_courier"),
                reply_markup=admin_back_keyboard(lang),
            )
        return

    blocks = [f"🚚 <b>{t(lang, 'admin_courier_delivery_info')}:</b>\n"]
    for o in orders:
        book = o.get("book_snapshot") or {}
        blocks.append(
            f"📦 <code>{html.escape(o['order_id'])}</code> | {html.escape(o.get('order_status', ''))}\n"
            f"📘 {html.escape(book.get('title', ''))} ({format_uzs(o.get('amount_uzs', 0))} so‘m)\n"
            f"👤 {html.escape(o.get('customer_name', ''))} | 📞 {html.escape(o.get('phone', ''))}\n"
            f"📍 {html.escape(o.get('address', ''))}\n"
            f"💬 {t(lang, 'admin_note')}: {html.escape(o.get('note') or '-')}\n"
            "--------------------"
        )
    if callback.message:
        await callback.message.edit_text(
            "\n".join(blocks)[:4000],
            reply_markup=admin_back_keyboard(lang),
        )
