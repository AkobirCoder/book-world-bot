"""Bot routers package."""

from aiogram import Router

from app.bot.routers import admin, catalog, order, start


def create_root_router() -> Router:
    root = Router(name="root")
    root.include_router(admin.router)
    root.include_router(start.router)
    root.include_router(catalog.router)
    root.include_router(order.router)
    return root
