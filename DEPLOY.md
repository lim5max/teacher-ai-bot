# Деплой бота на VPS

## 1. Создание репозитория на GitHub

1. Зайди на https://github.com/new
2. Название: `teacher-ai-bot` (или любое другое)
3. Выбери **Private** (приватный)
4. Нажми **Create repository**
5. Скопируй команды из блока "…or push an existing repository":

```bash
git remote add origin https://github.com/ТВОЙ_ЮЗЕРНЕЙМ/teacher-ai-bot.git
git branch -M main
git push -u origin main
```

Выполни эти команды в папке проекта.

---

## 2. Подготовка VPS

### Подключение к серверу
```bash
ssh root@ТВОЙ_IP_СЕРВЕРА
```

### Установка необходимых пакетов
```bash
apt update && apt upgrade -y
apt install -y python3.11 python3.11-venv python3-pip git
```

---

## 3. Клонирование и настройка бота

### Клонируем репозиторий
```bash
cd /root
git clone https://github.com/ТВОЙ_ЮЗЕРНЕЙМ/teacher-ai-bot.git
cd teacher-ai-bot
```

### Создаём виртуальное окружение
```bash
python3.11 -m venv venv
source venv/bin/activate
```

### Устанавливаем зависимости
```bash
pip install -r requirements.txt
```

### Создаём файл .env
```bash
nano .env
```

Вставь содержимое (замени на свои значения):
```
BOT_TOKEN=твой_токен_бота
OPENROUTER_API_KEY=твой_ключ_openrouter
CHANNEL_ID=-100xxxxxxxxxx
CHANNEL_URL=https://t.me/название_канала
```

Сохрани: `Ctrl+O`, `Enter`, `Ctrl+X`

### Проверяем что бот запускается
```bash
python bot.py
```

Если всё работает — остановим его `Ctrl+C` и настроим автозапуск.

---

## 4. Настройка systemd (автозапуск)

### Создаём сервис
```bash
nano /etc/systemd/system/teacher-bot.service
```

Вставь:
```ini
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
```

Сохрани и выйди.

### Запускаем сервис
```bash
systemctl daemon-reload
systemctl enable teacher-bot
systemctl start teacher-bot
```

### Проверяем статус
```bash
systemctl status teacher-bot
```

Должно показать **active (running)**.

---

## 5. Полезные команды

| Команда | Описание |
|---------|----------|
| `systemctl status teacher-bot` | Статус бота |
| `systemctl restart teacher-bot` | Перезапуск |
| `systemctl stop teacher-bot` | Остановка |
| `journalctl -u teacher-bot -f` | Логи в реальном времени |
| `journalctl -u teacher-bot --since "1 hour ago"` | Логи за последний час |

---

## 6. Обновление бота

Когда внёс изменения в код:

### На локальном компьютере:
```bash
git add .
git commit -m "Описание изменений"
git push
```

### На сервере:
```bash
cd /root/teacher-ai-bot
git pull
systemctl restart teacher-bot
```

---

## Быстрый деплой (одной командой на сервере)

После первоначальной настройки, для обновления достаточно:

```bash
cd /root/teacher-ai-bot && git pull && systemctl restart teacher-bot
```
