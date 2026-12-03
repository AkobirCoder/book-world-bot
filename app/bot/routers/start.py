"""Start, language selection, customer main menu, and channel membership handlers."""

import html

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.bot.filters import CheckSubCB, LangCB, NavCB
from app.bot.keyboards.admin import admin_main_menu_reply_keyboard
from app.bot.keyboards.customer import (
    cancel_reply_keyboard,
    categories_keyboard,
    channel_check_keyboard,
    customer_main_menu_keyboard,
    customer_search_results_keyboard,
    language_keyboard,
    payment_webapp_keyboard,
)
from app.bot.states import CustomerSearch
from app.config import Settings
from app.database.repositories import BookRepository, OrderRepository, UserRepository
from app.i18n import format_uzs, t
from app.services.channel_guard import check_user_membership

router = Router(name="start")


def _all_variants(key: str) -> set[str]:
    return {t("uz", key), t("ru", key), t("en", key)}


async def _show_categories_or_channel_gate(
    bot: Bot,
    user_id: int,
    lang: str,
    settings: Settings,
    user_repo: UserRepository,
    book_repo: BookRepository,
    message: Message,
    edit: bool = False,
) -> None:
    joined, unjoined = await check_user_membership(
        bot, user_id, settings.required_channels
    )
    await user_repo.set_joined_channels(user_id, joined)

    if not joined:
        text = t(lang, "join_channels_prompt")
        markup = channel_check_keyboard(lang, unjoined)
        if edit:
            await message.edit_text(text, reply_markup=markup)
        else:
            await message.answer(text, reply_markup=markup)
        return

    categories = await book_repo.list_categories()
    text = t(lang, "choose_category")
    markup = categories_keyboard(lang, categories)
    if edit:
        await message.edit_text(text, reply_markup=markup)
    else:
        await message.answer(text, reply_markup=markup)


@router.message(CommandStart())
async def cmd_start(
    message: Message,
    state: FSMContext,
    user_repo: UserRepository,
    lang: str,
) -> None:
    await state.clear()
    if message.from_user:
        await user_repo.upsert_user(
            telegram_user_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
        )
    await message.answer(
        t(lang, "choose_language"),
        reply_markup=language_keyboard(),
    )


@router.message(Command("menu"))
async def cmd_menu(message: Message, state: FSMContext, lang: str) -> None:
    await state.clear()
    await message.answer(
        t(lang, "main_menu_welcome"),
        reply_markup=customer_main_menu_keyboard(lang),
    )


@router.message(Command("lang"))
@router.message(F.text.in_(_all_variants("menu_language")))
async def cmd_language(message: Message, state: FSMContext, lang: str) -> None:
    await state.clear()
    await message.answer(
        t(lang, "choose_language"),
        reply_markup=language_keyboard(),
    )


@router.message(Command("help"))
@router.message(F.text.in_(_all_variants("menu_support")))
async def cmd_support(
    message: Message, state: FSMContext, settings: Settings, lang: str
) -> None:
    await state.clear()
    await message.answer(
        t(lang, "support_info", phone=html.escape(settings.support_phone)),
        reply_markup=customer_main_menu_keyboard(lang),
    )


@router.message(F.text.in_(_all_variants("menu_catalog")))
async def on_menu_catalog(
    message: Message,
    bot: Bot,
    state: FSMContext,
    settings: Settings,
    user_repo: UserRepository,
    book_repo: BookRepository,
    lang: str,
) -> None:
    await state.clear()
    if not message.from_user:
        return
    await _show_categories_or_channel_gate(
        bot=bot,
        user_id=message.from_user.id,
        lang=lang,
        settings=settings,
        user_repo=user_repo,
        book_repo=book_repo,
        message=message,
        edit=False,
    )


@router.message(Command("orders"))
@router.message(F.text.in_(_all_variants("menu_my_orders")))
async def on_menu_my_orders(
    message: Message,
    state: FSMContext,
    order_repo: OrderRepository,
    settings: Settings,
    lang: str,
) -> None:
    await state.clear()
    if not message.from_user:
        return

    orders = await order_repo.list_user_orders(message.from_user.id, limit=10)
    if not orders:
        await message.answer(
            t(lang, "no_user_orders"),
            reply_markup=customer_main_menu_keyboard(lang),
        )
        return

    await message.answer(
        t(lang, "user_orders_header", count=len(orders)),
        reply_markup=customer_main_menu_keyboard(lang),
    )
    for order in orders:
        book = order.get("book_snapshot") or {}
        created = order.get("created_at")
        created_str = created.strftime("%Y-%m-%d %H:%M") if created else "-"
        text = (
            f"🆔 <code>{html.escape(order['order_id'])}</code>\n"
            f"📘 {html.escape(book.get('title', ''))}\n"
            f"💰 {format_uzs(order.get('amount_uzs', 0))} so‘m\n"
            f"💳 {html.escape(order.get('payment_status', ''))} | "
            f"📌 <b>{html.escape(order.get('order_status', ''))}</b>\n"
            f"🕒 {created_str}"
        )
        if order.get("payment_status") == "pending":
            await message.answer(
                text,
                reply_markup=payment_webapp_keyboard(
                    lang, settings.webapp_url, order["order_id"]
                ),
            )
        else:
            await message.answer(text)


@router.message(F.text.in_(_all_variants("menu_search")))
async def on_menu_search(message: Message, state: FSMContext, lang: str) -> None:
    await state.clear()
    await state.set_state(CustomerSearch.waiting_for_query)
    await message.answer(
        t(lang, "search_prompt"),
        reply_markup=cancel_reply_keyboard(lang),
    )


@router.message(CustomerSearch.waiting_for_query)
async def on_customer_search_query(
    message: Message,
    state: FSMContext,
    book_repo: BookRepository,
    lang: str,
) -> None:
    query = (message.text or "").strip()
    if query in _all_variants("cancel_btn"):
        await state.clear()
        await message.answer(
            t(lang, "main_menu_welcome"),
            reply_markup=customer_main_menu_keyboard(lang),
        )
        return

    if len(query) < 2:
        await message.answer(t(lang, "search_prompt"))
        return

    await state.clear()
    books = await book_repo.search(query, limit=10)
    if not books:
        await message.answer(
            t(lang, "search_no_results"),
            reply_markup=customer_main_menu_keyboard(lang),
        )
        return

    await message.answer(
        t(lang, "search_results_header"),
        reply_markup=customer_search_results_keyboard(books),
    )
    await message.answer(
        t(lang, "main_menu_welcome"),
        reply_markup=customer_main_menu_keyboard(lang),
    )


@router.callback_query(LangCB.filter())
async def on_language_selected(
    callback: CallbackQuery,
    callback_data: LangCB,
    bot: Bot,
    settings: Settings,
    user_repo: UserRepository,
    book_repo: BookRepository,
) -> None:
    lang = callback_data.code if callback_data.code in {"uz", "ru", "en"} else "uz"
    await user_repo.upsert_user(
        telegram_user_id=callback.from_user.id,
        username=callback.from_user.username,
        first_name=callback.from_user.first_name,
        language=lang,
    )
    # Use NEW language for callback answer
    await callback.answer(t(lang, "language_saved"))
    if callback.message:
        await callback.message.answer(
            t(lang, "main_menu_welcome"),
            reply_markup=customer_main_menu_keyboard(lang),
        )
        if callback.from_user.id in settings.admin_ids:
            await callback.message.answer(
                t(lang, "admin_welcome"),
                reply_markup=admin_main_menu_reply_keyboard(lang),
            )
        await _show_categories_or_channel_gate(
            bot=bot,
            user_id=callback.from_user.id,
            lang=lang,
            settings=settings,
            user_repo=user_repo,
            book_repo=book_repo,
            message=callback.message,
            edit=True,
        )


@router.callback_query(CheckSubCB.filter())
async def on_check_membership(
    callback: CallbackQuery,
    bot: Bot,
    settings: Settings,
    user_repo: UserRepository,
    book_repo: BookRepository,
    lang: str,
) -> None:
    joined, unjoined = await check_user_membership(
        bot, callback.from_user.id, settings.required_channels
    )
    await user_repo.set_joined_channels(callback.from_user.id, joined)

    if not joined:
        await callback.answer(t(lang, "not_joined_yet"), show_alert=True)
        if callback.message:
            try:
                await callback.message.edit_reply_markup(
                    reply_markup=channel_check_keyboard(lang, unjoined)
                )
            except Exception:
                pass
        return

    await callback.answer(t(lang, "membership_verified"))
    categories = await book_repo.list_categories()
    if callback.message:
        await callback.message.edit_text(
            t(lang, "choose_category"),
            reply_markup=categories_keyboard(lang, categories),
        )


@router.message(Command("admin"))
async def cmd_admin(
    message: Message,
    state: FSMContext,
    settings: Settings,
    lang: str,
) -> None:
    await state.clear()
    if not message.from_user:
        return

    if message.from_user.id in settings.admin_ids:
        # Admin - show admin panel with reply keyboard
        await message.answer(
            t(lang, "admin_welcome"),
            reply_markup=admin_main_menu_reply_keyboard(lang),
        )
    else:
        # Not admin - show access denied
        await message.answer(
            t(lang, "admin_access_denied"),
            reply_markup=customer_main_menu_keyboard(lang),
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


@router.callback_query(NavCB.filter())
async def on_navigation(
    callback: CallbackQuery,
    callback_data: NavCB,
    bot: Bot,
    state: FSMContext,
    settings: Settings,
    user_repo: UserRepository,
    book_repo: BookRepository,
    lang: str,
) -> None:
    await state.clear()
    await callback.answer()
    if not callback.message:
        return

    edit = bool(callback.message.text and not callback.message.photo)
    await _show_categories_or_channel_gate(
        bot=bot,
        user_id=callback.from_user.id,
        lang=lang,
        settings=settings,
        user_repo=user_repo,
        book_repo=book_repo,
        message=callback.message,
        edit=edit,
    )
