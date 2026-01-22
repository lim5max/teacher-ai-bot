# AI-помощник для учителей (Telegram Bot)

Telegram бот с AI-функционалом для учителей. Использует GLM 4.7 через OpenRouter API.

## Функционал

- **Свободный вопрос** — задайте любой вопрос AI
- **План урока** — генерация плана урока по предмету, теме и классу
- **Создание теста** — генерация тестов с различными типами вопросов

## Особенности

- Обязательная подписка на канал для использования
- Реферальная система (+1 запрос/день за каждого приглашённого друга)
- Базовый лимит: 1 запрос в день

## Установка

### 1. Клонируйте репозиторий

```bash
git clone <repository-url>
cd bot
```

### 2. Создайте виртуальное окружение

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### 3. Установите зависимости

```bash
pip install -r requirements.txt
```

### 4. Настройте переменные окружения

Скопируйте `.env.example` в `.env` и заполните:

```bash
cp .env.example .env
```

Откройте `.env` и укажите:

```
BOT_TOKEN=your_telegram_bot_token_here
OPENROUTER_API_KEY=your_openrouter_api_key_here
CHANNEL_ID=@checklytool
CHANNEL_URL=https://t.me/checklytool
```

### 5. Настройка бота в Telegram

1. Создайте бота через [@BotFather](https://t.me/BotFather)
2. Получите токен бота
3. **Важно:** Добавьте бота администратором в канал `@checklytool` для проверки подписки

### 6. Получение OpenRouter API ключа

1. Зарегистрируйтесь на [OpenRouter](https://openrouter.ai/)
2. Создайте API ключ в личном кабинете
3. Пополните баланс для использования AI моделей

## Запуск

```bash
python bot.py
```

## Структура проекта

```
bot/
├── bot.py              # Точка входа
├── config.py           # Конфигурация
├── handlers/           # Обработчики команд
│   ├── start.py        # /start, проверка подписки
│   ├── menu.py         # Главное меню
│   ├── ai_tools.py     # AI-инструменты
│   └── referral.py     # Реферальная система
├── services/           # Бизнес-логика
│   ├── openrouter.py   # Интеграция с AI
│   ├── subscription.py # Проверка подписки
│   └── limits.py       # Управление лимитами
├── database/           # База данных
│   ├── models.py       # SQLAlchemy модели
│   └── db.py           # Подключение к БД
├── keyboards/          # Клавиатуры
│   └── inline.py       # Inline-кнопки
├── utils/              # Утилиты
│   └── prompts.py      # Промпты для AI
├── requirements.txt
└── .env.example
```

## Деплой на VPS

### Systemd сервис (рекомендуется)

Создайте файл `/etc/systemd/system/teacher-bot.service`:

```ini
[Unit]
Description=Teacher AI Bot
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/bot
ExecStart=/path/to/bot/venv/bin/python bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Запуск:

```bash
sudo systemctl daemon-reload
sudo systemctl enable teacher-bot
sudo systemctl start teacher-bot
```

Просмотр логов:

```bash
sudo journalctl -u teacher-bot -f
```

## Лицензия

MIT
