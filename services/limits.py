from datetime import date

from database.db import get_user, update_user, async_session
from database.models import User
from sqlalchemy import select
import config


async def get_daily_limit(telegram_id: int) -> int:
    """
    Получить дневной лимит запросов для пользователя.
    Формула: базовый лимит + количество рефералов
    """
    user = await get_user(telegram_id)
    if not user:
        return config.BASE_DAILY_LIMIT
    return config.BASE_DAILY_LIMIT + user.referral_count


async def get_requests_used(telegram_id: int) -> int:
    """Получить количество использованных запросов сегодня"""
    user = await get_user(telegram_id)
    if not user:
        return 0
    
    # Если дата последнего запроса не сегодня - счётчик обнуляется
    today = date.today()
    if user.last_request_date != today:
        return 0
    
    return user.requests_today


async def can_make_request(telegram_id: int) -> bool:
    """Проверить, может ли пользователь сделать запрос"""
    daily_limit = await get_daily_limit(telegram_id)
    requests_used = await get_requests_used(telegram_id)
    return requests_used < daily_limit


async def increment_requests(telegram_id: int) -> bool:
    """
    Увеличить счётчик запросов.
    Возвращает True если запрос был засчитан, False если лимит исчерпан.
    """
    if not await can_make_request(telegram_id):
        return False
    
    today = date.today()
    
    async with async_session() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            return False
        
        # Если новый день - сбрасываем счётчик
        if user.last_request_date != today:
            user.requests_today = 1
        else:
            user.requests_today += 1
        
        user.last_request_date = today
        await session.commit()
    
    return True


async def get_remaining_requests(telegram_id: int) -> int:
    """Получить количество оставшихся запросов"""
    daily_limit = await get_daily_limit(telegram_id)
    requests_used = await get_requests_used(telegram_id)
    return max(0, daily_limit - requests_used)
