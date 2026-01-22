from aiogram import Router, Bot, F
from aiogram.types import CallbackQuery
from aiogram.exceptions import TelegramBadRequest

from database.db import get_user
from services.limits import get_daily_limit, get_requests_used
from keyboards.inline import get_referral_keyboard, get_main_menu_keyboard

router = Router()


@router.callback_query(F.data == "my_referrals")
async def show_referrals(callback: CallbackQuery, bot: Bot):
    """Показать информацию о рефералах"""
    user_id = callback.from_user.id
    
    user = await get_user(user_id)
    if not user:
        await callback.answer("❌ Пользователь не найден", show_alert=True)
        return
    
    # Получаем информацию о боте для создания ссылки
    bot_info = await bot.get_me()
    bot_username = bot_info.username
    
    referral_link = f"https://t.me/{bot_username}?start=ref_{user_id}"
    referral_count = user.referral_count
    
    daily_limit = await get_daily_limit(user_id)
    requests_used = await get_requests_used(user_id)
    remaining = daily_limit - requests_used
    
    # Убираем клавиатуру со старого сообщения (чтобы сохранить текст ответа AI)
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except TelegramBadRequest:
        pass
    
    # Отправляем новое сообщение
    await callback.message.answer(
        f"👥 <b>Реферальная программа</b>\n\n"
        f"📊 <b>Ваша статистика:</b>\n"
        f"• Приглашено друзей: <b>{referral_count}</b>\n"
        f"• Ваш лимит: <b>{daily_limit}</b> запросов/день\n"
        f"• Осталось сегодня: <b>{remaining}</b> запросов\n\n"
        f"🎁 <b>Как получить больше запросов?</b>\n"
        f"За каждого приглашённого друга вы получаете <b>+1 запрос в день</b>!\n\n"
        f"🔗 <b>Ваша реферальная ссылка:</b>\n"
        f"<code>{referral_link}</code>\n\n"
        f"<i>Нажмите на ссылку, чтобы скопировать, или используйте кнопку ниже для отправки друзьям.</i>",
        reply_markup=get_referral_keyboard(bot_username, user_id),
        parse_mode="HTML"
    )
    await callback.answer()
