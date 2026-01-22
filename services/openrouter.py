import aiohttp
import logging

import config
from utils.prompts import SYSTEM_PROMPT

logger = logging.getLogger(__name__)


async def send_to_ai(
    prompt: str,
    system_prompt: str = SYSTEM_PROMPT,
    max_tokens: int = 4000
) -> str:
    """
    Отправить запрос к AI через OpenRouter API.
    
    Args:
        prompt: Текст запроса пользователя
        system_prompt: Системный промпт (по умолчанию для учителей)
        max_tokens: Максимальное количество токенов в ответе
        
    Returns:
        Текст ответа от AI
    """
    headers = {
        "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://t.me/checklytool",
        "X-Title": "Teacher AI Bot"
    }
    
    payload = {
        "model": config.AI_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": max_tokens,
        "temperature": 0.7
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                config.OPENROUTER_BASE_URL,
                headers=headers,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=120)
            ) as response:
                if response.status != 200:
                    error_text = await response.text()
                    logger.error(f"OpenRouter API error: {response.status} - {error_text}")
                    return "❌ Произошла ошибка при обращении к AI. Попробуйте позже."
                
                data = await response.json()
                
                if "choices" in data and len(data["choices"]) > 0:
                    return data["choices"][0]["message"]["content"]
                else:
                    logger.error(f"Unexpected response format: {data}")
                    return "❌ Неожиданный ответ от AI. Попробуйте позже."
                    
    except aiohttp.ClientTimeout:
        logger.error("OpenRouter API timeout")
        return "❌ Превышено время ожидания ответа. Попробуйте позже."
    except Exception as e:
        logger.error(f"OpenRouter API exception: {e}")
        return "❌ Произошла ошибка. Попробуйте позже."


async def generate_lesson_plan(subject: str, topic: str, grade: str) -> str:
    """Генерация плана урока"""
    from utils.prompts import LESSON_PLAN_PROMPT
    
    prompt = LESSON_PLAN_PROMPT.format(
        subject=subject,
        topic=topic,
        grade=grade
    )
    return await send_to_ai(prompt)


async def generate_test(
    subject: str,
    topic: str,
    questions_count: int = 10,
    question_type: str = "с вариантами ответов"
) -> str:
    """Генерация теста"""
    from utils.prompts import TEST_CREATION_PROMPT
    
    prompt = TEST_CREATION_PROMPT.format(
        subject=subject,
        topic=topic,
        questions_count=questions_count,
        question_type=question_type
    )
    return await send_to_ai(prompt)


async def ask_free_question(question: str) -> str:
    """Свободный вопрос к AI"""
    from utils.prompts import FREE_QUESTION_PROMPT
    
    prompt = FREE_QUESTION_PROMPT.format(question=question)
    return await send_to_ai(prompt)
