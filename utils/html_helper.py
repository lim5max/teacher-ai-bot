"""Вспомогательные функции для работы с HTML в Telegram"""
import re
import logging

logger = logging.getLogger(__name__)


def sanitize_html(text: str) -> str:
    """
    Очищает HTML-текст для безопасной отправки в Telegram.
    Удаляет или экранирует проблемные символы и теги.
    """
    if not text:
        return text
    
    # Список разрешенных тегов в Telegram
    allowed_tags = ['b', 'strong', 'i', 'em', 'u', 'ins', 's', 'strike', 'del', 
                    'code', 'pre', 'a', 'tg-spoiler']
    
    # Экранируем специальные символы, но не внутри тегов
    # Сначала защищаем разрешенные теги
    protected_parts = []
    for tag in allowed_tags:
        # Находим все открывающие и закрывающие теги
        pattern = f'</?{tag}[^>]*>'
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            placeholder = f"__PROTECTED_{len(protected_parts)}__"
            protected_parts.append(match.group())
            text = text.replace(match.group(), placeholder, 1)
    
    # Теперь экранируем оставшиеся < и >
    text = text.replace('<', '&lt;').replace('>', '&gt;')
    
    # Восстанавливаем защищенные теги
    for i, part in enumerate(protected_parts):
        text = text.replace(f"__PROTECTED_{i}__", part)
    
    # Удаляем некорректно вложенные теги (базовая проверка)
    # Проверяем парность основных тегов
    for tag in ['b', 'i', 'u', 's', 'code']:
        open_count = len(re.findall(f'<{tag}>', text, re.IGNORECASE))
        close_count = len(re.findall(f'</{tag}>', text, re.IGNORECASE))
        
        # Если теги не парные - удаляем все теги этого типа
        if open_count != close_count:
            logger.warning(f"Unpaired {tag} tags detected, removing all {tag} tags")
            text = re.sub(f'</?{tag}>', '', text, flags=re.IGNORECASE)
    
    return text


def escape_html(text: str) -> str:
    """
    Полностью экранирует HTML-символы.
    Используется для пользовательского ввода.
    """
    if not text:
        return text
    
    return (text
        .replace('&', '&amp;')
        .replace('<', '&lt;')
        .replace('>', '&gt;')
        .replace('"', '&quot;')
        .replace("'", '&#x27;'))


def strip_html(text: str) -> str:
    """
    Удаляет все HTML-теги из текста.
    Используется как запасной вариант при ошибках парсинга.
    """
    if not text:
        return text
    
    # Удаляем все теги
    text = re.sub(r'<[^>]+>', '', text)
    
    # Декодируем HTML-сущности
    text = (text
        .replace('&lt;', '<')
        .replace('&gt;', '>')
        .replace('&quot;', '"')
        .replace('&#x27;', "'")
        .replace('&amp;', '&'))
    
    return text
