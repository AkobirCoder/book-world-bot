"""Multilingual UI texts (Uzbek, Russian, English)."""

from typing import Any

CATEGORY_LABELS: dict[str, dict[str, str]] = {
    "Ingliz adabiyoti": {
        "uz": "🇬🇧 Ingliz adabiyoti",
        "ru": "🇬🇧 Английская литература",
        "en": "🇬🇧 English Literature",
    },
    "Rus adabiyoti": {
        "uz": "🇷🇺 Rus adabiyoti",
        "ru": "🇷🇺 Русская литература",
        "en": "🇷🇺 Russian Literature",
    },
    "Xitoy adabiyoti": {
        "uz": "🇨🇳 Xitoy adabiyoti",
        "ru": "🇨🇳 Китайская литература",
        "en": "🇨🇳 Chinese Literature",
    },
    "O‘zbek adabiyoti": {
        "uz": "🇺🇿 O‘zbek adabiyoti",
        "ru": "🇺🇿 Узбекская литература",
        "en": "🇺🇿 Uzbek Literature",
    },
}

TEXTS: dict[str, dict[str, str]] = {
    "choose_language": {
        "uz": "Assalomu alaykum! Kitob do‘konimizga xush kelibsiz.\nIltimos, tilni tanlang:",
        "ru": "Здравствуйте! Добро пожаловать в наш книжный магазин.\nПожалуйста, выберите язык:",
        "en": "Hello! Welcome to our bookstore.\nPlease choose your language:",
    },
    "language_saved": {
        "uz": "Til saqlandi: O‘zbekcha 🇺🇿",
        "ru": "Язык сохранён: Русский 🇷🇺",
        "en": "Language saved: English 🇬🇧",
    },
    "join_channels_prompt": {
        "uz": "Katalogni ochishdan oldin quyidagi Telegram kanal(lar)ga a’zo bo‘ling va «A’zolikni tekshirish» tugmasini bosing:",
        "ru": "Перед открытием каталога подпишитесь на указанный(е) Telegram-канал(ы) и нажмите «Проверить подписку»:",
        "en": "Before opening the catalog, please join the required Telegram channel(s) and tap «Check membership»:",
    },
    "join_channel_btn": {
        "uz": "📢 Kanalga qo‘shilish ({name})",
        "ru": "📢 Подписаться ({name})",
        "en": "📢 Join channel ({name})",
    },
    "check_membership_btn": {
        "uz": "✅ A’zolikni tekshirish",
        "ru": "✅ Проверить подписку",
        "en": "✅ Check membership",
    },
    "not_joined_yet": {
        "uz": "❌ Siz hali barcha kerakli kanallarga a’zo bo‘lmadingiz. Iltimos, avval a’zo bo‘lib qayta tekshiring.",
        "ru": "❌ Вы ещё не подписались на все обязательные каналы. Пожалуйста, подпишитесь и проверьте снова.",
        "en": "❌ You have not joined all required channels yet. Please join first and check again.",
    },
    "membership_verified": {
        "uz": "✅ A’zolik tasdiqlandi!",
        "ru": "✅ Подписка подтверждена!",
        "en": "✅ Membership verified!",
    },
    "choose_category": {
        "uz": "📚 Kitob kategoriyasini tanlang:",
        "ru": "📚 Выберите категорию книг:",
        "en": "📚 Choose a book category:",
    },
    "no_books_in_category": {
        "uz": "Bu kategoriyada hozircha kitoblar mavjud emas.",
        "ru": "В этой категории пока нет книг.",
        "en": "There are no books in this category yet.",
    },
    "catalog_header": {
        "uz": "📖 <b>{category}</b> — sahifa {page}/{total_pages} (jami: {total})\n\n",
        "ru": "📖 <b>{category}</b> — страница {page}/{total_pages} (всего: {total})\n\n",
        "en": "📖 <b>{category}</b> — page {page}/{total_pages} (total: {total})\n\n",
    },
    "catalog_footer": {
        "uz": "\nKitobni ochish uchun pastdagi raqamlardan birini tanlang:",
        "ru": "\nВыберите номер ниже, чтобы открыть книгу:",
        "en": "\nSelect a number below to open a book:",
    },
    "prev_page": {
        "uz": "⬅️ Avvalgi",
        "ru": "⬅️ Предыдущая",
        "en": "⬅️ Previous",
    },
    "next_page": {
        "uz": "Keyingi ➡️",
        "ru": "Следующая ➡️",
        "en": "Next ➡️",
    },
    "back_to_categories": {
        "uz": "📂 Kategoriyalar",
        "ru": "📂 Категории",
        "en": "📂 Categories",
    },
    "main_menu_btn": {
        "uz": "🏠 Asosiy menyu",
        "ru": "🏠 Главное меню",
        "en": "🏠 Main menu",
    },
    "buy_btn": {
        "uz": "🛒 Xarid qilish",
        "ru": "🛒 Купить",
        "en": "🛒 Buy",
    },
    "book_details": {
        "uz": (
            "📘 <b>{title}</b>\n"
            "🆔 Kitob ID: <code>{book_id}</code>\n"
            "✍️ Muallif: {author}\n"
            "📂 Kategoriya: {category}\n"
            "🏢 Nashriyot: {publisher}\n"
            "📅 Nashr sanasi: {publication_date}\n"
            "💰 Narxi: <b>{price} so‘m</b>\n"
            "📦 Mavjud nusxalar: <b>{stock} ta</b>\n\n"
            "📝 Tavsif:\n{description}"
        ),
        "ru": (
            "📘 <b>{title}</b>\n"
            "🆔 ID книги: <code>{book_id}</code>\n"
            "✍️ Автор: {author}\n"
            "📂 Категория: {category}\n"
            "🏢 Издательство: {publisher}\n"
            "📅 Дата издания: {publication_date}\n"
            "💰 Цена: <b>{price} сум</b>\n"
            "📦 В наличии: <b>{stock} шт.</b>\n\n"
            "📝 Описание:\n{description}"
        ),
        "en": (
            "📘 <b>{title}</b>\n"
            "🆔 Book ID: <code>{book_id}</code>\n"
            "✍️ Author: {author}\n"
            "📂 Category: {category}\n"
            "🏢 Publisher: {publisher}\n"
            "📅 Publication date: {publication_date}\n"
            "💰 Price: <b>{price} UZS</b>\n"
            "📦 In stock: <b>{stock}</b>\n\n"
            "📝 Description:\n{description}"
        ),
    },
    "book_not_found": {
        "uz": "Kitob topilmadi yoki faol emas.",
        "ru": "Книга не найдена или недоступна.",
        "en": "Book not found or unavailable.",
    },
    "out_of_stock": {
        "uz": "Kechirasiz, bu kitob hozircha omborda qolmagan.",
        "ru": "Извините, этой книги сейчас нет в наличии.",
        "en": "Sorry, this book is currently out of stock.",
    },
    "stale_callback": {
        "uz": "Ma’lumot yangilandi, iltimos menyudan qayta tanlang.",
        "ru": "Данные обновлены, пожалуйста, выберите снова из меню.",
        "en": "Data has changed, please select again from the menu.",
    },
    "order_confirm_book": {
        "uz": (
            "📋 <b>Buyurtma uchun kitobni tasdiqlang:</b>\n\n"
            "🆔 Kitob ID: <code>{book_id}</code>\n"
            "📘 Nomi: <b>{title}</b>\n"
            "✍️ Muallif: {author}\n"
            "📅 Nashr sanasi: {publication_date}\n"
            "💰 Narxi: <b>{price} so‘m</b>\n\n"
            "Davom etasizmi?"
        ),
        "ru": (
            "📋 <b>Подтвердите выбранную книгу:</b>\n\n"
            "🆔 ID книги: <code>{book_id}</code>\n"
            "📘 Название: <b>{title}</b>\n"
            "✍️ Автор: {author}\n"
            "📅 Дата издания: {publication_date}\n"
            "💰 Цена: <b>{price} сум</b>\n\n"
            "Продолжить?"
        ),
        "en": (
            "📋 <b>Confirm the selected book:</b>\n\n"
            "🆔 Book ID: <code>{book_id}</code>\n"
            "📘 Title: <b>{title}</b>\n"
            "✍️ Author: {author}\n"
            "📅 Publication date: {publication_date}\n"
            "💰 Price: <b>{price} UZS</b>\n\n"
            "Proceed?"
        ),
    },
    "confirm_btn": {
        "uz": "✅ Tasdiqlash",
        "ru": "✅ Подтвердить",
        "en": "✅ Confirm",
    },
    "cancel_btn": {
        "uz": "❌ Bekor qilish",
        "ru": "❌ Отменить",
        "en": "❌ Cancel",
    },
    "skip_btn": {
        "uz": "⏭ O‘tkazib yuborish",
        "ru": "⏭ Пропустить",
        "en": "⏭ Skip",
    },
    "share_phone_btn": {
        "uz": "📱 Telefon raqamni ulashish",
        "ru": "📱 Поделиться номером",
        "en": "📱 Share phone number",
    },
    "ask_customer_name": {
        "uz": "1/4. Ism va familiyangizni kiriting:",
        "ru": "1/4. Введите ваше имя и фамилию:",
        "en": "1/4. Enter your full name:",
    },
    "invalid_name": {
        "uz": "Iltimos, to‘g‘ri ism kiriting (kamida 2 ta belgi).",
        "ru": "Пожалуйста, введите корректное имя (минимум 2 символа).",
        "en": "Please enter a valid name (at least 2 characters).",
    },
    "ask_phone": {
        "uz": "2/4. Telefon raqamingizni kiriting (masalan: +998901234567) yoki pastdagi tugmani bosing:",
        "ru": "2/4. Введите номер телефона (например: +998901234567) или нажмите кнопку ниже:",
        "en": "2/4. Enter your phone number (e.g. +998901234567) or tap the button below:",
    },
    "invalid_phone": {
        "uz": "Telefon raqami noto‘g‘ri formatda. Masalan: +998901234567",
        "ru": "Неверный формат телефона. Например: +998901234567",
        "en": "Invalid phone number format. Example: +998901234567",
    },
    "ask_address": {
        "uz": "3/4. Yetkazib berish manzilini to‘liq kiriting (shahar/tuman, ko‘cha, uy):",
        "ru": "3/4. Введите полный адрес доставки (город/район, улица, дом):",
        "en": "3/4. Enter the full delivery address (city/district, street, building):",
    },
    "invalid_address": {
        "uz": "Iltimos, aniqroq manzil kiriting (kamida 5 ta belgi).",
        "ru": "Пожалуйста, введите более подробный адрес (минимум 5 символов).",
        "en": "Please enter a more detailed address (at least 5 characters).",
    },
    "ask_note": {
        "uz": "4/4. Kuryer yoki do‘kon uchun izohingiz bo‘lsa yozing, aks holda «O‘tkazib yuborish» tugmasini bosing:",
        "ru": "4/4. Напишите комментарий для курьера или магазина, либо нажмите «Пропустить»:",
        "en": "4/4. Add a note if needed, or tap «Skip»:",
    },
    "order_cancelled": {
        "uz": "❌ Buyurtma jarayoni bekor qilindi.",
        "ru": "❌ Оформление заказа отменено.",
        "en": "❌ Order process cancelled.",
    },
    "order_created_pay": {
        "uz": (
            "✅ Buyurtma yaratildi!\n"
            "🆔 Buyurtma ID: <code>{order_id}</code>\n"
            "📘 Kitob: <b>{title}</b>\n"
            "💰 To‘lov summasi: <b>{amount} so‘m</b>\n\n"
            "To‘lovni amalga oshirish uchun quyidagi tugmani bosing. "
            "Karta ma’lumotlarini bot chatiga yubormang."
        ),
        "ru": (
            "✅ Заказ создан!\n"
            "🆔 ID заказа: <code>{order_id}</code>\n"
            "📘 Книга: <b>{title}</b>\n"
            "💰 Сумма к оплате: <b>{amount} сум</b>\n\n"
            "Нажмите кнопку ниже для перехода к оплате. "
            "Не отправляйте данные карты в чат бота."
        ),
        "en": (
            "✅ Order created!\n"
            "🆔 Order ID: <code>{order_id}</code>\n"
            "📘 Book: <b>{title}</b>\n"
            "💰 Amount: <b>{amount} UZS</b>\n\n"
            "Tap the button below to pay. Never send card details in the bot chat."
        ),
    },
    "pay_webapp_btn": {
        "uz": "💳 To‘lov sahifasini ochish",
        "ru": "💳 Открыть страницу оплаты",
        "en": "💳 Open payment page",
    },
    "payment_confirmed_ask_receipt": {
        "uz": "To‘lov muvaffaqiyatli amalga oshirildi. Iltimos, to‘lov chekini yuboring.\n(Chekni rasm yoki fayl ko‘rinishida yuboring.)",
        "ru": "Оплата успешно подтверждена. Пожалуйста, отправьте чек об оплате.\n(Отправьте чек в виде фото или файла.)",
        "en": "Payment succeeded. Please send your payment receipt.\n(Send the receipt as a photo or document.)",
    },
    "send_valid_receipt": {
        "uz": "Iltimos, to‘lov chekini rasm (photo) yoki hujjat (fayl) ko‘rinishida yuboring.",
        "ru": "Пожалуйста, отправьте чек об оплате в виде фото или документа.",
        "en": "Please send the payment receipt as a photo or file.",
    },
    "receipt_accepted": {
        "uz": (
            "✅ Kitob buyurtmangiz qabul qilindi! (ID: <code>{order_id}</code>)\n"
            "🚚 Do‘konimizning rejalashtirilgan yetkazib berish muddati: 3 kun ichida.\n"
            "📞 Savol va takliflar uchun: {phone}"
        ),
        "ru": (
            "✅ Ваш заказ на книгу принят! (ID: <code>{order_id}</code>)\n"
            "🚚 Плановый срок доставки магазина: в течение 3 дней.\n"
            "📞 По вопросам и предложениям: {phone}"
        ),
        "en": (
            "✅ Your book order has been accepted! (ID: <code>{order_id}</code>)\n"
            "🚚 Planned store delivery timeframe: within 3 days.\n"
            "📞 For questions and suggestions: {phone}"
        ),
    },
    "no_paid_order_for_receipt": {
        "uz": "Sizda chek kutilayotgan tasdiqlangan to‘lovli buyurtma topilmadi.",
        "ru": "У вас нет оплаченного заказа, ожидающего чек.",
        "en": "No paid order awaiting a receipt was found.",
    },
    "menu_catalog": {
        "uz": "📚 Katalog",
        "ru": "📚 Каталог",
        "en": "📚 Catalog",
    },
    "menu_my_orders": {
        "uz": "📦 Buyurtmalarim",
        "ru": "📦 Мои заказы",
        "en": "📦 My Orders",
    },
    "menu_search": {
        "uz": "🔎 Qidirish",
        "ru": "🔎 Поиск",
        "en": "🔎 Search",
    },
    "menu_language": {
        "uz": "🌐 Tilni o‘zgartirish",
        "ru": "🌐 Сменить язык",
        "en": "🌐 Change language",
    },
    "menu_support": {
        "uz": "📞 Aloqa / Yordam",
        "ru": "📞 Контакты / Помощь",
        "en": "📞 Support / Help",
    },
    "main_menu_welcome": {
        "uz": "🏠 Asosiy menyu. Quyidagi bo‘limlardan birini tanlang:",
        "ru": "🏠 Главное меню. Выберите один из разделов ниже:",
        "en": "🏠 Main menu. Please choose an option below:",
    },
    "no_user_orders": {
        "uz": "Sizda hozircha buyurtmalar yo‘q. «📚 Katalog» orqali kitob tanlashingiz mumkin.",
        "ru": "У вас пока нет заказов. Вы можете выбрать книгу в разделе «📚 Каталог».",
        "en": "You have no orders yet. Browse «📚 Catalog» to order a book.",
    },
    "user_orders_header": {
        "uz": "📦 <b>Sizning buyurtmalaringiz (oxirgi {count} ta):</b>\n",
        "ru": "📦 <b>Ваши заказы (последние {count}):</b>\n",
        "en": "📦 <b>Your orders (latest {count}):</b>\n",
    },
    "search_prompt": {
        "uz": "🔎 Qidirayotgan kitobingiz nomi yoki muallifini kiriting:",
        "ru": "🔎 Введите название книги или имя автора для поиска:",
        "en": "🔎 Enter the book title or author name to search:",
    },
    "search_no_results": {
        "uz": "Afsuski, so‘rovingiz bo‘yicha kitob topilmadi.",
        "ru": "К сожалению, по вашему запросу книги не найдены.",
        "en": "Sorry, no books matched your search.",
    },
    "search_results_header": {
        "uz": "🔎 <b>Qidiruv natijalari:</b>\nKitobni ochish uchun tugmani bosing:",
        "ru": "🔎 <b>Результаты поиска:</b>\nНажмите кнопку, чтобы открыть книгу:",
        "en": "🔎 <b>Search results:</b>\nTap a button to open a book:",
    },
    "support_info": {
        "uz": (
            "📞 <b>Qo‘llab-quvvatlash va aloqa</b>\n\n"
            "• Telefon: {phone}\n"
            "• Rejalashtirilgan yetkazib berish muddati: 3 kun ichida\n"
            "• Katalogga o‘tish uchun «📚 Katalog» tugmasini bosing."
        ),
        "ru": (
            "📞 <b>Поддержка и контакты</b>\n\n"
            "• Телефон: {phone}\n"
            "• Плановый срок доставки: в течение 3 дней\n"
            "• Нажмите «📚 Каталог», чтобы выбрать книгу."
        ),
        "en": (
            "📞 <b>Support & Contact</b>\n\n"
            "• Phone: {phone}\n"
            "• Planned delivery timeframe: within 3 days\n"
            "• Tap «📚 Catalog» to browse books."
        ),
    },
    "admin_welcome": {
        "uz": "👑 <b>Admin paneliga xush kelibsiz!</b>\n\nQuyidagi bo‘limlardan birini tanlang:",
        "ru": "👑 <b>Добро пожаловать в админ-панель!</b>\n\nВыберите один из разделов ниже:",
        "en": "👑 <b>Welcome to the admin panel!</b>\n\nPlease choose an option below:",
    },
    "admin_access_denied": {
        "uz": "❌ Sizda admin paneliga kirish huquqi yo‘q.",
        "ru": "❌ У вас нет прав доступа к админ-панели.",
        "en": "❌ You don't have permission to access the admin panel.",
    },
    "admin_menu_orders": {
        "uz": "📋 Xarid anketalari",
        "ru": "📋 Заказы на покупку",
        "en": "📋 Purchase orders",
    },
    "admin_menu_add_book": {
        "uz": "➕ Yangi kitob yuklash",
        "ru": "➕ Загрузить новую книгу",
        "en": "➕ Upload new book",
    },
    "admin_menu_stats": {
        "uz": "📊 Statistika",
        "ru": "📊 Статистика",
        "en": "📊 Statistics",
    },
    "admin_menu_search": {
        "uz": "🔎 Qidirish",
        "ru": "🔎 Поиск",
        "en": "🔎 Search",
    },
    "admin_menu_broadcast": {
        "uz": "📢 E'lon yuklash",
        "ru": "📢 Загрузить объявление",
        "en": "📢 Upload announcement",
    },
    "admin_menu_courier": {
        "uz": "🚚 Kuryer bilan bog'lanish",
        "ru": "🚚 Связаться с курьером",
        "en": "🚚 Contact courier",
    },
    "admin_back_to_menu": {
        "uz": "⬅️ Admin menyu",
        "ru": "⬅️ Админ меню",
        "en": "⬅️ Admin menu",
    },
    "admin_back_to_customer_menu": {
        "uz": "🏠 Asosiy menyu",
        "ru": "🏠 Основное меню",
        "en": "🏠 Main menu",
    },
    "admin_prev_page": {
        "uz": "⬅️ Avvalgi",
        "ru": "⬅️ Предыдущая",
        "en": "⬅️ Previous",
    },
    "admin_next_page": {
        "uz": "Keyingi ➡️",
        "ru": "Следующая ➡️",
        "en": "Next ➡️",
    },
    "admin_all_orders": {
        "uz": "📋 Barcha buyurtmalar",
        "ru": "📋 Все заказы",
        "en": "📋 All orders",
    },
    "admin_view_receipt": {
        "uz": "🧾 Chekni ko'rish",
        "ru": "🧾 Посмотреть чек",
        "en": "🧾 View receipt",
    },
    "admin_back_to_orders": {
        "uz": "⬅️ Buyurtmalar ro'yxati",
        "ru": "⬅️ Список заказов",
        "en": "⬅️ Orders list",
    },
    "admin_finish_photos": {
        "uz": "✅ Rasmlarni yakunlash",
        "ru": "✅ Завершить фото",
        "en": "✅ Finish photos",
    },
    "admin_confirm_save": {
        "uz": "✅ Tasdiqlash va saqlash",
        "ru": "✅ Подтвердить и сохранить",
        "en": "✅ Confirm and save",
    },
    "admin_restart": {
        "uz": "🔄 Qaytadan kiritish",
        "ru": "🔄 Ввести заново",
        "en": "🔄 Restart input",
    },
    "admin_search_books": {
        "uz": "📚 Kitoblardan qidirish",
        "ru": "📚 Поиск по книгам",
        "en": "📚 Search books",
    },
    "admin_search_orders": {
        "uz": "📦 Buyurtmalardan qidirish",
        "ru": "📦 Поиск по заказам",
        "en": "📦 Search orders",
    },
    "admin_skip_photo": {
        "uz": "⏭ Rasmsiz davom etish",
        "ru": "⏭ Продолжить без фото",
        "en": "⏭ Continue without photo",
    },
    "admin_confirm_send": {
        "uz": "📢 Tasdiqlash va yuborish",
        "ru": "📢 Подтвердить и отправить",
        "en": "📢 Confirm and send",
    },
    "admin_purchase_orders": {
        "uz": "Xarid anketalari",
        "ru": "Заказы на покупку",
        "en": "Purchase orders",
    },
    "admin_select_category": {
        "uz": "Kategoriyani tanlang:",
        "ru": "Выберите категорию:",
        "en": "Select category:",
    },
    "admin_category": {
        "uz": "kategoriya",
        "ru": "категория",
        "en": "category",
    },
    "admin_no_orders": {
        "uz": "Buyurtmalar",
        "ru": "Заказы",
        "en": "Orders",
    },
    "admin_not_found": {
        "uz": " hozircha mavjud emas.",
        "ru": " пока не найдены.",
        "en": " not found.",
    },
    "admin_page": {
        "uz": "sahifa",
        "ru": "страница",
        "en": "page",
    },
    "admin_total": {
        "uz": "jami",
        "ru": "всего",
        "en": "total",
    },
    "admin_order_id": {
        "uz": "Buyurtma ID",
        "ru": "ID заказа",
        "en": "Order ID",
    },
    "admin_date": {
        "uz": "Sana",
        "ru": "Дата",
        "en": "Date",
    },
    "admin_status": {
        "uz": "Holat",
        "ru": "Статус",
        "en": "Status",
    },
    "admin_payment": {
        "uz": "To'lov",
        "ru": "Оплата",
        "en": "Payment",
    },
    "admin_telegram_profile": {
        "uz": "Telegram profili",
        "ru": "Telegram профиль",
        "en": "Telegram profile",
    },
    "admin_name": {
        "uz": "Ism",
        "ru": "Имя",
        "en": "Name",
    },
    "admin_language": {
        "uz": "Til",
        "ru": "Язык",
        "en": "Language",
    },
    "admin_customer_form": {
        "uz": "Xaridor anketasi",
        "ru": "Анкета покупателя",
        "en": "Customer form",
    },
    "admin_phone": {
        "uz": "Telefon",
        "ru": "Телефон",
        "en": "Phone",
    },
    "admin_address": {
        "uz": "Manzil",
        "ru": "Адрес",
        "en": "Address",
    },
    "admin_note": {
        "uz": "Izoh",
        "ru": "Комментарий",
        "en": "Note",
    },
    "admin_book": {
        "uz": "Kitob",
        "ru": "Книга",
        "en": "Book",
    },
    "admin_title": {
        "uz": "Nomi",
        "ru": "Название",
        "en": "Title",
    },
    "admin_price": {
        "uz": "Narxi",
        "ru": "Цена",
        "en": "Price",
    },
    "admin_receipts_count": {
        "uz": "Cheklar soni",
        "ru": "Количество чеков",
        "en": "Receipts count",
    },
    "admin_order_not_found": {
        "uz": "Buyurtma topilmadi.",
        "ru": "Заказ не найден.",
        "en": "Order not found.",
    },
    "admin_invalid_status": {
        "uz": "Noto'g'ri holat.",
        "ru": "Неверный статус.",
        "en": "Invalid status.",
    },
    "admin_status_updated": {
        "uz": "Holat yangilandi",
        "ru": "Статус обновлен",
        "en": "Status updated",
    },
    "admin_add_book_title": {
        "uz": "➕ <b>Yangi kitob yuklash</b>",
        "ru": "➕ <b>Загрузить новую книгу</b>",
        "en": "➕ <b>Upload new book</b>",
    },
    "admin_enter_book_title": {
        "uz": "Kitob nomini kiriting",
        "ru": "Введите название книги",
        "en": "Enter book title",
    },
    "admin_invalid_title_length": {
        "uz": "Kitob nomi 2 dan 200 belgigacha bo'lishi kerak.",
        "ru": "Название книги должно быть от 2 до 200 символов.",
        "en": "Book title must be 2 to 200 characters.",
    },
    "admin_enter_book_description": {
        "uz": "Kitob tavsifini kiriting",
        "ru": "Введите описание книги",
        "en": "Enter book description",
    },
    "admin_invalid_description_length": {
        "uz": "Tavsif 5 dan 2000 belgigacha bo'lishi kerak.",
        "ru": "Описание должно быть от 5 до 2000 символов.",
        "en": "Description must be 5 to 2000 characters.",
    },
    "admin_enter_author": {
        "uz": "Muallif ismini kiriting",
        "ru": "Введите имя автора",
        "en": "Enter author name",
    },
    "admin_invalid_author": {
        "uz": "Muallif nomi noto'g'ri.",
        "ru": "Неверное имя автора.",
        "en": "Invalid author name.",
    },
    "admin_select_or_enter_category": {
        "uz": "Kategoriyani tanlang yoki yangi kategoriya nomini yozib yuboring",
        "ru": "Выберите категорию или введите название новой категории",
        "en": "Select category or enter new category name",
    },
    "admin_category_not_found": {
        "uz": "Kategoriya topilmadi.",
        "ru": "Категория не найдена.",
        "en": "Category not found.",
    },
    "admin_selected": {
        "uz": "Tanlandi",
        "ru": "Выбрано",
        "en": "Selected",
    },
    "admin_enter_publisher": {
        "uz": "Nashriyot nomini kiriting",
        "ru": "Введите название издательства",
        "en": "Enter publisher name",
    },
    "admin_invalid_publisher": {
        "uz": "Nashriyot nomi noto'g'ri.",
        "ru": "Неверное название издательства.",
        "en": "Invalid publisher name.",
    },
    "admin_enter_publication_date": {
        "uz": "Nashr sanasini kiriting",
        "ru": "Введите дату издания",
        "en": "Enter publication date",
    },
    "admin_invalid_pub_date": {
        "uz": "Nashr sanasi noto'g'ri. Masalan: 2024 yoki 2024-05-10",
        "ru": "Неверная дата издания. Например: 2024 или 2024-05-10",
        "en": "Invalid publication date. Example: 2024 or 2024-05-10",
    },
    "admin_enter_price_uzs": {
        "uz": "Kitob narxini so'mda kiriting",
        "ru": "Введите цену книги в сумах",
        "en": "Enter book price in UZS",
    },
    "admin_invalid_price": {
        "uz": "Narx musbat butun son bo'lishi kerak (masalan: 85000).",
        "ru": "Цена должна быть положительным целым числом (например: 85000).",
        "en": "Price must be a positive integer (e.g.: 85000).",
    },
    "admin_enter_stock": {
        "uz": "Ombordagi nusxalar sonini kiriting",
        "ru": "Введите количество экземпляров на складе",
        "en": "Enter stock quantity",
    },
    "admin_invalid_stock": {
        "uz": "Nusxalar soni 0 yoki musbat butun son bo'lishi kerak.",
        "ru": "Количество экземпляров должно быть 0 или положительным целым числом.",
        "en": "Stock must be 0 or a positive integer.",
    },
    "admin_send_photos": {
        "uz": "Kitob rasmlarini (1 yoki bir nechta) yuboring",
        "ru": "Отправьте фото книги (1 или несколько)",
        "en": "Send book photos (1 or multiple)",
    },
    "admin_all_photos_sent": {
        "uz": "Barcha rasmlarni yuborib bo'lgach",
        "ru": "После отправки всех фото",
        "en": "After sending all photos",
    },
    "admin_finish_photos": {
        "uz": "✅ Rasmlarni yakunlash",
        "ru": "✅ Завершить фото",
        "en": "✅ Finish photos",
    },
    "admin_at_least_one_photo": {
        "uz": "Kamida 1 ta rasm yuborishingiz kerak.",
        "ru": "Необходимо отправить минимум 1 фото.",
        "en": "You must send at least 1 photo.",
    },
    "admin_confirm_book_info": {
        "uz": "Kitob ma'lumotlarini tasdiqlang",
        "ru": "Подтвердите информацию о книге",
        "en": "Confirm book information",
    },
    "admin_for_review": {
        "uz": "Tekshirish uchun:",
        "ru": "Для проверки:",
        "en": "For review:",
    },
    "admin_description": {
        "uz": "Tavsif",
        "ru": "Описание",
        "en": "Description",
    },
    "admin_publisher": {
        "uz": "Nashriyot",
        "ru": "Издательство",
        "en": "Publisher",
    },
    "admin_publication_date": {
        "uz": "Nashr sanasi",
        "ru": "Дата издания",
        "en": "Publication date",
    },
    "admin_stock": {
        "uz": "Omborda",
        "ru": "На складе",
        "en": "In stock",
    },
    "admin_photos_count": {
        "uz": "Rasmlar soni",
        "ru": "Количество фото",
        "en": "Photos count",
    },
    "admin_photo_accepted": {
        "uz": "Rasm qabul qilindi",
        "ru": "Фото принято",
        "en": "Photo accepted",
    },
    "admin_send_more_or_finish": {
        "uz": "Yana rasm yuboring yoki 'Rasmlarni yakunlash'ni bosing",
        "ru": "Отправьте еще фото или нажмите 'Завершить фото'",
        "en": "Send more photos or press 'Finish photos'",
    },
    "admin_send_photo_or_finish": {
        "uz": "Iltimos, rasm yuboring yoki 'Rasmlarni yakunlash' tugmasini bosing.",
        "ru": "Пожалуйста, отправьте фото или нажмите кнопку 'Завершить фото'.",
        "en": "Please send a photo or press the 'Finish photos' button.",
    },
    "admin_book_saved": {
        "uz": "Kitob saqlandi!",
        "ru": "Книга сохранена!",
        "en": "Book saved!",
    },
    "admin_cancelled": {
        "uz": "Bekor qilindi.",
        "ru": "Отменено.",
        "en": "Cancelled.",
    },
    "admin_book_upload_cancelled": {
        "uz": "❌ Kitob yuklash bekor qilindi.",
        "ru": "❌ Загрузка книги отменена.",
        "en": "❌ Book upload cancelled.",
    },
    "admin_restarted": {
        "uz": "Qaytadan boshlandi.",
        "ru": "Начато заново.",
        "en": "Restarted.",
    },
    "admin_restart_input": {
        "uz": "Qaytadan kiritish.",
        "ru": "Ввод заново.",
        "en": "Restart input.",
    },
    "admin_book_added_success": {
        "uz": "Kitob muvaffaqiyatli bazaga qo'shildi",
        "ru": "Книга успешно добавлена в базу",
        "en": "Book successfully added to database",
    },
    "admin_unique_book_id": {
        "uz": "Yagona kitob ID",
        "ru": "Уникальный ID книги",
        "en": "Unique book ID",
    },
    "admin_store_statistics": {
        "uz": "Do'kon statistikasi",
        "ru": "Статистика магазина",
        "en": "Store statistics",
    },
    "admin_total_book_titles": {
        "uz": "Jami kitob nomlari",
        "ru": "Всего названий книг",
        "en": "Total book titles",
    },
    "admin_total_stock_copies": {
        "uz": "Ombordagi jami nusxalar",
        "ru": "Всего экземпляров на складе",
        "en": "Total stock copies",
    },
    "admin_total_orders": {
        "uz": "Jami buyurtmalar",
        "ru": "Всего заказов",
        "en": "Total orders",
    },
    "admin_confirmed_payments": {
        "uz": "Tasdiqlangan to'lovlar",
        "ru": "Подтвержденные платежи",
        "en": "Confirmed payments",
    },
    "admin_total_confirmed_sales": {
        "uz": "Jami tasdiqlangan sotuv summasi",
        "ru": "Общая сумма подтвержденных продаж",
        "en": "Total confirmed sales amount",
    },
    "admin_search": {
        "uz": "Qidirish",
        "ru": "Поиск",
        "en": "Search",
    },
    "admin_which_section_to_search": {
        "uz": "Qaysi bo'limdan qidirmoqchisiz?",
        "ru": "В каком разделе искать?",
        "en": "Which section to search?",
    },
    "admin_enter_book_id_title_author": {
        "uz": "Kitob ID, nomi yoki muallifini kiriting:",
        "ru": "Введите ID книги, название или автора:",
        "en": "Enter book ID, title or author:",
    },
    "admin_enter_order_id_or_user_id": {
        "uz": "Buyurtma ID (masalan: ORD-...) yoki Telegram user ID kiriting:",
        "ru": "Введите ID заказа (например: ORD-...) или Telegram user ID:",
        "en": "Enter order ID (e.g.: ORD-...) or Telegram user ID:",
    },
    "admin_book_search_results": {
        "uz": "Kitoblar bo'yicha natijalar",
        "ru": "Результаты по книгам",
        "en": "Book search results",
    },
    "admin_order_search_results": {
        "uz": "Buyurtmalar bo'yicha natijalar",
        "ru": "Результаты по заказам",
        "en": "Order search results",
    },
    "admin_no_books_found": {
        "uz": "Hech qanday kitob topilmadi.",
        "ru": "Ни одна книга не найдена.",
        "en": "No books found.",
    },
    "admin_no_orders_found": {
        "uz": "Hech qanday buyurtma topilmadi.",
        "ru": "Ни один заказ не найден.",
        "en": "No orders found.",
    },
    "admin_upload_announcement": {
        "uz": "E'lon yuklash",
        "ru": "Загрузить объявление",
        "en": "Upload announcement",
    },
    "admin_enter_announcement_text": {
        "uz": "Foydalanuvchilarga yuboriladigan e'lon matnini kiriting:",
        "ru": "Введите текст объявления для отправки пользователям:",
        "en": "Enter announcement text to send to users:",
    },
    "admin_invalid_announcement_length": {
        "uz": "Matn 3 dan 3500 belgigacha bo'lishi kerak.",
        "ru": "Текст должен быть от 3 до 3500 символов.",
        "en": "Text must be 3 to 3500 characters.",
    },
    "admin_text_accepted": {
        "uz": "Matn qabul qilindi.",
        "ru": "Текст принят.",
        "en": "Text accepted.",
    },
    "admin_send_optional_photo": {
        "uz": "Ixtiyoriy rasm yuboring yoki",
        "ru": "Отправьте необязательное фото или",
        "en": "Send optional photo or",
    },
    "admin_skip_photo": {
        "uz": "⏭ Rasmsiz davom etish",
        "ru": "⏭ Продолжить без фото",
        "en": "⏭ Continue without photo",
    },
    "admin_announcement_preview_no_photo": {
        "uz": "E'lon ko'rinishi (rasmsiz)",
        "ru": "Вид объявления (без фото)",
        "en": "Announcement preview (no photo)",
    },
    "admin_announcement_preview": {
        "uz": "E'lon ko'rinishi",
        "ru": "Вид объявления",
        "en": "Announcement preview",
    },
    "admin_announcement_cancelled": {
        "uz": "E'lon bekor qilindi.",
        "ru": "Объявление отменено.",
        "en": "Announcement cancelled.",
    },
    "admin_sending_announcement": {
        "uz": "E'lon yuborilmoqda...",
        "ru": "Объявление отправляется...",
        "en": "Sending announcement...",
    },
    "admin_announcement_completed": {
        "uz": "E'lon yakunlandi",
        "ru": "Объявление завершено",
        "en": "Announcement completed",
    },
    "admin_total_audience": {
        "uz": "Jami auditoriya",
        "ru": "Всего аудитория",
        "en": "Total audience",
    },
    "admin_sent": {
        "uz": "Yuborildi",
        "ru": "Отправлено",
        "en": "Sent",
    },
    "admin_failed": {
        "uz": "Yetib bormadi",
        "ru": "Не доставлено",
        "en": "Failed",
    },
    "admin_courier_delivery_info": {
        "uz": "Kuryer uchun yetkazib berish ma'lumotlari",
        "ru": "Информация для доставки курьером",
        "en": "Courier delivery information",
    },
    "admin_no_orders_for_courier": {
        "uz": "Hozircha kuryerga topshirish uchun tayyor buyurtmalar yo'q.",
        "ru": "Пока нет заказов, готовых к передаче курьеру.",
        "en": "No orders ready for courier handoff.",
    },
    "admin_invalid_category_length": {
        "uz": "Kategoriya nomi 2 dan 80 belgigacha bo'lishi kerak.",
        "ru": "Название категории должно быть от 2 до 80 символов.",
        "en": "Category name must be 2 to 80 characters.",
    },
}


def t(lang: str, key: str, **kwargs: Any) -> str:
    """Return localized string for key with safe fallback to Uzbek."""
    lang_code = lang if lang in {"uz", "ru", "en"} else "uz"
    entry = TEXTS.get(key, {})
    template = entry.get(lang_code) or entry.get("uz") or key
    return template.format(**kwargs) if kwargs else template


def category_label(lang: str, category: str) -> str:
    """Return localized label for default categories, or raw name for custom ones."""
    lang_code = lang if lang in {"uz", "ru", "en"} else "uz"
    if category in CATEGORY_LABELS:
        return CATEGORY_LABELS[category].get(lang_code, category)
    return f"📚 {category}"


def format_uzs(amount: int) -> str:
    """Format integer UZS amount with space thousands separators."""
    return f"{int(amount):,}".replace(",", " ")
