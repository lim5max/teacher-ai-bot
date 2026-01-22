from aiogram import Router, Bot, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.exceptions import TelegramBadRequest
import logging

from services.limits import can_make_request, increment_requests, get_daily_limit, get_requests_used
from services.openrouter import ask_free_question, generate_lesson_plan, generate_test
from services.subscription import check_subscription
from keyboards.inline import (
    get_back_keyboard,
    get_limit_exceeded_keyboard,
    get_main_menu_keyboard,
    get_test_type_keyboard,
    get_questions_count_keyboard,
    get_subscription_keyboard
)
from utils.html_helper import sanitize_html, strip_html

logger = logging.getLogger(__name__)

router = Router()


async def safe_send_message(message: Message, text: str, reply_markup=None) -> Message:
    """
    Безопасная отправка сообщения с HTML-форматированием.
    Пытается отправить с HTML, при ошибке - без форматирования.
    """
    try:
        # Пытаемся очистить HTML
        cleaned_text = sanitize_html(text)
        return await message.answer(cleaned_text, reply_markup=reply_markup, parse_mode="HTML")
    except TelegramBadRequest as e:
        logger.warning(f"HTML parse error, sending plain text: {e}")
        # Если не получилось - отправляем без HTML
        plain_text = strip_html(text)
        return await message.answer(plain_text, reply_markup=reply_markup)
    except Exception as e:
        logger.error(f"Error sending message: {e}")
        raise


async def safe_edit_message(message: Message, text: str, reply_markup=None) -> Message:
    """
    Безопасное редактирование сообщения с HTML-форматированием.
    Пытается отправить с HTML, при ошибке - без форматирования.
    """
    try:
        # Пытаемся очистить HTML
        cleaned_text = sanitize_html(text)
        return await message.edit_text(cleaned_text, reply_markup=reply_markup, parse_mode="HTML")
    except TelegramBadRequest as e:
        logger.warning(f"HTML parse error, sending plain text: {e}")
        # Если не получилось - отправляем без HTML
        plain_text = strip_html(text)
        return await message.edit_text(plain_text, reply_markup=reply_markup)
    except Exception as e:
        logger.error(f"Error editing message: {e}")
        raise


class AIStates(StatesGroup):
    """Состояния для AI-инструментов"""
    waiting_free_question = State()
    waiting_lesson_subject = State()
    waiting_lesson_topic = State()
    waiting_lesson_grade = State()
    waiting_test_subject = State()
    waiting_test_topic = State()
    waiting_test_type = State()
    waiting_test_count = State()


# ============ Свободный вопрос ============

@router.callback_query(F.data == "tool:free_question")
async def start_free_question(callback: CallbackQuery, state: FSMContext, bot: Bot):
    """Начало диалога для свободного вопроса"""
    user_id = callback.from_user.id
    
    # Проверяем подписку
    if not await check_subscription(bot, user_id):
        await callback.message.edit_text(
            "❌ Для использования бота необходимо подписаться на канал.",
            reply_markup=get_subscription_keyboard(),
            parse_mode="HTML"
        )
        return
    
    # Проверяем лимит
    if not await can_make_request(user_id):
        await callback.message.edit_text(
            "❌ <b>Лимит запросов исчерпан!</b>\n\n"
            "Пригласите друга, чтобы получить +1 запрос в день.",
            reply_markup=get_limit_exceeded_keyboard(),
            parse_mode="HTML"
        )
        return
    
    await state.set_state(AIStates.waiting_free_question)
    await callback.message.edit_text(
        "💬 <b>Задайте ваш вопрос</b>\n\n"
        "Напишите любой вопрос, и AI поможет вам с ответом.\n\n"
        "<i>Например: Как мотивировать учеников на уроках математики?</i>",
        reply_markup=get_back_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.message(AIStates.waiting_free_question)
async def process_free_question(message: Message, state: FSMContext, bot: Bot):
    """Обработка свободного вопроса"""
    user_id = message.from_user.id
    question = message.text
    
    # Проверяем подписку
    if not await check_subscription(bot, user_id):
        await state.clear()
        await message.answer(
            "❌ Для использования бота необходимо подписаться на канал.",
            reply_markup=get_subscription_keyboard(),
            parse_mode="HTML"
        )
        return
    
    # Проверяем и увеличиваем лимит
    if not await increment_requests(user_id):
        await state.clear()
        await message.answer(
            "❌ <b>Лимит запросов исчерпан!</b>\n\n"
            "Пригласите друга, чтобы получить +1 запрос в день.",
            reply_markup=get_limit_exceeded_keyboard(),
            parse_mode="HTML"
        )
        return
    
    # Отправляем индикатор загрузки
    loading_msg = await message.answer("⏳ Генерирую ответ...")
    
    # Получаем ответ от AI
    response = await ask_free_question(question)
    
    await loading_msg.delete()
    await state.clear()
    
    daily_limit = await get_daily_limit(user_id)
    requests_used = await get_requests_used(user_id)
    
    # Безопасно отправляем ответ с HTML
    await safe_send_message(
        message,
        f"💬 <b>Ответ AI:</b>\n\n{response}",
        reply_markup=get_main_menu_keyboard(requests_used, daily_limit)
    )


# ============ План урока ============

@router.callback_query(F.data == "tool:lesson_plan")
async def start_lesson_plan(callback: CallbackQuery, state: FSMContext, bot: Bot):
    """Начало создания плана урока"""
    user_id = callback.from_user.id
    
    if not await check_subscription(bot, user_id):
        await callback.message.edit_text(
            "❌ Для использования бота необходимо подписаться на канал.",
            reply_markup=get_subscription_keyboard(),
            parse_mode="HTML"
        )
        return
    
    if not await can_make_request(user_id):
        await callback.message.edit_text(
            "❌ <b>Лимит запросов исчерпан!</b>\n\n"
            "Пригласите друга, чтобы получить +1 запрос в день.",
            reply_markup=get_limit_exceeded_keyboard(),
            parse_mode="HTML"
        )
        return
    
    await state.set_state(AIStates.waiting_lesson_subject)
    await callback.message.edit_text(
        "📋 <b>Создание плана урока</b>\n\n"
        "Шаг 1/3: Введите <b>предмет</b>\n\n"
        "<i>Например: Математика, Русский язык, История</i>",
        reply_markup=get_back_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.message(AIStates.waiting_lesson_subject)
async def process_lesson_subject(message: Message, state: FSMContext):
    """Обработка предмета для плана урока"""
    await state.update_data(subject=message.text)
    await state.set_state(AIStates.waiting_lesson_topic)
    
    await message.answer(
        "📋 <b>Создание плана урока</b>\n\n"
        "Шаг 2/3: Введите <b>тему урока</b>\n\n"
        "<i>Например: Теорема Пифагора, Правописание НЕ с глаголами</i>",
        reply_markup=get_back_keyboard(),
        parse_mode="HTML"
    )


@router.message(AIStates.waiting_lesson_topic)
async def process_lesson_topic(message: Message, state: FSMContext):
    """Обработка темы для плана урока"""
    await state.update_data(topic=message.text)
    await state.set_state(AIStates.waiting_lesson_grade)
    
    await message.answer(
        "📋 <b>Создание плана урока</b>\n\n"
        "Шаг 3/3: Введите <b>класс</b>\n\n"
        "<i>Например: 5 класс, 9 класс, 11 класс</i>",
        reply_markup=get_back_keyboard(),
        parse_mode="HTML"
    )


@router.message(AIStates.waiting_lesson_grade)
async def process_lesson_grade(message: Message, state: FSMContext, bot: Bot):
    """Генерация плана урока"""
    user_id = message.from_user.id
    grade = message.text
    
    # Сразу получаем данные и очищаем состояние
    data = await state.get_data()
    await state.clear()
    
    if not await check_subscription(bot, user_id):
        await message.answer(
            "❌ Для использования бота необходимо подписаться на канал.",
            reply_markup=get_subscription_keyboard(),
            parse_mode="HTML"
        )
        return
    
    if not await increment_requests(user_id):
        await message.answer(
            "❌ <b>Лимит запросов исчерпан!</b>",
            reply_markup=get_limit_exceeded_keyboard(),
            parse_mode="HTML"
        )
        return
    
    loading_msg = await message.answer("⏳ Создаю план урока...")
    
    response = await generate_lesson_plan(
        subject=data["subject"],
        topic=data["topic"],
        grade=grade
    )
    
    await loading_msg.delete()
    
    daily_limit = await get_daily_limit(user_id)
    requests_used = await get_requests_used(user_id)
    
    # Разбиваем длинный ответ на части если нужно
    if len(response) > 4000:
        parts = [response[i:i+4000] for i in range(0, len(response), 4000)]
        for i, part in enumerate(parts):
            if i == len(parts) - 1:
                await safe_send_message(
                    message,
                    part,
                    reply_markup=get_main_menu_keyboard(requests_used, daily_limit)
                )
            else:
                await safe_send_message(message, part)
    else:
        await safe_send_message(
            message,
            f"📋 <b>План урока готов!</b>\n\n{response}",
            reply_markup=get_main_menu_keyboard(requests_used, daily_limit)
        )


# ============ Создание теста ============

@router.callback_query(F.data == "tool:create_test")
async def start_create_test(callback: CallbackQuery, state: FSMContext, bot: Bot):
    """Начало создания теста"""
    user_id = callback.from_user.id
    
    if not await check_subscription(bot, user_id):
        await callback.message.edit_text(
            "❌ Для использования бота необходимо подписаться на канал.",
            reply_markup=get_subscription_keyboard(),
            parse_mode="HTML"
        )
        return
    
    if not await can_make_request(user_id):
        await callback.message.edit_text(
            "❌ <b>Лимит запросов исчерпан!</b>\n\n"
            "Пригласите друга, чтобы получить +1 запрос в день.",
            reply_markup=get_limit_exceeded_keyboard(),
            parse_mode="HTML"
        )
        return
    
    await state.set_state(AIStates.waiting_test_subject)
    await callback.message.edit_text(
        "📝 <b>Создание теста</b>\n\n"
        "Шаг 1/4: Введите <b>предмет</b>\n\n"
        "<i>Например: Биология, Физика, Литература</i>",
        reply_markup=get_back_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.message(AIStates.waiting_test_subject)
async def process_test_subject(message: Message, state: FSMContext):
    """Обработка предмета для теста"""
    await state.update_data(subject=message.text)
    await state.set_state(AIStates.waiting_test_topic)
    
    await message.answer(
        "📝 <b>Создание теста</b>\n\n"
        "Шаг 2/4: Введите <b>тему теста</b>\n\n"
        "<i>Например: Клетка и её строение, Законы Ньютона</i>",
        reply_markup=get_back_keyboard(),
        parse_mode="HTML"
    )


@router.message(AIStates.waiting_test_topic)
async def process_test_topic(message: Message, state: FSMContext):
    """Обработка темы для теста"""
    await state.update_data(topic=message.text)
    await state.set_state(AIStates.waiting_test_type)
    
    await message.answer(
        "📝 <b>Создание теста</b>\n\n"
        "Шаг 3/4: Выберите <b>тип вопросов</b>",
        reply_markup=get_test_type_keyboard(),
        parse_mode="HTML"
    )


@router.callback_query(F.data.startswith("test_type:"))
async def process_test_type(callback: CallbackQuery, state: FSMContext):
    """Обработка типа теста"""
    test_type = callback.data.split(":")[1]
    
    type_names = {
        "multiple_choice": "с вариантами ответов",
        "open_questions": "открытые вопросы",
        "mixed": "смешанный (варианты + открытые)"
    }
    
    await state.update_data(test_type=type_names.get(test_type, "с вариантами ответов"))
    await state.set_state(AIStates.waiting_test_count)
    
    await callback.message.edit_text(
        "📝 <b>Создание теста</b>\n\n"
        "Шаг 4/4: Выберите <b>количество вопросов</b>",
        reply_markup=get_questions_count_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("questions_count:"))
async def process_questions_count(callback: CallbackQuery, state: FSMContext, bot: Bot):
    """Генерация теста"""
    user_id = callback.from_user.id
    questions_count = int(callback.data.split(":")[1])
    
    # Сразу получаем данные и очищаем состояние
    data = await state.get_data()
    await state.clear()
    
    if not await check_subscription(bot, user_id):
        await callback.message.edit_text(
            "❌ Для использования бота необходимо подписаться на канал.",
            reply_markup=get_subscription_keyboard(),
            parse_mode="HTML"
        )
        return
    
    if not await increment_requests(user_id):
        await callback.message.edit_text(
            "❌ <b>Лимит запросов исчерпан!</b>",
            reply_markup=get_limit_exceeded_keyboard(),
            parse_mode="HTML"
        )
        return
    
    await callback.message.edit_text("⏳ Создаю тест...")
    
    response = await generate_test(
        subject=data["subject"],
        topic=data["topic"],
        questions_count=questions_count,
        question_type=data["test_type"]
    )
    
    daily_limit = await get_daily_limit(user_id)
    requests_used = await get_requests_used(user_id)
    
    # Разбиваем длинный ответ на части если нужно
    if len(response) > 4000:
        parts = [response[i:i+4000] for i in range(0, len(response), 4000)]
        for i, part in enumerate(parts):
            if i == 0:
                await safe_edit_message(callback.message, part)
            elif i == len(parts) - 1:
                await safe_send_message(
                    callback.message,
                    part,
                    reply_markup=get_main_menu_keyboard(requests_used, daily_limit)
                )
            else:
                await safe_send_message(callback.message, part)
    else:
        await safe_edit_message(
            callback.message,
            f"📝 <b>Тест готов!</b>\n\n{response}",
            reply_markup=get_main_menu_keyboard(requests_used, daily_limit)
        )
