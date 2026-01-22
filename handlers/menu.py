from aiogram import Router, Bot, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.exceptions import TelegramBadRequest

from services.limits import get_daily_limit, get_requests_used
from services.subscription import check_subscription
from keyboards.inline import get_main_menu_keyboard, get_subscription_keyboard

router = Router()


@router.callback_query(F.data == "back_to_menu")
async def back_to_menu(callback: CallbackQuery, bot: Bot, state: FSMContext):
    """Возврат в главное меню"""
    user_id = callback.from_user.id
    first_name = callback.from_user.first_name
    
    # Очищаем состояние FSM если было
    await state.clear()
    
    # Проверяем подписку
    is_subscribed = await check_subscription(bot, user_id)
    
    if not is_subscribed:
        # Убираем клавиатуру со старого сообщения
        try:
            await callback.message.edit_reply_markup(reply_markup=None)
        except TelegramBadRequest:
            pass
        
        await callback.message.answer(
            "👋 <b>Добро пожаловать в AI-помощник для учителей!</b>\n\n"
            "Для использования бота необходимо подписаться на наш канал.\n\n"
            "После подписки нажмите кнопку «Я подписался» 👇",
            reply_markup=get_subscription_keyboard(),
            parse_mode="HTML"
        )
        await callback.answer()
        return
    
    daily_limit = await get_daily_limit(user_id)
    requests_used = await get_requests_used(user_id)
    
    # Убираем клавиатуру со старого сообщения (чтобы сохранить текст ответа AI)
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except TelegramBadRequest:
        pass
    
    # Отправляем новое сообщение с меню
    await callback.message.answer(
        f"👋 <b>Привет, {first_name or 'учитель'}!</b>\n\n"
        "Я AI-помощник для учителей. Помогу с:\n"
        "• Ответами на вопросы\n"
        "• Составлением планов уроков\n"
        "• Созданием тестов\n\n"
        f"📊 <b>Ваш лимит:</b> {requests_used}/{daily_limit} запросов сегодня\n\n"
        "Выберите действие 👇",
        reply_markup=get_main_menu_keyboard(requests_used, daily_limit),
        parse_mode="HTML"
    )
    await callback.answer()
