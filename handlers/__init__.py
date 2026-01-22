from aiogram import Router

from .start import router as start_router
from .menu import router as menu_router
from .ai_tools import router as ai_tools_router
from .referral import router as referral_router


def setup_routers() -> Router:
    """Настройка и объединение всех роутеров"""
    router = Router()
    router.include_router(start_router)
    router.include_router(menu_router)
    router.include_router(ai_tools_router)
    router.include_router(referral_router)
    return router
