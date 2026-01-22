from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

import config


def get_subscription_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для подписки на канал"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="📢 Подписаться на канал",
            url=config.CHANNEL_URL
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="✅ Я подписался",
            callback_data="check_subscription"
        )
    )
    return builder.as_markup()


def get_check_subscription_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для проверки подписки"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="✅ Проверить подписку",
            callback_data="check_subscription"
        )
    )
    return builder.as_markup()


def get_main_menu_keyboard(requests_used: int, daily_limit: int) -> InlineKeyboardMarkup:
    """Главное меню с AI-инструментами"""
    builder = InlineKeyboardBuilder()
    
    # AI инструменты
    builder.row(
        InlineKeyboardButton(
            text="💬 Задать вопрос AI",
            callback_data="tool:free_question"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="📋 План урока",
            callback_data="tool:lesson_plan"
        ),
        InlineKeyboardButton(
            text="📝 Создать тест",
            callback_data="tool:create_test"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=f"👥 Рефералы | Лимит: {requests_used}/{daily_limit}",
            callback_data="my_referrals"
        )
    )
    return builder.as_markup()


def get_referral_keyboard(bot_username: str, user_id: int) -> InlineKeyboardMarkup:
    """Клавиатура реферальной системы"""
    referral_link = f"https://t.me/{bot_username}?start=ref_{user_id}"
    
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="📤 Поделиться ссылкой",
            url=f"https://t.me/share/url?url={referral_link}&text=Присоединяйся к AI-помощнику для учителей!"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="🔙 Назад в меню",
            callback_data="back_to_menu"
        )
    )
    return builder.as_markup()


def get_back_keyboard() -> InlineKeyboardMarkup:
    """Кнопка возврата в меню"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="🔙 Назад в меню",
            callback_data="back_to_menu"
        )
    )
    return builder.as_markup()


def get_limit_exceeded_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура при исчерпании лимита"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="👥 Пригласить друга (+1 запрос/день)",
            callback_data="my_referrals"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="🔙 Назад в меню",
            callback_data="back_to_menu"
        )
    )
    return builder.as_markup()


def get_lesson_plan_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для выбора параметров плана урока"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="🔙 Отмена",
            callback_data="back_to_menu"
        )
    )
    return builder.as_markup()


def get_test_type_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура выбора типа теста"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="📊 С вариантами ответов",
            callback_data="test_type:multiple_choice"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="✍️ Открытые вопросы",
            callback_data="test_type:open_questions"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="🔀 Смешанный",
            callback_data="test_type:mixed"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="🔙 Отмена",
            callback_data="back_to_menu"
        )
    )
    return builder.as_markup()


def get_questions_count_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура выбора количества вопросов"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="5", callback_data="questions_count:5"),
        InlineKeyboardButton(text="10", callback_data="questions_count:10"),
        InlineKeyboardButton(text="15", callback_data="questions_count:15")
    )
    builder.row(
        InlineKeyboardButton(
            text="🔙 Отмена",
            callback_data="back_to_menu"
        )
    )
    return builder.as_markup()
