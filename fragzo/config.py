"""
Конфигурация бота Fragzo.
Все токены и пути хранятся в переменных окружения.
"""

import os

# Telegram бот токен (из @BotFather)
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is not set. Add it to environment variables.")

# Telegram ID администраторов (через запятую)
ADMIN_IDS = [int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()]

# Количество звёзд для VIP-подписки
VIP_PRICES = {
    "1": 9,    # 1 день
    "7": 19,   # 7 дней
    "30": 34,  # 30 дней
    "90": 59,  # 90 дней
}

# Дироритория для данных (SQLite, бэкапы)
DATA_DIR = os.getenv("DATA_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))

# Путь к SQLite базе
DB_PATH = os.path.join(DATA_DIR, "teammates.db")

# Путь к бэкапам
BACKUP_DIR = os.path.join(DATA_DIR, "backups")

# Количество бэкапов для хранения
MAX_BACKUPS = int(os.getenv("MAX_BACKUPS", "10"))

# Telegram ID чата для приглашений (опционально)
INVITE_CHAT_ID = os.getenv("INVITE_CHAT_ID", "")

# Канал для публикации объявления (опционально)
ADS_CHANNEL = os.getenv("ADS_CHANNEL", "")

# Включить ли публикацию объявления в канал
ADS_PUBLISH_ENABLED = os.getenv("ADS_PUBLISH_ENABLED", "false").lower() == "true"

# Лимиты для бесплатных пользователей
FREE_DAILY_REQUESTS = 10
FREE_DAILY_MESSAGES = 3

# Лимиты для VIP
VIP_DAILY_REQUESTS = 9999  # безлимит
VIP_DAILY_MESSAGES = 20

# Максимум активных объявления для бесплатных
FREE_MAX_ADS = 1
VIP_MAX_ADS = 5

# Максимум игр в профиле
MAX_GAMES = 3

# Максимум символов в о себе
MAX_ABOUT = 150

# Ограничение на количество жалоб, при котором анкета скрывается
HIDE_AFTER_COMPLAINTS = 5

# Защита от спама: минимум секунд между действиями
SPAM_DELAY = 1

# Rate limiting
RATE_LIMIT_WINDOW = 60  # seconds
RATE_LIMIT_MAX_ACTIONS = 30  # per window

# Ссылки для реферальной системы (метки)
REF_LINKS = {
    "telegram": "https://t.me/fragzo_bot",
    "youtube": "https://www.youtube.com/@fragzo",
    "tiktok": "https://www.tiktok.com/@fragzo",
}