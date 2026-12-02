"""Server-side admin filter and typed CallbackData factories."""

from aiogram.filters import BaseFilter
from aiogram.filters.callback_data import CallbackData
from aiogram.types import CallbackQuery, Message, TelegramObject

from app.config import Settings


class AdminFilter(BaseFilter):
    """Allow access only to Telegram user IDs configured in ADMIN_IDS."""

    async def __call__(self, event: TelegramObject, settings: Settings) -> bool:
        user = getattr(event, "from_user", None)
        if user is None and isinstance(event, (Message, CallbackQuery)):
            user = event.from_user
        if user is None:
            return False
        return user.id in settings.admin_ids


class LangCB(CallbackData, prefix="lang"):
    code: str


class CheckSubCB(CallbackData, prefix="chksub"):
    action: str = "verify"


class CategoryCB(CallbackData, prefix="cat"):
    cat_idx: int
    page: int = 0


class BookSelectCB(CallbackData, prefix="bsel"):
    cat_idx: int
    page: int
    book_id: str


class BookBuyCB(CallbackData, prefix="bbuy"):
    book_id: str


class NavCB(CallbackData, prefix="nav"):
    target: str  # "main" | "categories"


class OrderConfirmCB(CallbackData, prefix="ocfm"):
    action: str  # "confirm" | "cancel"


class AdminMenuCB(CallbackData, prefix="adm"):
    action: str


class AdminOrdersPageCB(CallbackData, prefix="aopg"):
    page: int
    cat_idx: int = -1


class AdminOrderViewCB(CallbackData, prefix="aov"):
    order_id: str
    page: int = 0


class AdminOrderStatusCB(CallbackData, prefix="aost"):
    order_id: str
    status_idx: int
    page: int = 0


class AdminOrderReceiptCB(CallbackData, prefix="aorc"):
    order_id: str


class AdminBookCatCB(CallbackData, prefix="abcat"):
    cat_idx: int


class AdminBookConfirmCB(CallbackData, prefix="abcfm"):
    action: str  # "save" | "restart" | "cancel"


class AdminSearchTypeCB(CallbackData, prefix="asrc"):
    target: str  # "books" | "orders"


class AdminBroadcastCB(CallbackData, prefix="abrd"):
    action: str  # "skip_photo" | "send" | "cancel"


class AdminOrderCategoryCB(CallbackData, prefix="aocat"):
    cat_idx: int
    page: int = 0
