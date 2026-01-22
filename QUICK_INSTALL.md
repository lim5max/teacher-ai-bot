# 🚀 Быстрая установка на VPS

## Шаг 1: Создай репозиторий на GitHub

1. Открой https://github.com/new
2. Название: `teacher-ai-bot`
3. Выбери **Private**
4. Нажми **Create repository**

## Шаг 2: Запуши код (на своём компьютере)

Открой PowerShell в папке `C:\Users\max\Desktop\bot` и выполни:

```powershell
git remote add origin https://github.com/ТВОЙ_ЮЗЕРНЕЙМ/teacher-ai-bot.git
git branch -M main
git push -u origin main
```

## Шаг 3: Установка на сервере (АВТОМАТИЧЕСКИ)

### Подключись к серверу:
```bash
ssh root@89.111.172.64
```

### Скопируй и выполни (замени данные в первых строках):

```bash
cat > install.sh << 'SCRIPT'
#!/bin/bash
set -e

# ============ НАСТРОЙКИ (ИЗМЕНИ ЭТИ ЗНАЧЕНИЯ) ============
GITHUB_REPO="https://github.com/ТВОЙ_ЮЗЕРНЕЙМ/teacher-ai-bot.git"
BOT_TOKEN="твой_токен_бота"
OPENROUTER_API_KEY="твой_ключ_openrouter"
CHANNEL_ID="-100xxxxxxxxxx"
CHANNEL_URL="https://t.me/название_канала"
# =========================================================

echo "🚀 Начинаем установку Teacher AI Bot..."
apt update && apt upgrade -y
apt install -y python3.11 python3.11-venv python3-pip git

cd /root
[ -d "teacher-ai-bot" ] && rm -rf teacher-ai-bot
git clone $GITHUB_REPO
cd teacher-ai-bot

python3.11 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

cat > .env << EOF
BOT_TOKEN=$BOT_TOKEN
OPENROUTER_API_KEY=$OPENROUTER_API_KEY
CHANNEL_ID=$CHANNEL_ID
CHANNEL_URL=$CHANNEL_URL
EOF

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

systemctl daemon-reload
systemctl enable teacher-bot
systemctl start teacher-bot

sleep 2
echo ""
echo "✅ Установка завершена!"
systemctl status teacher-bot --no-pager
SCRIPT

chmod +x install.sh
./install.sh
```

**После установки удали скрипт (он содержит токены):**
```bash
rm install.sh
```

---

## Полезные команды

```bash
# Статус бота
systemctl status teacher-bot

# Логи в реальном времени
journalctl -u teacher-bot -f

# Перезапуск
systemctl restart teacher-bot

# Обновление бота (после git push)
cd /root/teacher-ai-bot && git pull && systemctl restart teacher-bot
```
