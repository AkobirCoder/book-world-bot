"""Payment provider interface, signed callback verification, and WebApp auth."""

import base64
import hashlib
import hmac
import json
from dataclasses import dataclass
from typing import Protocol
from urllib.parse import parse_qsl, urlencode

from app.config import Settings


@dataclass
class PaymentSession:
    provider: str
    checkout_url: str
    is_test_mode: bool
    configured: bool
    note: str


class PaymentProvider(Protocol):
    name: str

    def build_session(self, order: dict, settings: Settings) -> PaymentSession: ...


class PaymeProvider:
    name = "payme"

    def build_session(self, order: dict, settings: Settings) -> PaymentSession:
        amount_tiyin = int(order["amount_uzs"]) * 100
        if settings.payment_mode == "production" and settings.payme_configured:
            payload = (
                f"m={settings.payme_merchant_id};"
                f"ac.order_id={order['order_id']};"
                f"a={amount_tiyin}"
            )
            encoded = base64.b64encode(payload.encode("utf-8")).decode("ascii")
            return PaymentSession(
                provider=self.name,
                checkout_url=f"{settings.payme_checkout_url.rstrip('/')}/{encoded}",
                is_test_mode=False,
                configured=True,
                note="Payme rasmiy to‘lov sahifasi",
            )
        return PaymentSession(
            provider=self.name,
            checkout_url="",
            is_test_mode=True,
            configured=settings.payme_configured,
            note="Test rejimi: haqiqiy Payme merchant kalitlari kiritilmagan.",
        )

    @staticmethod
    def verify_basic_auth(auth_header: str | None, secret_key: str) -> bool:
        """Verify Payme Merchant API Basic Auth header."""
        if not auth_header or not auth_header.startswith("Basic ") or not secret_key:
            return False
        try:
            decoded = base64.b64decode(auth_header[6:].strip()).decode("utf-8")
            login, password = decoded.split(":", 1)
        except Exception:
            return False
        return login == "Paycom" and hmac.compare_digest(password, secret_key)


class ClickProvider:
    name = "click"

    def build_session(self, order: dict, settings: Settings) -> PaymentSession:
        if settings.payment_mode == "production" and settings.click_configured:
            params = urlencode(
                {
                    "service_id": settings.click_service_id,
                    "merchant_id": settings.click_merchant_id,
                    "amount": int(order["amount_uzs"]),
                    "transaction_param": order["order_id"],
                }
            )
            return PaymentSession(
                provider=self.name,
                checkout_url=f"{settings.click_checkout_url.rstrip('/')}?{params}",
                is_test_mode=False,
                configured=True,
                note="Click rasmiy to‘lov sahifasi",
            )
        return PaymentSession(
            provider=self.name,
            checkout_url="",
            is_test_mode=True,
            configured=settings.click_configured,
            note="Test rejimi: haqiqiy Click merchant kalitlari kiritilmagan.",
        )

    @staticmethod
    def verify_signature(
        click_trans_id: str,
        service_id: str,
        secret_key: str,
        merchant_trans_id: str,
        amount: str,
        action: str,
        sign_time: str,
        sign_string: str,
        merchant_prepare_id: str = "",
    ) -> bool:
        """Verify Click SHOP API MD5 signature."""
        if not secret_key:
            return False
        raw = (
            f"{click_trans_id}{service_id}{secret_key}{merchant_trans_id}"
            f"{merchant_prepare_id}{amount}{action}{sign_time}"
        )
        expected = hashlib.md5(raw.encode("utf-8")).hexdigest()
        return hmac.compare_digest(expected.lower(), sign_string.lower())


def verify_telegram_webapp_init_data(init_data: str, bot_token: str) -> dict | None:
    """Validate Telegram WebApp initData HMAC-SHA256 signature.

    Returns parsed user dict if valid, or None if invalid.
    """
    if not init_data or not bot_token:
        return None
    pairs = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = pairs.pop("hash", None)
    if not received_hash:
        return None

    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    secret_key = hmac.new(
        b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256
    ).digest()
    computed_hash = hmac.new(
        secret_key, data_check_string.encode("utf-8"), hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(computed_hash, received_hash):
        return None

    user_raw = pairs.get("user")
    if not user_raw:
        return None
    try:
        return json.loads(user_raw)
    except json.JSONDecodeError:
        return None
