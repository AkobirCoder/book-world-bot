"""Unit tests for configuration, i18n, payment signatures, and Telegram WebApp auth."""

import base64
import hashlib
import hmac
import json
from urllib.parse import urlencode

from app.bot.filters import BookSelectCB, CategoryCB
from app.config import Settings
from app.i18n import format_uzs, t
from app.services.payment_service import (
    ClickProvider,
    PaymeProvider,
    verify_telegram_webapp_init_data,
)


def test_settings_parsing() -> None:
    s = Settings(
        BOT_TOKEN="123456:ABC-valid-token",
        ADMIN_IDS="111, 222, invalid, 333",
        REQUIRED_CHANNELS="@chan1, -1001234567890",
    )
    assert s.admin_ids == {111, 222, 333}
    assert s.required_channels == ["@chan1", "-1001234567890"]


def test_i18n_and_formatting() -> None:
    assert "tilni tanlang" in t("uz", "choose_language").lower()
    assert "язык" in t("ru", "choose_language").lower()
    assert "language" in t("en", "choose_language").lower()
    assert format_uzs(125000) == "125 000"


def test_callback_data_under_64_bytes() -> None:
    cat_cb = CategoryCB(cat_idx=12, page=3).pack()
    book_cb = BookSelectCB(cat_idx=12, page=3, book_id="BK-A1B2C3").pack()
    assert len(cat_cb.encode("utf-8")) <= 64
    assert len(book_cb.encode("utf-8")) <= 64
    unpacked = BookSelectCB.unpack(book_cb)
    assert unpacked.book_id == "BK-A1B2C3"
    assert unpacked.page == 3


def test_payme_basic_auth() -> None:
    secret = "payme-secret-123"
    token = base64.b64encode(f"Paycom:{secret}".encode()).decode()
    assert PaymeProvider.verify_basic_auth(f"Basic {token}", secret) is True
    assert PaymeProvider.verify_basic_auth(f"Basic {token}", "wrong") is False
    assert PaymeProvider.verify_basic_auth("Bearer xyz", secret) is False


def test_click_md5_signature() -> None:
    secret = "click-secret"
    raw = "tx1" + "svc1" + secret + "ORD-123" + "" + "50000" + "0" + "2026-01-01"
    sign = hashlib.md5(raw.encode("utf-8")).hexdigest()
    assert (
        ClickProvider.verify_signature(
            click_trans_id="tx1",
            service_id="svc1",
            secret_key=secret,
            merchant_trans_id="ORD-123",
            amount="50000",
            action="0",
            sign_time="2026-01-01",
            sign_string=sign,
        )
        is True
    )
    assert (
        ClickProvider.verify_signature(
            click_trans_id="tx1",
            service_id="svc1",
            secret_key=secret,
            merchant_trans_id="ORD-123",
            amount="50000",
            action="0",
            sign_time="2026-01-01",
            sign_string="0000",
        )
        is False
    )


def test_webapp_init_data_verification() -> None:
    bot_token = "123456:TEST_TOKEN"
    user_json = json.dumps({"id": 999888, "first_name": "Ali"})
    data = {"auth_date": "1700000000", "query_id": "AAH", "user": user_json}
    check_str = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))
    secret = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    data["hash"] = hmac.new(secret, check_str.encode(), hashlib.sha256).hexdigest()
    init_data = urlencode(data)

    parsed = verify_telegram_webapp_init_data(init_data, bot_token)
    assert parsed is not None
    assert parsed["id"] == 999888
    assert verify_telegram_webapp_init_data(init_data, "wrong-token") is None
