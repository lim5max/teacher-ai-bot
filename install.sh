#!/bin/bash

# Автоматическая установка Teacher AI Bot на VPS
# 
# Использование:
#   1. Скопируй этот скрипт на сервер
#   2. Отредактируй переменные ниже (BOT_TOKEN, API_KEY, и т.д.)
#   3. Запусти: chmod +x install.sh && ./install.sh

set -e

# ============ НАСТРОЙКИ (ИЗМЕНИ ЭТИ ЗНАЧЕНИЯ) ============
GITHUB_REPO="https://github.com/ТВОЙ_ЮЗЕРНЕЙМ/teacher-ai-bot.git"
BOT_TOKEN="твой_токен_бота"
OPENROUTER_API_KEY="твой_ключ_openrouter"
CHANNEL_ID="-100xxxxxxxxxx"
CHANNEL_URL="https://t.me/название_канала"
# =========================================================

echo "🚀 Начинаем установку Teacher AI Bot..."

# Обновление системы
echo "📦 Обновление системы..."
apt update && apt upgrade -y

# Установка зависимостей
echo "📦 Установка Python и Git..."
apt install -y python3.11 python3.11-venv python3-pip git

# Клонирование репозитория
echo "📥 Клонирование репозитория..."
cd /root
if [ -d "teacher-ai-bot" ]; then
    echo "⚠️  Папка teacher-ai-bot уже существует. Удаляем..."
    rm -rf teacher-ai-bot
fi
git clone $GITHUB_REPO
cd teacher-ai-bot

# Создание виртуального окружения
echo "🐍 Создание виртуального окружения..."
python3.11 -m venv venv
source venv/bin/activate

# Установка зависимостей Python
echo "📦 Установка зависимостей Python..."
pip install --upgrade pip
pip install -r requirements.txt

# Создание .env файла
echo "⚙️  Создание .env файла..."
cat > .env << EOF
BOT_TOKEN=$BOT_TOKEN
OPENROUTER_API_KEY=$OPENROUTER_API_KEY
CHANNEL_ID=$CHANNEL_ID
CHANNEL_URL=$CHANNEL_URL
EOF

# Проверка запуска (3 секунды)
echo "🧪 Проверка запуска бота..."
timeout 3 python bot.py || true

# Создание systemd сервиса
echo "⚙️  Создание systemd сервиса..."
cat > /etc/systemd/system/teacher-bot.service << 'EOF'
[Unit]
Description=Teacher AI Telegram Bot
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/teacher-ai-bot
Environment=PATH=/root/teacher-ai-bot/venv/bin
ExecStart=/root/teacher-ai-bot/venv/bin/python bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Запуск сервиса
echo "🚀 Запуск сервиса..."
systemctl daemon-reload
systemctl enable teacher-bot
systemctl start teacher-bot

# Проверка статуса
sleep 2
echo ""
echo "✅ Установка завершена!"
echo ""
echo "📊 Статус бота:"
systemctl status teacher-bot --no-pager

echo ""
echo "📝 Полезные команды:"
echo "  Статус:      systemctl status teacher-bot"
echo "  Логи:        journalctl -u teacher-bot -f"
echo "  Перезапуск:  systemctl restart teacher-bot"
echo "  Остановка:   systemctl stop teacher-bot"
