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
    admin_order_categories_keyboard,
    admin_order_detail_keyboard,
    admin_orders_list_keyboard,
    admin_search_type_keyboard,
)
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
        reply_markup=admin_main_menu_keyboard(lang),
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
    callback: CallbackQuery, state: FSMContext
) -> None:
    await state.clear()
    await state.set_state(AdminAddBook.title)
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            "➕ <b>Yangi kitob yuklash</b>\n1/9. Kitob nomini kiriting:",
            reply_markup=admin_cancel_reply_keyboard(),
        )


@router.message(AdminAddBook.title)
async def on_book_title(message: Message, state: FSMContext) -> None:
    if (message.text or "").strip() == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=ReplyKeyboardRemove())
        return
    title = (message.text or "").strip()
    if len(title) < 2 or len(title) > 200:
        await message.answer("Kitob nomi 2 dan 200 belgigacha bo‘lishi kerak.")
        return
    await state.update_data(title=title)
    await state.set_state(AdminAddBook.description)
    await message.answer("2/9. Kitob tavsifini kiriting:")


@router.message(AdminAddBook.description)
async def on_book_description(message: Message, state: FSMContext) -> None:
    if (message.text or "").strip() == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=ReplyKeyboardRemove())
        return
    desc = (message.text or "").strip()
    if len(desc) < 5 or len(desc) > 2000:
        await message.answer("Tavsif 5 dan 2000 belgigacha bo‘lishi kerak.")
        return
    await state.update_data(description=desc)
    await state.set_state(AdminAddBook.author)
    await message.answer("3/9. Muallif ismini kiriting:")


@router.message(AdminAddBook.author)
async def on_book_author(
    message: Message, state: FSMContext, book_repo: BookRepository
) -> None:
    if (message.text or "").strip() == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=ReplyKeyboardRemove())
        return
    author = (message.text or "").strip()
    if len(author) < 2 or len(author) > 150:
        await message.answer("Muallif nomi noto‘g‘ri.")
        return
    await state.update_data(author=author)
    await state.set_state(AdminAddBook.category)
    categories = await book_repo.list_categories()
    await message.answer(
        "4/9. Kategoriyani tanlang yoki yangi kategoriya nomini yozib yuboring:",
        reply_markup=admin_book_categories_keyboard(categories),
    )


@router.callback_query(AdminAddBook.category, AdminBookCatCB.filter())
async def on_book_category_cb(
    callback: CallbackQuery,
    callback_data: AdminBookCatCB,
    state: FSMContext,
    book_repo: BookRepository,
) -> None:
    categories = await book_repo.list_categories()
    if callback_data.cat_idx < 0 or callback_data.cat_idx >= len(categories):
        await callback.answer("Kategoriya topilmadi.", show_alert=True)
        return
    category = categories[callback_data.cat_idx]
    await state.update_data(category=category)
    await state.set_state(AdminAddBook.publisher)
    await callback.answer(f"Tanlandi: {category}")
    if callback.message:
        await callback.message.answer(
            f"Kategoriya: <b>{html.escape(category)}</b>\n5/9. Nashriyot nomini kiriting:",
            reply_markup=admin_cancel_reply_keyboard(),
        )


@router.message(AdminAddBook.category)
async def on_book_category_text(message: Message, state: FSMContext) -> None:
    if (message.text or "").strip() == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=ReplyKeyboardRemove())
        return
    category = (message.text or "").strip()
    if len(category) < 2 or len(category) > 80:
        await message.answer("Kategoriya nomi 2 dan 80 belgigacha bo‘lishi kerak.")
        return
    await state.update_data(category=category)
    await state.set_state(AdminAddBook.publisher)
    await message.answer("5/9. Nashriyot nomini kiriting:")


@router.message(AdminAddBook.publisher)
async def on_book_publisher(message: Message, state: FSMContext) -> None:
    if (message.text or "").strip() == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=ReplyKeyboardRemove())
        return
    publisher = (message.text or "").strip()
    if len(publisher) < 2 or len(publisher) > 150:
        await message.answer("Nashriyot nomi noto‘g‘ri.")
        return
    await state.update_data(publisher=publisher)
    await state.set_state(AdminAddBook.publication_date)
    await message.answer("6/9. Nashr sanasini kiriting (masalan: 2024 yoki 2024-05-10):")


@router.message(AdminAddBook.publication_date)
async def on_book_pub_date(message: Message, state: FSMContext) -> None:
    if (message.text or "").strip() == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=ReplyKeyboardRemove())
        return
    pub_date = (message.text or "").strip()
    if not pub_date or len(pub_date) > 30 or not any(ch.isdigit() for ch in pub_date):
        await message.answer("Nashr sanasi noto‘g‘ri. Masalan: 2024 yoki 2024-05-10")
        return
    await state.update_data(publication_date=pub_date)
    await state.set_state(AdminAddBook.price_uzs)
    await message.answer("7/9. Kitob narxini so‘mda kiriting (faqat butun son, masalan: 75000):")


@router.message(AdminAddBook.price_uzs)
async def on_book_price(message: Message, state: FSMContext) -> None:
    if (message.text or "").strip() == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=ReplyKeyboardRemove())
        return
    raw = (message.text or "").replace(" ", "").replace(",", "").strip()
    if not raw.isdigit() or int(raw) <= 0:
        await message.answer("❌ Narx musbat butun son bo‘lishi kerak (masalan: 85000).")
        return
    await state.update_data(price_uzs=int(raw))
    await state.set_state(AdminAddBook.stock)
    await message.answer("8/9. Ombordagi nusxalar sonini kiriting (masalan: 25):")


@router.message(AdminAddBook.stock)
async def on_book_stock(message: Message, state: FSMContext) -> None:
    if (message.text or "").strip() == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=ReplyKeyboardRemove())
        return
    raw = (message.text or "").strip()
    if not raw.isdigit() or int(raw) < 0:
        await message.answer("❌ Nusxalar soni 0 yoki musbat butun son bo‘lishi kerak.")
        return
    await state.update_data(stock=int(raw), telegram_file_ids=[])
    await state.set_state(AdminAddBook.photos)
    await message.answer(
        "9/9. Kitob rasmlarini (1 yoki bir nechta) yuboring.\n"
        "Barcha rasmlarni yuborib bo‘lgach, «✅ Rasmlarni yakunlash» tugmasini bosing:",
        reply_markup=admin_book_photos_reply_keyboard(),
    )


@router.message(AdminAddBook.photos)
async def on_book_photos(message: Message, state: FSMContext) -> None:
    text = (message.text or "").strip()
    if text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=ReplyKeyboardRemove())
        return

    data = await state.get_data()
    file_ids: list[str] = list(data.get("telegram_file_ids") or [])

    if text == "✅ Rasmlarni yakunlash":
        if not file_ids:
            await message.answer("Kamida 1 ta rasm yuborishingiz kerak.")
            return
        await state.set_state(AdminAddBook.confirm)
        preview = (
            "📘 <b>Kitob ma’lumotlarini tasdiqlang:</b>\n\n"
            f"Nomi: <b>{html.escape(data['title'])}</b>\n"
            f"Muallif: {html.escape(data['author'])}\n"
            f"Kategoriya: {html.escape(data['category'])}\n"
            f"Nashriyot: {html.escape(data['publisher'])}\n"
            f"Nashr sanasi: {html.escape(data['publication_date'])}\n"
            f"Narxi: {format_uzs(data['price_uzs'])} so‘m\n"
            f"Omborda: {data['stock']} ta\n"
            f"Rasmlar soni: {len(file_ids)} ta\n\n"
            f"Tavsif:\n{html.escape(data['description'])}"
        )
        await message.answer("Tekshirish uchun:", reply_markup=ReplyKeyboardRemove())
        await message.answer(preview, reply_markup=admin_book_confirm_keyboard())
        return

    if message.photo:
        file_ids.append(message.photo[-1].file_id)
        await state.update_data(telegram_file_ids=file_ids)
        await message.answer(
            f"✅ Rasm qabul qilindi (jami: {len(file_ids)} ta). Yana rasm yuboring yoki «✅ Rasmlarni yakunlash»ni bosing."
        )
        return

    await message.answer("Iltimos, rasm yuboring yoki «✅ Rasmlarni yakunlash» tugmasini bosing.")


@router.callback_query(AdminAddBook.confirm, AdminBookConfirmCB.filter())
async def on_book_confirm(
    callback: CallbackQuery,
    callback_data: AdminBookConfirmCB,
    state: FSMContext,
    book_repo: BookRepository,
) -> None:
    if callback_data.action == "cancel":
        await state.clear()
        await callback.answer("Bekor qilindi.")
        if callback.message:
            await callback.message.edit_text("❌ Kitob yuklash bekor qilindi.", reply_markup=admin_back_keyboard())
        return

    if callback_data.action == "restart":
        await state.clear()
        await state.set_state(AdminAddBook.title)
        await callback.answer("Qaytadan boshlandi.")
        if callback.message:
            await callback.message.answer(
                "🔄 Qaytadan kiritish.\n1/9. Kitob nomini kiriting:",
                reply_markup=admin_cancel_reply_keyboard(),
            )
        return

    data = await state.get_data()
    created = await book_repo.create_book(data)
    await state.clear()
    await callback.answer("Kitob saqlandi!")
    if callback.message:
        await callback.message.edit_text(
            f"✅ Kitob muvaffaqiyatli bazaga qo‘shildi!\n"
            f"🆔 Yagona kitob ID: <code>{html.escape(created['book_id'])}</code>\n"
            f"📘 Nomi: <b>{html.escape(created['title'])}</b>",
            reply_markup=admin_back_keyboard(),
        )


# --- Statistics ---


@router.callback_query(AdminMenuCB.filter(F.action == "stats"))
async def on_admin_stats(
    callback: CallbackQuery,
    book_repo: BookRepository,
    order_repo: OrderRepository,
) -> None:
    inv = await book_repo.get_inventory_stats()
    ord_stats = await order_repo.get_order_stats()
    text = (
        "📊 <b>Do‘kon statistikasi</b>\n\n"
        f"📚 Jami kitob nomlari: <b>{inv['total_books']}</b> ta\n"
        f"📦 Ombordagi jami nusxalar: <b>{inv['total_stock']}</b> ta\n"
        f"🧾 Jami buyurtmalar: <b>{ord_stats['total_orders']}</b> ta\n"
        f"✅ Tasdiqlangan to‘lovlar: <b>{ord_stats['paid_count']}</b> ta\n"
        f"💰 Jami tasdiqlangan sotuv summasi: <b>{format_uzs(ord_stats['total_revenue'])} so‘m</b>"
    )
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(text, reply_markup=admin_back_keyboard())


# --- Search ---


@router.callback_query(AdminMenuCB.filter(F.action == "search"))
async def on_admin_search_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            "🔎 <b>Qidirish</b>\nQaysi bo‘limdan qidirmoqchisiz?",
            reply_markup=admin_search_type_keyboard(),
        )


@router.callback_query(AdminSearchTypeCB.filter())
async def on_admin_search_type(
    callback: CallbackQuery,
    callback_data: AdminSearchTypeCB,
    state: FSMContext,
) -> None:
    await state.set_state(AdminSearch.waiting_for_query)
    await state.update_data(search_target=callback_data.target)
    await callback.answer()
    prompt = (
        "Kitob ID, nomi yoki muallifini kiriting:"
        if callback_data.target == "books"
        else "Buyurtma ID (masalan: ORD-...) yoki Telegram user ID kiriting:"
    )
    if callback.message:
        await callback.message.answer(prompt, reply_markup=admin_cancel_reply_keyboard())


@router.message(AdminSearch.waiting_for_query)
async def on_admin_search_query(
    message: Message,
    state: FSMContext,
    book_repo: BookRepository,
    order_repo: OrderRepository,
) -> None:
    query = (message.text or "").strip()
    if query == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=ReplyKeyboardRemove())
        return

    data = await state.get_data()
    target = data.get("search_target", "books")
    await state.clear()

    if target == "books":
        books = await book_repo.search(query)
        if not books:
            await message.answer(
                "Hech qanday kitob topilmadi.",
                reply_markup=ReplyKeyboardRemove(),
            )
            return
        lines = ["🔎 <b>Kitoblar bo‘yicha natijalar:</b>\n"]
        for b in books:
            lines.append(
                f"• <code>{html.escape(b['book_id'])}</code> — <b>{html.escape(b['title'])}</b> "
                f"({html.escape(b['author'])}) | {format_uzs(b['price_uzs'])} so‘m | Ombor: {b['stock']}"
            )
        await message.answer("\n".join(lines), reply_markup=ReplyKeyboardRemove())
        return

    orders = await order_repo.search(query)
    if not orders:
        await message.answer(
            "Hech qanday buyurtma topilmadi.",
            reply_markup=ReplyKeyboardRemove(),
        )
        return
    await message.answer("🔎 <b>Buyurtmalar bo‘yicha natijalar:</b>", reply_markup=ReplyKeyboardRemove())
    for order in orders[:5]:
        await message.answer(
            _format_order_card(order),
            reply_markup=admin_order_detail_keyboard(order, page=0),
        )


# --- Broadcast ---


@router.callback_query(AdminMenuCB.filter(F.action == "broadcast"))
async def on_admin_broadcast_start(
    callback: CallbackQuery, state: FSMContext
) -> None:
    await state.clear()
    await state.set_state(AdminBroadcast.text)
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            "📢 <b>E’lon yuklash</b>\nFoydalanuvchilarga yuboriladigan e’lon matnini kiriting:",
            reply_markup=admin_cancel_reply_keyboard(),
        )


@router.message(AdminBroadcast.text)
async def on_broadcast_text(message: Message, state: FSMContext) -> None:
    text = (message.text or "").strip()
    if text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=ReplyKeyboardRemove())
        return
    if len(text) < 3 or len(text) > 3500:
        await message.answer("Matn 3 dan 3500 belgigacha bo‘lishi kerak.")
        return
    await state.update_data(broadcast_text=text, broadcast_photo=None)
    await state.set_state(AdminBroadcast.photo)
    await message.answer("Matn qabul qilindi.", reply_markup=ReplyKeyboardRemove())
    await message.answer(
        "Ixtiyoriy rasm yuboring yoki «⏭ Rasmsiz davom etish» tugmasini bosing:",
        reply_markup=admin_broadcast_photo_keyboard(),
    )


@router.callback_query(AdminBroadcast.photo, AdminBroadcastCB.filter())
async def on_broadcast_photo_cb(
    callback: CallbackQuery,
    callback_data: AdminBroadcastCB,
    state: FSMContext,
) -> None:
    if callback_data.action == "cancel":
        await state.clear()
        await callback.answer("Bekor qilindi.")
        if callback.message:
            await callback.message.edit_text("E’lon bekor qilindi.", reply_markup=admin_back_keyboard())
        return

    data = await state.get_data()
    await state.set_state(AdminBroadcast.confirm)
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            f"📢 <b>E’lon ko‘rinishi (rasmsiz):</b>\n\n{html.escape(data['broadcast_text'])}",
            reply_markup=admin_broadcast_confirm_keyboard(),
        )


@router.message(AdminBroadcast.photo, F.photo)
async def on_broadcast_photo_msg(message: Message, state: FSMContext) -> None:
    assert message.photo
    file_id = message.photo[-1].file_id
    await state.update_data(broadcast_photo=file_id)
    await state.set_state(AdminBroadcast.confirm)
    data = await state.get_data()
    await message.answer_photo(
        photo=file_id,
        caption=f"📢 <b>E’lon ko‘rinishi:</b>\n\n{html.escape(data['broadcast_text'])}",
        reply_markup=admin_broadcast_confirm_keyboard(),
    )


@router.callback_query(AdminBroadcast.confirm, AdminBroadcastCB.filter())
async def on_broadcast_confirm(
    callback: CallbackQuery,
    callback_data: AdminBroadcastCB,
    state: FSMContext,
    bot: Bot,
    user_repo: UserRepository,
) -> None:
    if callback_data.action == "cancel":
        await state.clear()
        await callback.answer("Bekor qilindi.")
        if callback.message:
            await callback.message.answer("E’lon bekor qilindi.", reply_markup=admin_back_keyboard())
        return

    data = await state.get_data()
    await state.clear()
    await callback.answer("E’lon yuborilmoqda...")

    user_ids = await user_repo.list_all_user_ids()
    report = await broadcast_announcement(
        bot=bot,
        user_ids=user_ids,
        text=data["broadcast_text"],
        photo_file_id=data.get("broadcast_photo"),
    )
    if callback.message:
        await callback.message.answer(
            f"✅ E’lon yakunlandi.\n"
            f"Jami auditoriya: {report.total}\n"
            f"Yuborildi: {report.sent}\n"
            f"Yetib bormadi: {report.failed}",
            reply_markup=admin_back_keyboard(),
        )


# --- Courier Handoff ---


@router.callback_query(AdminMenuCB.filter(F.action == "courier"))
async def on_admin_courier(
    callback: CallbackQuery, order_repo: OrderRepository
) -> None:
    orders = await order_repo.list_for_courier(limit=15)
    await callback.answer()
    if not orders:
        if callback.message:
            await callback.message.edit_text(
                "🚚 Hozircha kuryerga topshirish uchun tayyor buyurtmalar yo‘q.",
                reply_markup=admin_back_keyboard(),
            )
        return

    blocks = ["🚚 <b>Kuryer uchun yetkazib berish ma’lumotlari:</b>\n"]
    for o in orders:
        book = o.get("book_snapshot") or {}
        blocks.append(
            f"📦 <code>{html.escape(o['order_id'])}</code> | {html.escape(o.get('order_status', ''))}\n"
            f"📘 {html.escape(book.get('title', ''))} ({format_uzs(o.get('amount_uzs', 0))} so‘m)\n"
            f"👤 {html.escape(o.get('customer_name', ''))} | 📞 {html.escape(o.get('phone', ''))}\n"
            f"📍 {html.escape(o.get('address', ''))}\n"
            f"💬 Izoh: {html.escape(o.get('note') or '-')}\n"
            "--------------------"
        )
    if callback.message:
        await callback.message.edit_text(
            "\n".join(blocks)[:4000],
            reply_markup=admin_back_keyboard(),
        )
