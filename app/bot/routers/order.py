"""Step-by-step customer order flow and payment receipt upload."""

import html
import re

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.bot.filters import BookBuyCB, OrderConfirmCB
from app.bot.keyboards.customer import (
    cancel_reply_keyboard,
    customer_main_menu_keyboard,
    note_reply_keyboard,
    order_confirm_keyboard,
    payment_webapp_keyboard,
    phone_reply_keyboard,
)
from app.bot.states import OrderFlow, ReceiptUpload
from app.config import Settings
from app.database.repositories import BookRepository, OrderRepository, UserRepository
from app.i18n import format_uzs, t

router = Router(name="order")


async def notify_admins_new_order(
    bot: Bot,
    order: dict,
    settings: Settings,
    user_repo: UserRepository,
) -> None:
    """Send new order notification to all admins."""
    book = order.get("book_snapshot") or {}
    category = book.get("category", "Noma'lum")
    text = (
        f"🆕 <b>Yangi buyurtma!</b>\n\n"
        f"📦 Buyurtma ID: <code>{html.escape(order['order_id'])}</code>\n"
        f"📘 Kitob: <b>{html.escape(book.get('title', ''))}</b>\n"
        f"📂 Kategoriya: {html.escape(category)}\n"
        f"💰 Summa: {format_uzs(order.get('amount_uzs', 0))} so‘m\n\n"
        f"👤 Xaridor: {html.escape(order.get('customer_name', ''))}\n"
        f"📞 Telefon: {html.escape(order.get('phone', ''))}\n"
        f"📍 Manzil: {html.escape(order.get('address', ''))}\n"
        f"💬 Izoh: {html.escape(order.get('note') or '-')}"
    )
    for admin_id in settings.admin_ids:
        try:
            await bot.send_message(chat_id=admin_id, text=text)
        except Exception:
            pass  # Ignore failed sends (blocked, etc.)

PHONE_RE = re.compile(r"^\+?[0-9\s\-\(\)]{7,20}$")


def _is_cancel_text(text: str | None) -> bool:
    if not text:
        return False
    return text.strip() in {
        t("uz", "cancel_btn"),
        t("ru", "cancel_btn"),
        t("en", "cancel_btn"),
    }


def _is_skip_text(text: str | None) -> bool:
    if not text:
        return False
    return text.strip() in {
        t("uz", "skip_btn"),
        t("ru", "skip_btn"),
        t("en", "skip_btn"),
    }


@router.callback_query(BookBuyCB.filter())
async def on_start_buy(
    callback: CallbackQuery,
    callback_data: BookBuyCB,
    state: FSMContext,
    book_repo: BookRepository,
    lang: str,
) -> None:
    book = await book_repo.get_by_book_id(callback_data.book_id)
    if not book:
        await callback.answer(t(lang, "book_not_found"), show_alert=True)
        return
    if int(book["stock"]) < 1:
        await callback.answer(t(lang, "out_of_stock"), show_alert=True)
        return

    await state.set_state(OrderFlow.confirm_book)
    await state.update_data(book_id=book["book_id"])

    await callback.answer()
    if callback.message:
        await callback.message.answer(
            t(
                lang,
                "order_confirm_book",
                book_id=html.escape(book["book_id"]),
                title=html.escape(book["title"]),
                author=html.escape(book["author"]),
                publication_date=html.escape(book["publication_date"]),
                price=format_uzs(book["price_uzs"]),
            ),
            reply_markup=order_confirm_keyboard(lang),
        )


@router.callback_query(OrderFlow.confirm_book, OrderConfirmCB.filter())
async def on_confirm_book(
    callback: CallbackQuery,
    callback_data: OrderConfirmCB,
    state: FSMContext,
    lang: str,
) -> None:
    if callback_data.action == "cancel":
        await state.clear()
        await callback.answer()
        if callback.message:
            await callback.message.edit_text(t(lang, "order_cancelled"))
        return

    await state.set_state(OrderFlow.customer_name)
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            t(lang, "ask_customer_name"),
            reply_markup=cancel_reply_keyboard(lang),
        )


@router.message(OrderFlow.customer_name)
async def on_customer_name(
    message: Message, state: FSMContext, lang: str
) -> None:
    if _is_cancel_text(message.text):
        await state.clear()
        await message.answer(
            t(lang, "order_cancelled"), reply_markup=customer_main_menu_keyboard(lang)
        )
        return

    name = (message.text or "").strip()
    if len(name) < 2 or len(name) > 120:
        await message.answer(t(lang, "invalid_name"))
        return

    await state.update_data(customer_name=name)
    await state.set_state(OrderFlow.phone)
    await message.answer(
        t(lang, "ask_phone"),
        reply_markup=phone_reply_keyboard(lang),
    )


@router.message(OrderFlow.phone)
async def on_customer_phone(
    message: Message, state: FSMContext, lang: str
) -> None:
    if _is_cancel_text(message.text):
        await state.clear()
        await message.answer(
            t(lang, "order_cancelled"), reply_markup=customer_main_menu_keyboard(lang)
        )
        return

    if message.contact and message.contact.phone_number:
        raw_phone = message.contact.phone_number
    else:
        raw_phone = (message.text or "").strip()

    if not PHONE_RE.match(raw_phone):
        await message.answer(t(lang, "invalid_phone"))
        return

    await state.update_data(phone=raw_phone)
    await state.set_state(OrderFlow.address)
    await message.answer(
        t(lang, "ask_address"),
        reply_markup=cancel_reply_keyboard(lang),
    )


@router.message(OrderFlow.address)
async def on_customer_address(
    message: Message, state: FSMContext, lang: str
) -> None:
    if _is_cancel_text(message.text):
        await state.clear()
        await message.answer(
            t(lang, "order_cancelled"), reply_markup=customer_main_menu_keyboard(lang)
        )
        return

    address = (message.text or "").strip()
    if len(address) < 5 or len(address) > 400:
        await message.answer(t(lang, "invalid_address"))
        return

    await state.update_data(address=address)
    await state.set_state(OrderFlow.note)
    await message.answer(
        t(lang, "ask_note"),
        reply_markup=note_reply_keyboard(lang),
    )


@router.message(OrderFlow.note)
async def on_customer_note(
    message: Message,
    state: FSMContext,
    bot: Bot,
    book_repo: BookRepository,
    order_repo: OrderRepository,
    user_repo: UserRepository,
    settings: Settings,
    lang: str,
) -> None:
    if _is_cancel_text(message.text):
        await state.clear()
        await message.answer(
            t(lang, "order_cancelled"), reply_markup=customer_main_menu_keyboard(lang)
        )
        return

    note = "" if _is_skip_text(message.text) else (message.text or "").strip()[:500]
    data = await state.get_data()
    book_id = data.get("book_id")
    if not book_id:
        await state.clear()
        await message.answer(
            t(lang, "stale_callback"), reply_markup=customer_main_menu_keyboard(lang)
        )
        return

    # Atomically verify and decrement stock before creating the order
    updated_book = await book_repo.decrement_stock_atomic(book_id, quantity=1)
    if not updated_book:
        await state.clear()
        await message.answer(
            t(lang, "out_of_stock"), reply_markup=customer_main_menu_keyboard(lang)
        )
        return

    tg_user = message.from_user
    assert tg_user is not None
    order = await order_repo.create_order(
        {
            "telegram_user_id": tg_user.id,
            "user_profile_snapshot": {
                "telegram_user_id": tg_user.id,
                "username": tg_user.username or "",
                "first_name": tg_user.first_name or "",
                "language": lang,
            },
            "customer_name": data["customer_name"],
            "phone": data["phone"],
            "address": data["address"],
            "note": note,
            "book_snapshot": {
                "book_id": updated_book["book_id"],
                "title": updated_book["title"],
                "author": updated_book["author"],
                "publication_date": updated_book["publication_date"],
                "price_uzs": updated_book["price_uzs"],
            },
            "quantity": 1,
            "amount_uzs": updated_book["price_uzs"],
        }
    )

    # Notify admins about new order
    await notify_admins_new_order(bot, order, settings, user_repo)

    await state.clear()
    await message.answer(
        t(
            lang,
            "order_created_pay",
            order_id=html.escape(order["order_id"]),
            title=html.escape(updated_book["title"]),
            amount=format_uzs(order["amount_uzs"]),
        ),
        reply_markup=customer_main_menu_keyboard(lang),
    )
    await message.answer(
        t(lang, "pay_webapp_btn"),
        reply_markup=payment_webapp_keyboard(lang, settings.webapp_url, order["order_id"]),
    )


@router.message(ReceiptUpload.waiting_for_receipt, F.photo | F.document)
async def on_receipt_uploaded(
    message: Message,
    state: FSMContext,
    order_repo: OrderRepository,
    settings: Settings,
    lang: str,
) -> None:
    data = await state.get_data()
    order_id = data.get("receipt_order_id")
    if not order_id or not message.from_user:
        await state.clear()
        await message.answer(t(lang, "no_paid_order_for_receipt"))
        return

    if message.photo:
        file_id = message.photo[-1].file_id
        file_type = "photo"
    elif message.document:
        file_id = message.document.file_id
        file_type = "document"
    else:
        await message.answer(t(lang, "send_valid_receipt"))
        return

    updated_order = await order_repo.attach_receipt(
        order_id=order_id,
        telegram_user_id=message.from_user.id,
        file_id=file_id,
        file_type=file_type,
    )
    if not updated_order:
        await message.answer(t(lang, "no_paid_order_for_receipt"))
        return

    await state.clear()
    await message.answer(
        t(
            lang,
            "receipt_accepted",
            order_id=html.escape(order_id),
            phone=html.escape(settings.support_phone),
        )
    )


@router.message(ReceiptUpload.waiting_for_receipt)
async def on_invalid_receipt_message(message: Message, lang: str) -> None:
    await message.answer(t(lang, "send_valid_receipt"))
