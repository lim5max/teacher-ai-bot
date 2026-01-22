import os
from dotenv import load_dotenv

load_dotenv()

# Telegram Bot
BOT_TOKEN = os.getenv("BOT_TOKEN")

# OpenRouter
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1/chat/completions"
AI_MODEL = "openai/gpt-4o-mini"

# Channel settings
CHANNEL_ID = os.getenv("CHANNEL_ID", "@checklytool")
CHANNEL_URL = os.getenv("CHANNEL_URL", "https://t.me/checklytool")

# Limits
BASE_DAILY_LIMIT = 15  # Базовый лимит запросов в день (для теста)

# Database
DATABASE_URL = "sqlite+aiosqlite:///bot.db"
