"""FSM states for customer and admin flows."""

from aiogram.fsm.state import State, StatesGroup


class OrderFlow(StatesGroup):
    confirm_book = State()
    customer_name = State()
    phone = State()
    address = State()
    note = State()


class ReceiptUpload(StatesGroup):
    waiting_for_receipt = State()


class CustomerSearch(StatesGroup):
    waiting_for_query = State()


class AdminAddBook(StatesGroup):
    title = State()
    description = State()
    author = State()
    category = State()
    publisher = State()
    publication_date = State()
    price_uzs = State()
    stock = State()
    photos = State()
    confirm = State()


class AdminSearch(StatesGroup):
    waiting_for_query = State()


class AdminBroadcast(StatesGroup):
    text = State()
    photo = State()
    confirm = State()
