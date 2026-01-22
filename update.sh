#!/bin/bash

# Быстрое обновление бота на VPS
# Использование: ./update.sh

set -e

echo "🔄 Обновление Teacher AI Bot..."

cd /root/teacher-ai-bot
git pull

echo "🔄 Перезапуск сервиса..."
systemctl restart teacher-bot

sleep 2
echo ""
echo "✅ Обновление завершено!"
echo ""
echo "📊 Статус бота:"
systemctl status teacher-bot --no-pager
