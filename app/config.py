"""Application configuration loaded exclusively from environment variables."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    bot_token: str = Field(..., alias="BOT_TOKEN")
    admin_ids_raw: str = Field(default="", alias="ADMIN_IDS")
    required_channels_raw: str = Field(default="", alias="REQUIRED_CHANNELS")

    mongodb_uri: str = Field(default="mongodb://localhost:27017", alias="MONGODB_URI")
    database_name: str = Field(default="telegram_book_bot", alias="DATABASE_NAME")

    support_phone: str = Field(default="+998900000000", alias="SUPPORT_PHONE")
    default_language: Literal["uz", "ru", "en"] = Field(default="uz", alias="DEFAULT_LANGUAGE")

    web_host: str = Field(default="0.0.0.0", alias="WEB_HOST")
    web_port: int = Field(default=8080, alias="WEB_PORT")
    webapp_url: str = Field(default="http://localhost:8080", alias="WEBAPP_URL")

    payment_provider: Literal["all", "payme", "click"] = Field(
        default="all", alias="PAYMENT_PROVIDER"
    )
    payment_mode: Literal["test", "production"] = Field(
        default="test", alias="PAYMENT_MODE"
    )

    payme_merchant_id: str = Field(default="", alias="PAYME_MERCHANT_ID")
    payme_secret_key: str = Field(default="", alias="PAYME_SECRET_KEY")
    payme_checkout_url: str = Field(
        default="https://checkout.paycom.uz", alias="PAYME_CHECKOUT_URL"
    )

    click_merchant_id: str = Field(default="", alias="CLICK_MERCHANT_ID")
    click_service_id: str = Field(default="", alias="CLICK_SERVICE_ID")
    click_merchant_user_id: str = Field(default="", alias="CLICK_MERCHANT_USER_ID")
    click_secret_key: str = Field(default="", alias="CLICK_SECRET_KEY")
    click_checkout_url: str = Field(
        default="https://my.click.uz/services/pay", alias="CLICK_CHECKOUT_URL"
    )

    @field_validator("bot_token")
    @classmethod
    def validate_bot_token(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned or "replace-with" in cleaned:
            raise ValueError("BOT_TOKEN must be set to a valid Telegram bot token in .env")
        return cleaned

    @property
    def admin_ids(self) -> set[int]:
        """Parse comma-separated Telegram admin user IDs."""
        result: set[int] = set()
        for part in self.admin_ids_raw.split(","):
            item = part.strip()
            if item.lstrip("-").isdigit():
                result.add(int(item))
        return result

    @property
    def required_channels(self) -> list[str]:
        """Parse comma-separated required channel usernames or numeric IDs."""
        return [item.strip() for item in self.required_channels_raw.split(",") if item.strip()]

    @property
    def payme_configured(self) -> bool:
        return bool(self.payme_merchant_id.strip() and self.payme_secret_key.strip())

    @property
    def click_configured(self) -> bool:
        return bool(
            self.click_merchant_id.strip()
            and self.click_service_id.strip()
            and self.click_secret_key.strip()
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
