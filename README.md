# Telegram Kitob Do‘koni Boti (`aiogram 3.x` + `MongoDB` + `FastAPI WebApp`)

Telegram’da kitob sotish uchun mo‘ljallangan to‘liq modulli boshlang‘ich loyiha. Loyiha **xaridor** va **admin/sotuvchi** oqimlarini, **o‘zbek / rus / ingliz** tillarini, **MongoDB**da bardavom FSM va ma’lumotlar bazasini hamda **Telegram Web App** to‘lov sahifasi va **Payme / Click** imzolangan webhook oqimini o‘z ichiga oladi.

## Loyiha tuzilmasi

```text
telegram-book-bot/
├── .env.example              # Muhit o‘zgaruvchilari namunasi
├── docker-compose.yml        # MongoDB development konteyneri
├── requirements.txt          # Python kutubxonalari
├── main.py                   # Bot polling va FastAPI WebApp serverini ishga tushirish
├── app/
│   ├── config.py             # .env sozlamalarini o‘qish (Pydantic Settings)
│   ├── i18n/texts.py         # O‘zbek, rus va ingliz tilidagi matnlar
│   ├── database/
│   │   ├── client.py         # Motor ulanishi va MongoDB indekslari
│   │   ├── fsm_storage.py    # MongoDB’da saqlanuvchi aiogram FSM storage
│   │   └── repositories.py   # Books, Users, Orders, Payments repozitoriylari
│   ├── services/
│   │   ├── channel_guard.py  # Majburiy Telegram kanal a’zoligini tekshirish
│   │   ├── payment_service.py# Payme/Click provayder interfeysi, imzo va initData tekshiruvi
│   │   └── notification_service.py # To‘lov tasdiqlanganda xabar va rate-limitli e’lon yuborish
│   ├── bot/
│   │   ├── states.py         # FSM holatlari
│   │   ├── filters.py        # Server-tomon AdminFilter va CallbackData fabrikalari
│   │   ├── middlewares.py    # Foydalanuvchi tilini yuklash middleware
│   │   ├── keyboards/        # Xaridor va admin tugmalari
│   │   └── routers/          # start, catalog, order, admin routerlari
│   └── web/
│       ├── app.py            # FastAPI WebApp API va Payme/Click webhook endpointlari
│       └── static/           # Telegram Web App frontend (HTML/CSS/JS)
└── tests/
    └── test_core.py          # Asosiy modullar uchun unit testlar
```

## 1. BotFather orqali bot yaratish

1. Telegram’da `@BotFather` ga kiring va `/newbot` buyrug‘ini yuboring.
2. Bot nomi va `username` kiriting, olingan tokenni `.env` faylidagi `BOT_TOKEN` ga yozing.
3. Telegram Web App tugmasi ishlashi uchun `/setmenubutton` yoki inline `WebAppInfo` HTTPS URL talab qiladi. Mahalliy testda `ngrok` yoki Cloudflare Tunnel orqali HTTPS manzil olib `WEBAPP_URL` ga yozing.

## 2. Admin ID va Majburiy Kanal sozlamalari

- **Admin ID**: Telegram’da `@userinfobot` orqali o‘z raqamli ID’ingizni oling va `.env` dagi `ADMIN_IDS=123456789,987654321` qatoriga vergul bilan yozing. Admin paneliga `/admin` buyrug‘i orqali kiriladi.
- **Majburiy kanal a’zoligi (`REQUIRED_CHANNELS`)**:
  - Kanal username (`@kanal_nomi`) yoki manfiy kanal ID (`-1001234567890`) ko‘rinishida vergul bilan yozing.
  - Bot `get_chat_member` orqali tekshira olishi uchun **botni shu kanal(lar)ga administrator qilib qo‘shishingiz shart** (kamida a’zolarni ko‘rish huquqi bilan).
  - Agar majburiy kanal kerak bo‘lmasa, `REQUIRED_CHANNELS=` ni bo‘sh qoldiring.

## 3. MongoDB’ni ishga tushirish (Docker Compose)

```bash
docker compose up -d
```

MongoDB `mongodb://localhost:27017` manzilida ishga tushadi. `.env` faylida `MONGODB_URI` va `DATABASE_NAME` ni moslang.

## 4. Payme va Click Merchant sozlamalari (Test vs Production)

- **Test rejimi (`PAYMENT_MODE=test`)**:
  - Haqiqiy Payme/Click merchant kalitlari kiritilmagan holatda Web App sahifasida aniq **TEST REJIMI** belgisi chiqadi va faqat lokal sinov uchun `/api/payments/test-simulate` orqali webhook jarayoni simulyatsiya qilinadi. Bu rejimda haqiqiy pul yechilmaydi.
- **Production rejimi (`PAYMENT_MODE=production`)**:
  - `.env` da `PAYME_MERCHANT_ID`, `PAYME_SECRET_KEY` va/yoki `CLICK_MERCHANT_ID`, `CLICK_SERVICE_ID`, `CLICK_SECRET_KEY` ni to‘ldiring.
  - Payme kabinetida JSON-RPC endpoint sifatida `https://<domeningiz>/api/payments/payme/webhook` manzilini ko‘rsating (`Basic Paycom:<PAYME_SECRET_KEY>` orqali tekshiriladi).
  - Click kabinetida Prepare/Complete URL sifatida `https://<domeningiz>/api/payments/click/prepare` va `https://<domeningiz>/api/payments/click/complete` manzillarini ko‘rsating (MD5 `sign_string` orqali tekshiriladi).
  - Production rejimida `/api/payments/test-simulate` avtomatik ravishda bloklanadi (`403 Forbidden`) va `/api/orders/{order_id}` Telegram `X-Telegram-Init-Data` HMAC-SHA256 imzosini majburiy tekshiradi.

## 5. Loyihani o‘rnatish va ishga tushirish

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux/macOS:
# source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# .env faylini tahrirlang (BOT_TOKEN, ADMIN_IDS, MONGODB_URI va h.k.)

python main.py
```

## Qabul qilingan taxminlar (Assumptions)

1. Har bir buyurtmada xaridor bitta kitobdan 1 nusxa buyurtma qiladi (`quantity=1`); ombordagi qoldiq buyurtma yaratilishida atomik tarzda kamaytiriladi va buyurtma `bekor qilindi` holatiga o‘tkazilganda bir marta qaytariladi.
2. Kitob rasmlari Telegram serverlarida `telegram_file_ids` ko‘rinishida saqlanadi; bir nechta rasm bo‘lsa `send_media_group` + alohida batafsil ma’lumot va tugmalar xabari yuboriladi.
3. Kuryer xizmatlari uchun tashqi API ulanmagan; «Kuryer bilan bog‘lanish» bo‘limi admin uchun tayyor buyurtmalar ro‘yxati, telefon va manzilni jamlab beradi.
4. Yetkazib berish muddati («3 kun ichida») do‘konning rejalashtirilgan muddati sifatida ko‘rsatiladi; qo‘llab-quvvatlash raqami `.env` dagi `SUPPORT_PHONE` orqali o‘zgartiriladi.
# book-world-bot
