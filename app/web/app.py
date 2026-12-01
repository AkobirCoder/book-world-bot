"""FastAPI server for Telegram Web App payment UI and signed provider webhooks."""

import logging
import secrets
from pathlib import Path
from typing import Any

from aiogram import Bot
from aiogram.fsm.storage.base import BaseStorage
from fastapi import FastAPI, Form, Header, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.config import Settings
from app.database.repositories import OrderRepository, PaymentRepository, UserRepository
from app.services.notification_service import notify_payment_confirmed
from app.services.payment_service import (
    ClickProvider,
    PaymeProvider,
    verify_telegram_webapp_init_data,
)

logger = logging.getLogger(__name__)
STATIC_DIR = Path(__file__).parent / "static"


class TestPaymentRequest(BaseModel):
    order_id: str
    provider: str  # "payme" | "click"


def create_web_app(
    settings: Settings,
    bot: Bot,
    storage: BaseStorage,
    order_repo: OrderRepository,
    payment_repo: PaymentRepository,
    user_repo: UserRepository,
) -> FastAPI:
    app = FastAPI(title="Telegram Book Store WebApp & Payments", docs_url=None, redoc_url=None)
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    payme_provider = PaymeProvider()
    click_provider = ClickProvider()

    async def _finalize_verified_payment(
        order_id: str,
        provider: str,
        provider_tx_id: str,
        amount_uzs: int,
        webhook_event_id: str,
    ) -> bool:
        """Record payment idempotently and notify customer only once."""
        is_new, _ = await payment_repo.record_verified_payment(
            order_id=order_id,
            provider=provider,
            provider_transaction_id=provider_tx_id,
            amount_uzs=amount_uzs,
            webhook_event_id=webhook_event_id,
        )
        if not is_new:
            logger.info("Duplicate webhook ignored: %s", webhook_event_id)
            return False

        updated_order = await order_repo.mark_paid(order_id=order_id, provider=provider)
        if not updated_order:
            return False

        lang = await user_repo.get_language(
            int(updated_order["telegram_user_id"]),
            default=settings.default_language,
        )
        await notify_payment_confirmed(
            bot=bot,
            storage=storage,
            order=updated_order,
            lang=lang,
        )
        return True

    @app.get("/")
    async def serve_webapp() -> FileResponse:
        return FileResponse(STATIC_DIR / "index.html")

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok", "payment_mode": settings.payment_mode}

    @app.get("/api/orders/{order_id}")
    async def get_order_for_payment(
        order_id: str,
        x_telegram_init_data: str | None = Header(default=None),
    ) -> dict[str, Any]:
        tg_user = verify_telegram_webapp_init_data(
            x_telegram_init_data or "", settings.bot_token
        )
        if settings.payment_mode == "production" and tg_user is None:
            raise HTTPException(status_code=401, detail="Invalid Telegram WebApp initData")

        order = await order_repo.get_by_order_id(order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")

        if tg_user is not None and int(tg_user.get("id", 0)) != int(order["telegram_user_id"]):
            raise HTTPException(status_code=403, detail="Access denied")

        sessions = {}
        if settings.payment_provider in {"all", "payme"}:
            s = payme_provider.build_session(order, settings)
            sessions["payme"] = {
                "checkout_url": s.checkout_url,
                "is_test_mode": s.is_test_mode,
                "configured": s.configured,
                "note": s.note,
            }
        if settings.payment_provider in {"all", "click"}:
            s = click_provider.build_session(order, settings)
            sessions["click"] = {
                "checkout_url": s.checkout_url,
                "is_test_mode": s.is_test_mode,
                "configured": s.configured,
                "note": s.note,
            }

        book = order.get("book_snapshot") or {}
        return {
            "order_id": order["order_id"],
            "book_title": book.get("title", ""),
            "book_id": book.get("book_id", ""),
            "amount_uzs": order["amount_uzs"],
            "payment_status": order["payment_status"],
            "order_status": order["order_status"],
            "payment_mode": settings.payment_mode,
            "providers": sessions,
        }

    @app.post("/api/payments/test-simulate")
    async def simulate_test_payment(
        payload: TestPaymentRequest,
        x_telegram_init_data: str | None = Header(default=None),
    ) -> dict[str, Any]:
        """Test-only payment simulation endpoint; disabled in production mode."""
        if settings.payment_mode != "test":
            raise HTTPException(
                status_code=403,
                detail="Test payment simulation is disabled in production mode.",
            )
        if payload.provider not in {"payme", "click"}:
            raise HTTPException(status_code=400, detail="Unsupported provider")

        order = await order_repo.get_by_order_id(payload.order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")

        tg_user = verify_telegram_webapp_init_data(
            x_telegram_init_data or "", settings.bot_token
        )
        if tg_user is not None and int(tg_user.get("id", 0)) != int(order["telegram_user_id"]):
            raise HTTPException(status_code=403, detail="Access denied")

        if order["payment_status"] == "paid":
            return {"ok": True, "already_paid": True, "order_id": order["order_id"]}

        tx_id = f"TEST-{secrets.token_hex(4).upper()}"
        event_id = f"test:{payload.provider}:{order['order_id']}"
        await _finalize_verified_payment(
            order_id=order["order_id"],
            provider=payload.provider,
            provider_tx_id=tx_id,
            amount_uzs=int(order["amount_uzs"]),
            webhook_event_id=event_id,
        )
        return {"ok": True, "mode": "test", "order_id": order["order_id"], "tx_id": tx_id}

    @app.post("/api/payments/payme/webhook")
    async def payme_webhook(
        request: Request,
        authorization: str | None = Header(default=None),
    ) -> JSONResponse:
        """Payme Merchant JSON-RPC endpoint (Basic Auth verified)."""
        if not PaymeProvider.verify_basic_auth(authorization, settings.payme_secret_key):
            return JSONResponse(
                status_code=200,
                content={"error": {"code": -32504, "message": "Unauthorized"}, "id": None},
            )

        body = await request.json()
        rpc_id = body.get("id")
        method = body.get("method")
        params = body.get("params") or {}
        account = params.get("account") or {}
        order_id = str(account.get("order_id", ""))

        if method == "CheckPerformTransaction":
            order = await order_repo.get_by_order_id(order_id)
            if not order:
                return JSONResponse({"error": {"code": -31050, "message": "Order not found"}, "id": rpc_id})
            expected_tiyin = int(order["amount_uzs"]) * 100
            if int(params.get("amount", 0)) != expected_tiyin:
                return JSONResponse({"error": {"code": -31001, "message": "Incorrect amount"}, "id": rpc_id})
            return JSONResponse({"result": {"allow": True}, "id": rpc_id})

        if method == "PerformTransaction":
            tx_id = str(params.get("id", ""))
            order = await order_repo.get_by_order_id(order_id)
            if not order:
                return JSONResponse({"error": {"code": -31003, "message": "Transaction/order not found"}, "id": rpc_id})
            await _finalize_verified_payment(
                order_id=order_id,
                provider="payme",
                provider_tx_id=tx_id,
                amount_uzs=int(order["amount_uzs"]),
                webhook_event_id=f"payme:{tx_id}",
            )
            return JSONResponse({"result": {"transaction": tx_id, "state": 2}, "id": rpc_id})

        return JSONResponse({"error": {"code": -32601, "message": "Method not found"}, "id": rpc_id})

    @app.post("/api/payments/click/prepare")
    async def click_prepare(
        click_trans_id: str = Form(...),
        service_id: str = Form(...),
        merchant_trans_id: str = Form(...),
        amount: str = Form(...),
        action: str = Form(...),
        sign_time: str = Form(...),
        sign_string: str = Form(...),
    ) -> dict[str, Any]:
        """Click SHOP API Prepare callback."""
        if not ClickProvider.verify_signature(
            click_trans_id=click_trans_id,
            service_id=service_id,
            secret_key=settings.click_secret_key,
            merchant_trans_id=merchant_trans_id,
            amount=amount,
            action=action,
            sign_time=sign_time,
            sign_string=sign_string,
        ):
            return {"error": -1, "error_note": "SIGN CHECK FAILED"}

        order = await order_repo.get_by_order_id(merchant_trans_id)
        if not order:
            return {"error": -5, "error_note": "Order does not exist"}
        if int(float(amount)) != int(order["amount_uzs"]):
            return {"error": -2, "error_note": "Incorrect parameter amount"}

        return {
            "click_trans_id": click_trans_id,
            "merchant_trans_id": merchant_trans_id,
            "merchant_prepare_id": order["order_id"],
            "error": 0,
            "error_note": "Success",
        }

    @app.post("/api/payments/click/complete")
    async def click_complete(
        click_trans_id: str = Form(...),
        service_id: str = Form(...),
        merchant_trans_id: str = Form(...),
        merchant_prepare_id: str = Form(default=""),
        amount: str = Form(...),
        action: str = Form(...),
        sign_time: str = Form(...),
        sign_string: str = Form(...),
        error: int = Form(default=0),
    ) -> dict[str, Any]:
        """Click SHOP API Complete callback."""
        if not ClickProvider.verify_signature(
            click_trans_id=click_trans_id,
            service_id=service_id,
            secret_key=settings.click_secret_key,
            merchant_trans_id=merchant_trans_id,
            amount=amount,
            action=action,
            sign_time=sign_time,
            sign_string=sign_string,
            merchant_prepare_id=merchant_prepare_id,
        ):
            return {"error": -1, "error_note": "SIGN CHECK FAILED"}

        order = await order_repo.get_by_order_id(merchant_trans_id)
        if not order:
            return {"error": -5, "error_note": "Order does not exist"}

        if error == 0:
            await _finalize_verified_payment(
                order_id=order["order_id"],
                provider="click",
                provider_tx_id=click_trans_id,
                amount_uzs=int(order["amount_uzs"]),
                webhook_event_id=f"click:{click_trans_id}",
            )

        return {
            "click_trans_id": click_trans_id,
            "merchant_trans_id": merchant_trans_id,
            "merchant_confirm_id": order["order_id"],
            "error": 0,
            "error_note": "Success",
        }

    return app
