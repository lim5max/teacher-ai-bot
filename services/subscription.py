import logging

from aiogram import Bot
from aiogram.enums import ChatMemberStatus

import config

logger = logging.getLogger(__name__)


async def check_subscription(bot: Bot, user_id: int) -> bool:
    """
    Проверить, подписан ли пользователь на канал.
    
    Args:
        bot: Экземпляр бота
        user_id: Telegram ID пользователя
        
    Returns:
        True если подписан, False если нет
    """
    try:
        member = await bot.get_chat_member(
            chat_id=config.CHANNEL_ID,
            user_id=user_id
        )
        logger.info(f"User {user_id} status in channel: {member.status}")
        # Пользователь считается подписанным если его статус:
        # member, administrator, creator
        return member.status in [
            ChatMemberStatus.MEMBER,
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.CREATOR
        ]
    except Exception as e:
        # Если ошибка (например, бот не админ в канале) - считаем что не подписан
        logger.error(f"Error checking subscription for user {user_id}: {e}")
        return False


def get_channel_url() -> str:
    """Получить URL канала"""
    return config.CHANNEL_URL


def get_channel_id() -> str:
    """Получить ID канала"""
    return config.CHANNEL_ID
