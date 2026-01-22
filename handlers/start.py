from aiogram import Router, Bot, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, CommandObject

from database.db import get_or_create_user, increment_referral_count, get_user
from services.subscription import check_subscription
from keyboards.inline import get_subscription_keyboard, get_main_menu_keyboard
from services.limits import get_daily_limit, get_requests_used

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, bot: Bot, command: CommandObject):
    """Обработка команды /start"""
    user_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name
    
    # Проверяем реферальный код
    referrer_id = None
    if command.args and command.args.startswith("ref_"):
        try:
            referrer_id = int(command.args[4:])
            # Не позволяем пригласить самого себя
            if referrer_id == user_id:
                referrer_id = None
        except ValueError:
            referrer_id = None
    
    # Проверяем подписку на канал
    is_subscribed = await check_subscription(bot, user_id)
    
    if not is_subscribed:
        await message.answer(
            "👋 <b>Добро пожаловать в AI-помощник для учителей!</b>\n\n"
            "Для использования бота необходимо подписаться на наш канал.\n\n"
            "После подписки нажмите кнопку «Я подписался» 👇",
            reply_markup=get_subscription_keyboard(),
            parse_mode="HTML"
        )
        return
    
    # Создаём или получаем пользователя
    user, created = await get_or_create_user(
        telegram_id=user_id,
        username=username,
        first_name=first_name,
        referred_by=referrer_id
    )
    
    # Если новый пользователь и есть реферер - увеличиваем счётчик
    if created and referrer_id:
        referrer = await get_user(referrer_id)
        if referrer:
            await increment_referral_count(referrer_id)
            # Уведомляем реферера
            try:
                await bot.send_message(
                    referrer_id,
                    f"🎉 По вашей ссылке присоединился новый пользователь!\n"
                    f"Теперь у вас +1 запрос в день.",
                    parse_mode="HTML"
                )
            except Exception:
                pass  # Если не удалось отправить - не критично
    
    # Показываем главное меню
    daily_limit = await get_daily_limit(user_id)
    requests_used = await get_requests_used(user_id)
    
    await message.answer(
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


@router.callback_query(F.data == "check_subscription")
async def check_subscription_callback(callback: CallbackQuery, bot: Bot):
    """Проверка подписки по нажатию кнопки"""
    user_id = callback.from_user.id
    username = callback.from_user.username
    first_name = callback.from_user.first_name
    
    is_subscribed = await check_subscription(bot, user_id)
    
    if not is_subscribed:
        await callback.answer(
            "❌ Вы ещё не подписались на канал!",
            show_alert=True
        )
        return
    
    await callback.answer("✅ Подписка подтверждена!")
    
    # Создаём пользователя если его нет
    user, _ = await get_or_create_user(
        telegram_id=user_id,
        username=username,
        first_name=first_name
    )
    
    # Показываем главное меню
    daily_limit = await get_daily_limit(user_id)
    requests_used = await get_requests_used(user_id)
    
    await callback.message.edit_text(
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
