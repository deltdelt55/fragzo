"""
Бот Fragzo — поиск тиммейтов для игр.
Telegram Bot на aiogram3 (FSM + inline keyboards).
База SQLite. Мультивыбор игр/языков/времени. VIP. Ежедневные напоминания.
"""

import asyncio
import logging
import os
import sqlite3
import json
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any, List, Set

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.methods import DeleteMessage
from aiogram.client.default import DefaultBotProperties

from config import (
    BOT_TOKEN, ADMIN_IDS, DATA_DIR, BACKUP_DIR, MAX_BACKUPS,
    VIP_PRICES, FREE_DAILY_REQUESTS, FREE_DAILY_MESSAGES,
    VIP_DAILY_REQUESTS, VIP_DAILY_MESSAGES,
    FREE_MAX_ADS, VIP_MAX_ADS,
    MAX_GAMES, MAX_ABOUT, HIDE_AFTER_COMPLAINTS,
    SPAM_DELAY, REF_LINKS,
    RATE_LIMIT_WINDOW, RATE_LIMIT_MAX_ACTIONS,
)
from games import (
    CATEGORIES, CATEGORY_NAMES, PLATFORMS, PLATFORM_KEYS,
    GAMES, search_game, get_games_by_category, get_categories,
    get_category_name, validate_nickname, validate_about,
    LANGUAGES, TIMES, MICROPHONE, COMMON_RANKS, RANKS,
    get_ranks_for_game, get_all_games_flat,
)
from security import (
    rate_limit, is_admin, require_admin, sanitize_text,
    is_suspicious_user, log_suspicious_activity,
)
from payments import (
    verify_payment_receipt, calculate_vip_days, is_vip_expired,
    get_vip_remaining_days, is_receipt_processed, mark_receipt_processed,
)
from backups import create_backup, restore_backup, list_backups

# ── Настройка логгера ──────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

# ── Инициализация бота ────────────────────────────────────────────────────
bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode="Markdown"))
dp = Dispatcher()

# ── SQLite БД ─────────────────────────────────────────────────────────────
DB_PATH = os.path.join(DATA_DIR, "teammates.db")


def get_db() -> sqlite3.Connection:
    """Получить соединение с БД."""
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Инициализация таблиц БД."""
    conn = get_db()
    c = conn.cursor()

    # Таблица пользователей
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            language_code TEXT,
            vip_until TEXT DEFAULT NULL,
            rating INTEGER DEFAULT 0,
            complaints INTEGER DEFAULT 0,
            is_hidden INTEGER DEFAULT 0,
            created_at TEXT DEFAULT NULL,
            last_daily TEXT DEFAULT NULL,
            daily_requests INTEGER DEFAULT 0,
            daily_messages INTEGER DEFAULT 0,
            ads_slots INTEGER DEFAULT 1,
            referral_count INTEGER DEFAULT 0
        )
    """)

    # Таблица профилей
    c.execute("""
        CREATE TABLE IF NOT EXISTS profiles (
            user_id INTEGER PRIMARY KEY,
            platform TEXT DEFAULT 'PC',
            games TEXT DEFAULT '[]',
            rank TEXT DEFAULT 'новичок',
            cs2_mode TEXT DEFAULT '',
            microphone INTEGER DEFAULT 0,
            language TEXT DEFAULT '["Русский"]',
            time TEXT DEFAULT '["Утро (6-12)"]',
            about TEXT DEFAULT '',
            age_verified INTEGER DEFAULT 0,
            created_at TEXT DEFAULT NULL,
            updated_at TEXT DEFAULT NULL
        )
    """)

    # Таблица объявлений (офферов)
    c.execute("""
        CREATE TABLE IF NOT EXISTS ads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            game TEXT DEFAULT '',
            platform TEXT DEFAULT 'PC',
            rank TEXT DEFAULT '',
            time TEXT DEFAULT '',
            message TEXT DEFAULT '',
            created_at TEXT DEFAULT NULL,
            expires_at TEXT DEFAULT NULL,
            is_active INTEGER DEFAULT 1
        )
    """)

    # Таблица истории игр (для рекомендаций)
    c.execute("""
        CREATE TABLE IF NOT EXISTS game_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            game TEXT DEFAULT '',
            platform TEXT DEFAULT 'PC',
            rank TEXT DEFAULT '',
            matched_with INTEGER DEFAULT NULL,
            rated INTEGER DEFAULT 0,
            created_at TEXT DEFAULT NULL
        )
    """)

    # Таблица VIP-транзакций
    c.execute("""
        CREATE TABLE IF NOT EXISTS vip_transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            amount INTEGER,
            days INTEGER,
            created_at TEXT DEFAULT NULL
        )
    """)

    # Таблица чеков оплаты (deduplication)
    c.execute("""
        CREATE TABLE IF NOT EXISTS payment_receipts (
            receipt_id TEXT PRIMARY KEY,
            user_id INTEGER,
            amount INTEGER,
            processed_at TEXT DEFAULT NULL
        )
    """)

    conn.commit()
    conn.close()


init_db()

# ── FSM (Состояния) ───────────────────────────────────────────────────────
class Form(StatesGroup):
    choosing_language = State()        # Выбор языка интерфейса (Ru/En)
    choosing_platform = State()        # Выбор платформы (PC/Mobile/Console)
    choosing_category = State()        # Выбор категории игр
    choosing_game = State()            # Выбор ОДНОЙ игры (замена choosing_games)
    choosing_rank = State()            # Выбор ранга
    choosing_microphone = State()      # Есть микрофон?
    choosing_languages = State()       # Мультивыбор языков общения
    choosing_times = State()           # Мультивыбор времени игры
    choosing_about = State()           # О себе (текст)
    creating_ad = State()              # Создание объявления
    editing_profile = State()          # Редактирование профиля
    choosing_vip = State()             # Выбор тарифа VIP
    confirming_delete = State()        # Подтверждение удаления


# ── Хелперы работы с БД ───────────────────────────────────────────────────
def get_user(user_id: int) -> Optional[dict]:
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE user_id=?", (user_id,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None


def update_user(user_id: int, **kwargs):
    conn = get_db()
    c = conn.cursor()
    sets = ", ".join([f"{k}=?" for k in kwargs])
    vals = list(kwargs.values()) + [user_id]
    c.execute(f"UPDATE users SET {sets} WHERE user_id=?", vals)
    conn.commit()
    conn.close()


def insert_user(user_id: int, username: str, first_name: str, language_code: str):
    conn = get_db()
    c = conn.cursor()
    now = datetime.now(timezone.utc).isoformat()
    c.execute(
        "INSERT OR IGNORE INTO users (user_id, username, first_name, language_code, created_at) VALUES (?, ?, ?, ?, ?)",
        (user_id, username, first_name, language_code, now),
    )
    conn.commit()
    conn.close()


def save_profile(user_id: int, **kwargs):
    conn = get_db()
    c = conn.cursor()
    # Сериализуем списки в JSON
    # game теперь строка (одна игра), конвертируем в список для совместимости с БД
    game = kwargs.get("game", "")
    games_list = [game] if game else []
    games = json.dumps(games_list, ensure_ascii=False)

    languages = kwargs.get("language", ["Русский"])
    if isinstance(languages, list):
        languages = json.dumps(languages, ensure_ascii=False)
    times = kwargs.get("time", ["Утро (6-12)"])
    if isinstance(times, list):
        times = json.dumps(times, ensure_ascii=False)
    now = datetime.now(timezone.utc).isoformat()
    vals = (
        user_id,
        kwargs.get("platform", "PC"),
        games,
        kwargs.get("rank", "новичок"),
        kwargs.get("cs2_mode", ""),
        kwargs.get("microphone", 0),
        languages,
        times,
        kwargs.get("about", ""),
        now,
    )
    c.execute(
        """INSERT INTO profiles (user_id, platform, games, rank, cs2_mode, microphone, language, time, about, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT(user_id) DO UPDATE SET
               platform=excluded.platform,
               games=excluded.games,
               rank=excluded.rank,
               cs2_mode=excluded.cs2_mode,
               microphone=excluded.microphone,
               language=excluded.language,
               time=excluded.time,
               about=excluded.about,
               updated_at=excluded.updated_at""",
        vals,
    )
    conn.commit()
    conn.close()


def get_profile(user_id: int) -> Optional[dict]:
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM profiles WHERE user_id=?", (user_id,))
    row = c.fetchone()
    conn.close()
    if row:
        d = dict(row)
        # Парсим JSON поля
        for field in ["games", "language", "time"]:
            try:
                d[field] = json.loads(d[field]) if d[field] else []
            except:
                d[field] = []
        return d
    return None


def insert_ad(user_id: int, game: str, platform: str, rank: str, time: str, message: str):
    conn = get_db()
    c = conn.cursor()
    created = datetime.now(timezone.utc).isoformat()
    expires = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
    c.execute(
        """INSERT INTO ads (user_id, game, platform, rank, time, message, created_at, expires_at, is_active)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1)""",
        (user_id, game, platform, rank, time, message, created, expires),
    )
    conn.commit()
    conn.close()


def get_active_ads(user_id: int = None, limit: int = None) -> List[dict]:
    conn = get_db()
    c = conn.cursor()
    if user_id:
        c.execute("SELECT * FROM ads WHERE user_id=? AND is_active=1 ORDER BY created_at DESC", (user_id,))
    else:
        c.execute("SELECT * FROM ads WHERE is_active=1 ORDER BY created_at DESC")
    if limit:
        c.execute(c._last_executed.replace("SELECT", f"SELECT LIMIT {limit}"))
    rows = c.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def deactivate_ad(ad_id: int):
    conn = get_db()
    c = conn.cursor()
    c.execute("UPDATE ads SET is_active=0 WHERE id=?", (ad_id,))
    conn.commit()
    conn.close()


def get_user_ads_count(user_id: int) -> int:
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM ads WHERE user_id=? AND is_active=1", (user_id,))
    row = c.fetchone()
    conn.close()
    return row[0] if row else 0


# ── Ежедневные напоминания + продвижение VIP ───────────────────────────────
DAYS_IN_CHAT = {}  # user_id -> last reminder date string


def check_daily_reminder(user_id: int) -> bool:
    """Проверить и выдать ежедневное напоминание + продвижение VIP."""
    from config import SPAM_DELAY
    now = datetime.now(timezone.utc)
    last = DAYS_IN_CHAT.get(user_id)
    if last and (now - datetime.fromisoformat(last)).days >= 1:
        DAYS_IN_CHAT[user_id] = now.isoformat()
        return True
    elif not last:
        DAYS_IN_CHAT[user_id] = now.isoformat()
        return True
    return False


def daily_broadcast():
    """Ежедневная рассылка (только админам по команде, не спам пользователям)."""
    pass


# ── Инлайн-клавиатуры ────────────────────────────────────────────────────
def make_keyboard(prefix: str, *texts: str) -> types.InlineKeyboardMarkup:
    """Создаёт инлайн-клавиатуру с заданным префиксом callback_data. 2 кнопки в ряд."""
    keyboard = []
    row = []
    for i, text in enumerate(texts, 1):
        row.append(types.InlineKeyboardButton(text=text, callback_data=f"{prefix}:{text}"))
        if i % 2 == 0:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    return types.InlineKeyboardMarkup(inline_keyboard=keyboard)


def cancel_keyboard() -> types.InlineKeyboardMarkup:
    """Клавиатура с кнопкой Отмена."""
    return make_keyboard("cancel", "Отмена")


def platform_keyboard() -> types.InlineKeyboardMarkup:
    return make_keyboard("platform", *PLATFORMS)


def category_keyboard(platform: str) -> types.InlineKeyboardMarkup:
    """Клавиатура категорий для платформы."""
    cats = get_categories_for_platform(platform)
    # Добавляем "Другое" для ручного ввода
    buttons = [get_category_name(c) for c in cats]
    buttons.append("➕ Другое (ввести вручную)")
    return make_keyboard("category", *buttons)


def games_keyboard(platform: str, category: str) -> types.InlineKeyboardMarkup:
    """Клавиатура игр для выбора ОДНОЙ игры (без мультивыбора)."""
    games_list = get_games_by_category(platform, category)
    keyboard = []
    row = []
    for i, game in enumerate(games_list, 1):
        row.append(types.InlineKeyboardButton(text=game, callback_data=f"game_select:{game}"))
        if i % 2 == 0:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    # Кнопка "Назад" в конце
    keyboard.append([types.InlineKeyboardButton(text="↩️ Назад", callback_data="category_back")])
    return types.InlineKeyboardMarkup(inline_keyboard=keyboard)


def ranks_keyboard(game: str) -> types.InlineKeyboardMarkup:
    ranks_list = get_ranks_for_game(game)
    keyboard = []
    row = []
    for i, rank in enumerate(ranks_list[:10], 1):  # показываем первые 10
        row.append(types.InlineKeyboardButton(text=rank, callback_data=f"rank:{rank}"))
        if i % 2 == 0:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    keyboard.append([types.InlineKeyboardButton(text="➕ Ввести свой ранг", callback_data="rank:custom")])
    return types.InlineKeyboardMarkup(inline_keyboard=keyboard)


def micro_keyboard() -> types.InlineKeyboardMarkup:
    return make_keyboard("micro", *MICROPHONE)


def languages_keyboard(selected: Set[str] = None) -> types.InlineKeyboardMarkup:
    """Мультивыбор языков с чекмарками."""
    if selected is None:
        selected = {"Русский"}
    keyboard = []
    row = []
    for i, lang in enumerate(LANGUAGES, 1):
        mark = " ✅" if lang in selected else ""
        row.append(types.InlineKeyboardButton(text=f"{lang}{mark}", callback_data=f"lang_toggle:{lang}"))
        if i % 2 == 0:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    keyboard.append([types.InlineKeyboardButton(text="✅ Готово", callback_data="langs_done")])
    return types.InlineKeyboardMarkup(inline_keyboard=keyboard)


def times_keyboard(selected: Set[str] = None) -> types.InlineKeyboardMarkup:
    """Мультивыбор времени с чекмарками."""
    if selected is None:
        selected = {"Вечер (18-23)"}
    keyboard = []
    row = []
    for i, t in enumerate(TIMES, 1):
        mark = " ✅" if t in selected else ""
        row.append(types.InlineKeyboardButton(text=f"{t}{mark}", callback_data=f"time_toggle:{t}"))
        if i % 2 == 0:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    keyboard.append([types.InlineKeyboardButton(text="✅ Готово", callback_data="times_done")])
    return types.InlineKeyboardMarkup(inline_keyboard=keyboard)


def main_menu_keyboard(lang: str = "ru") -> types.InlineKeyboardMarkup:
    """Главное меню."""
    if lang == "ru":
        return make_keyboard("menu", "👤 Профиль", "🔍 Найти напарника", "📢 Объявления", "⭐ VIP", "💬 Поддержка")
    else:
        return make_keyboard("menu", "👤 Profile", "🔍 Find teammate", "📢 Announcements", "⭐ VIP", "💬 Support")


def profile_keyboard(lang: str = "ru") -> types.InlineKeyboardMarkup:
    if lang == "ru":
        return make_keyboard("profile_action", "✏️ Редактировать", "🗑 Удалить", "↩️ Назад")
    else:
        return make_keyboard("profile_action", "✏️ Edit", "🗑 Delete", "↩️ Back")


def ads_keyboard(lang: str = "ru") -> types.InlineKeyboardMarkup:
    if lang == "ru":
        return make_keyboard("ads_action", "➕ Создать объявление", "🗑 Удалить мои", "↩️ Назад")
    else:
        return make_keyboard("ads_action", "➕ Create ad", "🗑 Delete mine", "↩️ Back")


def vip_keyboard(lang: str = "ru") -> types.InlineKeyboardMarkup:
    if lang == "ru":
        return make_keyboard("vip_action", "💳 Купить VIP", "↩️ Назад")
    else:
        return make_keyboard("vip_action", "💳 Buy VIP", "↩️ Back")


def support_keyboard(lang: str = "ru") -> types.InlineKeyboardMarkup:
    return make_keyboard("support", "Написать в поддержку" if lang == "ru" else "Contact support")


# ── Тексты (RU/EN) ──────────────────────────────────────────────────────
TEXT = {
    "ru": {
        "start": "🎮 Привет! Я бот **Fragzo** — ищу напарников для игр.\n\n"
                 "Вот что я умею:\n"
                 "• Создавать профиль с играми, рангом, платформой\n"
                 "• Находить напарников по игре, ранге и платформе\n"
                 "• Оставлять объявления «Ищу команду» (24ч)\n"
                 "• VIP-подписку с бонусами\n"
                 "• Статистику и историю матчей\n\n"
                 "Выбери язык интерфейса:",
        "menu": "📋 Меню",
        "profile": "👤 Профиль",
        "find": "🔍 Найти напарника",
        "ads": "📢 Объявления",
        "vip": "⭐ VIP",
        "settings": "⚙️ Настройки",
        "support": "💬 Поддержка",
        "back": "↩️ Назад",
        "cancel": "❌ Отмена",
        "yes": "✅ Да",
        "no": "❌ Нет",
        "profile_created": "✅ Профиль создан!",
        "profile_updated": "✅ Профиль обновлён!",
        "profile_not_found": "Профиль не найден. Сначала создайте его.",
        "select_platform": "💻 **Выбери платформу:**",
        "select_category": "🎮 **Выбери категорию игр:**",
        "select_games": "🎮 **Выбери игры (можно несколько):**\nНажми на игру, чтобы выбрать/убрать. Макс {max_games}.",
        "select_rank": "📊 **Выбери ранг в {game}:**",
        "select_micro": "🎤 **Есть микрофон?**",
        "select_languages": "🗣 **Языки общения (можно несколько):**",
        "select_times": "⏰ **Когда играешь (можно несколько):**",
        "enter_about": "📝 **Напиши о себе (макс {max_about} символов):**\nНапример: любимые режимы, стиль игры, что ищешь в напарнике.",
        "ad_created": "✅ Объявление создано! Оно живет 24 часа.",
        "ad_your": "📢 **Твои объявления:**",
        "no_ads": "У тебя нет активных объявлений.",
        "find_result": "🔍 Найден подходящий профиль!",
        "no_matches": "Подходящих игроков нет. Попробуй изменить фильтры.",
        "daily_reminder": "🔄 **Ежедневное напоминание:**\nНе нашел напарника? Попробуй обновить профиль или оставить объявление!",
        "vip_promo": "⭐ **VIP-подписка:**\n"
                     "• Приоритет в подборе напарников\n"
                     "• Значок ⭐ в профиле\n"
                     "• До 5 активных объявлений (вместо 1)\n"
                     "• Расширенные фильтры поиска\n"
                     "• Список «кто хочет играть со мной»\n\n"
                     "Тарифы:\n"
                     "• 9 ⭐ — 1 день\n"
                     "• 19 ⭐ — 7 дней\n"
                     "• 34 ⭐ — 30 дней\n"
                     "• 59 ⭐ — 90 дней",
        "buy_vip": "Купить VIP",
        "refill_balance": "Пополнить баланс",
        "refund": "Возврат",
        "admin_panel": "🛠 Админ-панель",
        "stats": "📊 Статистика",
        "backup": "💾 Бэкап",
        "db_info": "📄 Инфо о БД",
        "complaint": "🚫 Жалоба",
        "banned": "⚠️ Пользователь заблокирован",
        "unban": "Разбан",
        "games_selected": "✅ Выбрано игр: {count}/{max}",
        "need_at_least_one_game": "❌ Нужно выбрать минимум 1 игру!",
        "max_games_reached": "❌ Максимум {max} игр!",
        "profile_saved": "✅ **Профиль сохранён!**\n\nТеперь ты в поиске. Используй меню ниже.",
    },
    "en": {
        "start": "🎮 Hello! I'm **Fragzo** — a bot for finding teammates.\n\n"
                 "What I can do:\n"
                 "• Create profile with games, rank, platform\n"
                 "• Find teammates by game, rank, platform\n"
                 "• Leave 'Looking for team' ads (24h)\n"
                 "• VIP subscription with bonuses\n"
                 "• Statistics and match history\n\n"
                 "Choose interface language:",
        "menu": "📋 Menu",
        "profile": "👤 Profile",
        "find": "🔍 Find teammate",
        "ads": "📢 Announcements",
        "vip": "⭐ VIP",
        "settings": "⚙️ Settings",
        "support": "💬 Support",
        "back": "↩️ Back",
        "cancel": "❌ Cancel",
        "yes": "✅ Yes",
        "no": "❌ No",
        "profile_created": "✅ Profile created!",
        "profile_updated": "✅ Profile updated!",
        "profile_not_found": "Profile not found. Create it first.",
        "select_platform": "💻 **Choose platform:**",
        "select_category": "🎮 **Choose game category:**",
        "select_games": "🎮 **Select games (multiple allowed):**\nTap to select/deselect. Max {max_games}.",
        "select_rank": "📊 **Choose rank in {game}:**",
        "select_micro": "🎤 **Do you have a microphone?**",
        "select_languages": "🗣 **Languages (multiple allowed):**",
        "select_times": "⏰ **When do you play (multiple):**",
        "enter_about": "📝 **About yourself (max {max_about} chars):**\nE.g. favorite modes, playstyle, what you seek in a teammate.",
        "ad_created": "✅ Announcement created! It lasts 24 hours.",
        "ad_your": "📢 **Your announcements:**",
        "no_ads": "You have no active announcements.",
        "find_result": "🔍 Found a matching profile!",
        "no_matches": "No matching players found. Try changing filters.",
        "daily_reminder": "🔄 **Daily reminder:**\nDidn't find a teammate? Try updating your profile or leaving an announcement!",
        "vip_promo": "⭐ **VIP Subscription:**\n"
                     "• Priority in matchmaking\n"
                     "• ⭐ badge on profile\n"
                     "• Up to 5 active ads (instead of 1)\n"
                     "• Extended search filters\n"
                     "• 'Who wants to play with me' list\n\n"
                     "Tariffs:\n"
                     "• 9 ⭐ — 1 day\n"
                     "• 19 ⭐ — 7 days\n"
                     "• 34 ⭐ — 30 days\n"
                     "• 59 ⭐ — 90 days",
        "buy_vip": "Buy VIP",
        "refill_balance": "Refill balance",
        "refund": "Refund",
        "admin_panel": "🛠 Admin Panel",
        "stats": "📊 Statistics",
        "backup": "💾 Backup",
        "db_info": "📄 DB Info",
        "complaint": "🚫 Report",
        "banned": "⚠️ User banned",
        "unban": "Unban",
        "games_selected": "✅ Games selected: {count}/{max}",
        "need_at_least_one_game": "❌ Select at least 1 game!",
        "max_games_reached": "❌ Max {max} games!",
        "profile_saved": "✅ **Profile saved!**\n\nYou're now searchable. Use menu below.",
    },
}


def get_text(lang: str, key: str, **kwargs) -> str:
    """Получить текст на нужном языке с форматированием."""
    template = TEXT.get(lang, TEXT["ru"]).get(key, key)
    return template.format(**kwargs) if kwargs else template


# ── Вспомогательные функции для состояния ────────────────────────────────
def get_state_data(state: FSMContext) -> dict:
    """Получить данные состояния синхронно (для callback-хендлеров)."""
    # В aiogram 3 state.get_data() асинхронный, но в callback мы в async
    pass


# ── Обработчики команд ────────────────────────────────────────────────────

@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    user = message.from_user
    uid = user.id
    username = user.username or ""
    first_name = user.first_name or ""

    insert_user(uid, username, first_name, user.language_code or "ru")
    await state.clear()

    # Сначала выбор языка интерфейса
    await message.answer(
        get_text("ru", "start"),  # показываем на обоих языках сразу
        reply_markup=make_keyboard("lang", "Русский", "English")
    )


@dp.message(Command("find"))
async def cmd_find(message: types.Message, state: FSMContext):
    """Поиск напарников — старт с выбора платформы."""
    await state.clear()
    await state.set_state(Form.choosing_platform)
    await message.answer(
        get_text(message.from_user.language_code or "ru", "select_platform"),
        reply_markup=platform_keyboard()
    )


@dp.message(Command("profile"))
async def cmd_profile(message: types.Message, state: FSMContext):
    user = message.from_user
    uid = user.id
    lang = user.language_code or "ru"
    profile = get_profile(uid)
    if not profile:
        await message.answer(get_text(lang, "profile_not_found"))
        return

    # Формируем текст профиля
    games = profile.get("games", [])
    languages = profile.get("language", [])
    times = profile.get("time", [])

    text = "👤 **Твой профиль:**\n" if lang == "ru" else "👤 **Your profile:**\n"
    text += f"• Платформа: {profile.get('platform', 'PC')}\n"
    text += f"• Игры: {', '.join(games) if games else '—'}\n"
    text += f"• Ранг: {profile.get('rank', 'новичок')}\n"
    text += f"• Микрофон: {'Да' if profile.get('microphone') else 'Нет'}\n"
    text += f"• Языки: {', '.join(languages) if languages else '—'}\n"
    text += f"• Время: {', '.join(times) if times else '—'}\n"
    text += f"• О себе: {profile.get('about', '—')[:100]}"

    await message.answer(text, reply_markup=profile_keyboard(lang))


@dp.message(Command("ads"))
async def cmd_ads(message: types.Message, state: FSMContext):
    user = message.from_user
    uid = user.id
    lang = user.language_code or "ru"
    ads = get_active_ads(uid)
    text = get_text(lang, "ad_your")
    if ads:
        for ad in ads[:5]:
            text += f"\n• {ad['game']} ({ad['platform']}, {ad['rank']}) — {ad['time']}"
    else:
        text += get_text(lang, "no_ads")
    await message.answer(text, reply_markup=ads_keyboard(lang))


@dp.message(Command("vip"))
async def cmd_vip(message: types.Message, state: FSMContext):
    user = message.from_user
    uid = user.id
    lang = user.language_code or "ru"
    user_data = get_user(uid)

    if not user_data:
        insert_user(uid, user.username or "", user.first_name or "", lang)
        user_data = get_user(uid)

    vip_until = user_data.get("vip_until")
    remaining = get_vip_remaining_days(datetime.fromisoformat(vip_until) if vip_until else None)

    text = get_text(lang, "vip_promo")
    if remaining > 0:
        text += f"\n\n⏰ Осталось дней VIP: {remaining}" if lang == "ru" else f"\n\n⏰ VIP days left: {remaining}"
    else:
        text += "\n\nУ тебя нет активного VIP." if lang == "ru" else "\n\nNo active VIP."

    await message.answer(text, reply_markup=vip_keyboard(lang))


@dp.message(Command("stats"))
async def cmd_stats(message: types.Message, state: FSMContext):
    """Только для админов."""
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ Нет доступа")
        return

    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM users")
    total_users = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM users WHERE vip_until IS NOT NULL AND vip_until > date('now')")
    vip_users = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM ads WHERE is_active=1")
    active_ads = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM profiles")
    total_profiles = c.fetchone()[0]

    conn.close()

    text = f"📊 Статистика бота:\n"
    text += f"• Всего пользователей: {total_users}\n"
    text += f"• Активных VIP: {vip_users}\n"
    text += f"• Активных объявлений: {active_ads}\n"
    text += f"• Профилей: {total_profiles}"

    await message.answer(text, reply_markup=make_keyboard("admin", "💾 Бэкап", "📄 Инфо о БД", "↩️ Назад"))


@dp.message(Command("backup"))
async def cmd_backup(message: types.Message, state: FSMContext):
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ Нет доступа")
        return

    path = create_backup()
    if path:
        with open(path, "rb") as f:
            await bot.send_document(chat_id=message.from_user.id, document=f, filename="teammates_backup.db")
    else:
        await message.answer("❌ Бэкап не создан")


@dp.message(Command("dbinfo"))
async def cmd_dbinfo(message: types.Message, state: FSMContext):
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ Нет доступа")
        return

    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = c.fetchall()
    conn.close()

    text = "📄 Информация о БД:\n"
    for t in tables:
        tname = t[0]
        c2 = sqlite3.connect(DB_PATH).cursor()
        c2.execute(f"SELECT COUNT(*) FROM {tname}")
        count = c2.fetchone()[0]
        c2.close()
        text += f"• {tname}: {count} записей\n"

    await message.answer(text, reply_markup=make_keyboard("admin", "↩️ Назад"))


# ── Обработчики callback'ов ──────────────────────────────────────────────

# 1. Выбор языка интерфейса (при старте)
@dp.callback_query(F.data.startswith("lang:"))
async def lang_callback(callback: types.CallbackQuery, state: FSMContext):
    lang = callback.data.split(":", 1)[1]
    await state.update_data(interface_lang=lang)
    await state.set_state(Form.choosing_platform)
    await callback.message.answer(
        get_text(lang, "select_platform"),
        reply_markup=platform_keyboard()
    )
    await callback.answer()


# 2. Выбор платформы
@dp.callback_query(F.data.startswith("platform:"))
async def platform_callback(callback: types.CallbackQuery, state: FSMContext):
    platform = callback.data.split(":", 1)[1]
    await state.update_data(platform=platform)
    lang = callback.from_user.language_code or "ru"
    await state.set_state(Form.choosing_category)
    await callback.message.answer(
        get_text(lang, "select_category"),
        reply_markup=category_keyboard(platform)
    )
    await callback.answer()


# 3. Выбор категории
@dp.callback_query(F.data.startswith("category:"))
async def category_callback(callback: types.CallbackQuery, state: FSMContext):
    category_display = callback.data.split(":", 1)[1]
    lang = callback.from_user.language_code or "ru"
    data = await state.get_data()
    platform = data.get("platform", "PC")

    # Находим ключ категории по отображаемому имени
    category_key = None
    for key in CATEGORIES:
        if get_category_name(key) == category_display:
            category_key = key
            break

    if not category_key and category_display == "➕ Другое (ввести вручную)":
        await state.set_state(Form.choosing_category)
        await callback.message.answer(
            "Введи название категории вручную:" if lang == "ru" else "Enter category name manually:",
            reply_markup=cancel_keyboard()
        )
        await callback.answer()
        return

    if not category_key:
        await callback.answer("Категория не найдена", show_alert=True)
        return

    await state.update_data(category=category_key)
    await state.set_state(Form.choosing_game)
    await callback.message.answer(
        get_text(lang, "select_games"),
        reply_markup=games_keyboard(platform, category_key)
    )
    await callback.answer()


# 4. Выбор ОДНОЙ игры (новый простой callback)
@dp.callback_query(F.data.startswith("game_select:"))
async def game_select_callback(callback: types.CallbackQuery, state: FSMContext):
    game = callback.data.split(":", 1)[1]
    lang = callback.from_user.language_code or "ru"

    await state.update_data(game=game)
    data = await state.get_data()

    # Для CS2 показываем выбор режима
    if game.lower() in ["counter-strike 2", "cs2", "cs:go", "csgo", "cs"]:
        await state.set_state(Form.choosing_rank)
        await callback.message.answer(
            "🎮 **Выбери режим CS2:**",
            reply_markup=make_keyboard("cs2_mode",
                "🏆 Competitive (Серебро — Глобал)",
                "🥇 Premier (0 — 30000+)",
                "🎯 FACEIT (Уровень 1 — 10)"
            )
        )
    else:
        await state.set_state(Form.choosing_rank)
        await callback.message.answer(
            get_text(lang, "select_rank", game=game),
            reply_markup=ranks_keyboard(game)
        )
    await callback.answer()


# 5. Назад от выбора игры
@dp.callback_query(F.data == "category_back")
async def category_back_callback(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    platform = data.get("platform", "PC")
    lang = callback.from_user.language_code or "ru"
    await state.set_state(Form.choosing_category)
    await callback.message.edit_text(
        get_text(lang, "select_category"),
        reply_markup=category_keyboard(platform)
    )
    await callback.answer()


# 7. Выбор режима рангов для CS2 (Competitive / Premier / FACEIT)
@dp.callback_query(F.data.startswith("cs2_mode:"))
async def cs2_mode_callback(callback: types.CallbackQuery, state: FSMContext):
    mode = callback.data.split(":", 1)[1]
    lang = callback.from_user.language_code or "ru"

    mode_map = {
        "competitive": "cs2",
        "premier": "cs2_premier",
        "faceit": "cs2_faceit",
    }

    rank_key = mode_map.get(mode, "cs2")

    # Сохраняем выбранный режим для отображения в профиле
    await state.update_data(cs2_mode=mode)
    await state.update_data(rank_key=rank_key)
    await state.set_state(Form.choosing_rank)

    # Показываем ранги для выбранного режима
    await callback.message.answer(
        get_text(lang, "select_rank", game="Counter-Strike 2"),
        reply_markup=ranks_keyboard(rank_key)
    )
    await callback.answer()


# 7.1 Выбор ранга
@dp.callback_query(F.data.startswith("rank:"))
async def rank_callback(callback: types.CallbackQuery, state: FSMContext):
    rank = callback.data.split(":", 1)[1]
    lang = callback.from_user.language_code or "ru"

    if rank == "custom":
        await state.set_state(Form.choosing_rank)
        await callback.message.answer(
            "Введи свой ранг вручную:" if lang == "ru" else "Enter your rank manually:",
            reply_markup=cancel_keyboard()
        )
        await callback.answer()
        return

    await state.update_data(rank=rank)
    await state.set_state(Form.choosing_microphone)
    await callback.message.answer(
        get_text(lang, "select_micro"),
        reply_markup=micro_keyboard()
    )
    await callback.answer()


# 8. Микрофон
@dp.callback_query(F.data.startswith("micro:"))
async def micro_callback(callback: types.CallbackQuery, state: FSMContext):
    micro = callback.data.split(":", 1)[1] == "Да"
    await state.update_data(microphone=micro)
    lang = callback.from_user.language_code or "ru"
    await state.set_state(Form.choosing_languages)
    await callback.message.answer(
        get_text(lang, "select_languages"),
        reply_markup=languages_keyboard({"Русский"})
    )
    await callback.answer()


# 9. Мультивыбор языков (toggle)
@dp.callback_query(F.data.startswith("lang_toggle:"))
async def lang_toggle_callback(callback: types.CallbackQuery, state: FSMContext):
    lang_item = callback.data.split(":", 1)[1]
    data = await state.get_data()
    selected: Set[str] = set(data.get("selected_languages", ["Русский"]))

    if lang_item in selected:
        if len(selected) <= 1:
            await callback.answer("Нужен минимум 1 язык" if data.get("interface_lang") == "Русский" else "Need at least 1 language", show_alert=True)
            return
        selected.remove(lang_item)
    else:
        selected.add(lang_item)

    await state.update_data(selected_languages=list(selected))
    await callback.message.edit_reply_markup(reply_markup=languages_keyboard(selected))
    await callback.answer()


# 10. Готово с языками
@dp.callback_query(F.data == "langs_done")
async def langs_done_callback(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    selected: Set[str] = set(data.get("selected_languages", ["Русский"]))
    await state.update_data(language=list(selected))
    lang = callback.from_user.language_code or "ru"
    await state.set_state(Form.choosing_times)
    await callback.message.answer(
        get_text(lang, "select_times"),
        reply_markup=times_keyboard({"Вечер (18-23)"})
    )
    await callback.answer()


# 11. Мультивыбор времени (toggle)
@dp.callback_query(F.data.startswith("time_toggle:"))
async def time_toggle_callback(callback: types.CallbackQuery, state: FSMContext):
    time_item = callback.data.split(":", 1)[1]
    data = await state.get_data()
    selected: Set[str] = set(data.get("selected_times", ["Вечер (18-23)"]))

    if time_item in selected:
        if len(selected) <= 1:
            await callback.answer("Нужен минимум 1 слот времени" if data.get("interface_lang") == "Русский" else "Need at least 1 time slot", show_alert=True)
            return
        selected.remove(time_item)
    else:
        selected.add(time_item)

    await state.update_data(selected_times=list(selected))
    await callback.message.edit_reply_markup(reply_markup=times_keyboard(selected))
    await callback.answer()


# 12. Готово со временем
@dp.callback_query(F.data == "times_done")
async def times_done_callback(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    selected: Set[str] = set(data.get("selected_times", ["Вечер (18-23)"]))
    await state.update_data(time=list(selected))
    lang = callback.from_user.language_code or "ru"
    await state.set_state(Form.choosing_about)
    await callback.message.answer(
        get_text(lang, "enter_about", max_about=MAX_ABOUT),
        reply_markup=cancel_keyboard()
    )
    await callback.answer()


# 13. Обработка текстового ввода (ранг вручную, о себе, категория вручную)
@dp.message(Form.choosing_rank)
async def rank_text_input(message: types.Message, state: FSMContext):
    rank = message.text.strip()
    lang = message.from_user.language_code or "ru"
    if not rank or len(rank) > 30:
        await message.answer("Ранг должен быть 1-30 символов" if lang == "ru" else "Rank must be 1-30 chars")
        return
    await state.update_data(rank=rank)
    await state.set_state(Form.choosing_microphone)
    await message.answer(get_text(lang, "select_micro"), reply_markup=micro_keyboard())


@dp.message(Form.choosing_about)
async def about_text_input(message: types.Message, state: FSMContext):
    about = message.text.strip()
    lang = message.from_user.language_code or "ru"
    valid, result = validate_about(about)
    if not valid:
        await message.answer(result)
        return
    # Сохраняем профиль
    data = await state.get_data()
    uid = message.from_user.id
    save_profile(uid, **data)
    await state.clear()
    await message.answer(
        get_text(lang, "profile_saved"),
        reply_markup=main_menu_keyboard(lang)
    )


@dp.message(Form.choosing_category)
async def category_text_input(message: types.Message, state: FSMContext):
    category = message.text.strip()
    lang = message.from_user.language_code or "ru"
    if not category:
        return
    data = await state.get_data()
    platform = data.get("platform", "PC")
    await state.update_data(category=category)
    await state.set_state(Form.choosing_game)
    await message.answer(
        get_text(lang, "select_games"),
        reply_markup=games_keyboard(platform, category)
    )


# 14. Главное меню (обработка кнопок меню)
@dp.callback_query(F.data.startswith("menu:"))
async def menu_callback(callback: types.CallbackQuery, state: FSMContext):
    action = callback.data.split(":", 1)[1]
    lang = callback.from_user.language_code or "ru"
    uid = callback.from_user.id

    if action in ["👤 Профиль", "👤 Profile"]:
        profile = get_profile(uid)
        if not profile:
            await callback.message.answer(get_text(lang, "profile_not_found"))
            await callback.answer()
            return
        games = profile.get("games", [])
        languages = profile.get("language", [])
        times = profile.get("time", [])
        text = "👤 **Твой профиль:**\n" if lang == "ru" else "👤 **Your profile:**\n"
        text += f"• Платформа: {profile.get('platform', 'PC')}\n"
        text += f"• Игры: {', '.join(games) if games else '—'}\n"
        text += f"• Ранг: {profile.get('rank', 'новичок')}\n"
        text += f"• Микрофон: {'Да' if profile.get('microphone') else 'Нет'}\n"
        text += f"• Языки: {', '.join(languages) if languages else '—'}\n"
        text += f"• Время: {', '.join(times) if times else '—'}\n"
        text += f"• О себе: {profile.get('about', '—')[:100]}"
        await callback.message.answer(text, reply_markup=profile_keyboard(lang))

    elif action in ["🔍 Найти напарника", "🔍 Find teammate"]:
        await state.clear()
        await state.set_state(Form.choosing_platform)
        await callback.message.answer(get_text(lang, "select_platform"), reply_markup=platform_keyboard())

    elif action in ["📢 Объявления", "📢 Announcements"]:
        ads = get_active_ads(uid)
        text = get_text(lang, "ad_your")
        if ads:
            for ad in ads[:5]:
                text += f"\n• {ad['game']} ({ad['platform']}, {ad['rank']}) — {ad['time']}"
        else:
            text += get_text(lang, "no_ads")
        await callback.message.answer(text, reply_markup=ads_keyboard(lang))

    elif action in ["⭐ VIP"]:
        user_data = get_user(uid)
        vip_until = user_data.get("vip_until") if user_data else None
        remaining = get_vip_remaining_days(datetime.fromisoformat(vip_until) if vip_until else None)
        text = get_text(lang, "vip_promo")
        if remaining > 0:
            text += f"\n\n⏰ Осталось дней VIP: {remaining}" if lang == "ru" else f"\n\n⏰ VIP days left: {remaining}"
        else:
            text += "\n\nУ тебя нет активного VIP." if lang == "ru" else "\n\nNo active VIP."
        await callback.message.answer(text, reply_markup=vip_keyboard(lang))

    elif action in ["💬 Поддержка", "💬 Support"]:
        await callback.message.answer(
            "💬 Напишите нам: @fragzo\\_support" if lang == "ru" else "💬 Contact us: @fragzo\\_support",
            reply_markup=support_keyboard(lang)
        )

    elif action in ["Назад", "Back"]:
        await state.clear()
        await callback.message.answer(
            get_text(lang, "menu"),
            reply_markup=main_menu_keyboard(lang)
        )

    await callback.answer()


# 15. Действия с профилем
@dp.callback_query(F.data.startswith("profile_action:"))
async def profile_action_callback(callback: types.CallbackQuery, state: FSMContext):
    action = callback.data.split(":", 1)[1]
    lang = callback.from_user.language_code or "ru"
    uid = callback.from_user.id

    if action in ["✏️ Редактировать", "✏️ Edit"]:
        await state.clear()
        await state.set_state(Form.choosing_platform)
        await callback.message.answer(get_text(lang, "select_platform"), reply_markup=platform_keyboard())

    elif action in ["🗑 Удалить", "🗑 Delete"]:
        await state.set_state(Form.confirming_delete)
        await callback.message.answer(
            "❓ Уверен, что хочешь удалить профиль? Это действие необратимо." if lang == "ru"
            else "❓ Sure you want to delete your profile? This cannot be undone.",
            reply_markup=make_keyboard("confirm_delete", "✅ Да, удалить", "❌ Нет, оставить")
        )

    elif action in ["↩️ Назад", "↩️ Back"]:
        await callback.message.answer(get_text(lang, "menu"), reply_markup=main_menu_keyboard(lang))

    await callback.answer()


@dp.callback_query(F.data.startswith("confirm_delete:"))
async def confirm_delete_callback(callback: types.CallbackQuery, state: FSMContext):
    action = callback.data.split(":", 1)[1]
    lang = callback.from_user.language_code or "ru"
    uid = callback.from_user.id

    if action == "✅ Да, удалить":
        conn = get_db()
        c = conn.cursor()
        c.execute("DELETE FROM profiles WHERE user_id=?", (uid,))
        conn.commit()
        conn.close()
        await callback.message.answer("✅ Профиль удалён." if lang == "ru" else "✅ Profile deleted.",
            reply_markup=main_menu_keyboard(lang))
    else:
        await callback.message.answer("Отменено." if lang == "ru" else "Cancelled.",
            reply_markup=profile_keyboard(lang))
    await state.clear()
    await callback.answer()


# 16. Действия с объявлениями
@dp.callback_query(F.data.startswith("ads_action:"))
async def ads_action_callback(callback: types.CallbackQuery, state: FSMContext):
    action = callback.data.split(":", 1)[1]
    lang = callback.from_user.language_code or "ru"
    uid = callback.from_user.id

    if action in ["➕ Создать объявление", "➕ Create ad"]:
        # Проверяем лимит
        profile = get_profile(uid)
        if not profile:
            await callback.message.answer(get_text(lang, "profile_not_found"))
            await callback.answer()
            return
        # TODO: проверка лимита VIP/FREE
        await state.set_state(Form.creating_ad)
        await callback.message.answer(
            "📝 Создание объявления (в разработке)..." if lang == "ru" else "📝 Creating ad (WIP)...",
            reply_markup=cancel_keyboard()
        )

    elif action in ["🗑 Удалить мои", "🗑 Delete mine"]:
        ads = get_active_ads(uid)
        if not ads:
            await callback.message.answer("Нет объявлений для удаления." if lang == "ru" else "No ads to delete.")
        else:
            keyboard = []
            for ad in ads[:10]:
                keyboard.append([types.InlineKeyboardButton(
                    text=f"{ad['game']} ({ad['platform']})",
                    callback_data=f"del_ad:{ad['id']}"
                )])
            keyboard.append([types.InlineKeyboardButton(text="↩️ Назад", callback_data="menu:Объявления")])
            await callback.message.answer(
                "Выбери объявление для удаления:" if lang == "ru" else "Select ad to delete:",
                reply_markup=types.InlineKeyboardMarkup(inline_keyboard=keyboard)
            )

    elif action in ["↩️ Назад", "↩️ Back"]:
        await callback.message.answer(get_text(lang, "menu"), reply_markup=main_menu_keyboard(lang))

    await callback.answer()


@dp.callback_query(F.data.startswith("del_ad:"))
async def delete_ad_callback(callback: types.CallbackQuery, state: FSMContext):
    ad_id = int(callback.data.split(":", 1)[1])
    lang = callback.from_user.language_code or "ru"
    deactivate_ad(ad_id)
    await callback.message.answer("✅ Объявление удалено." if lang == "ru" else "✅ Ad deleted.")
    await callback.answer()


# 17. VIP действия
@dp.callback_query(F.data.startswith("vip_action:"))
async def vip_action_callback(callback: types.CallbackQuery, state: FSMContext):
    action = callback.data.split(":", 1)[1]
    lang = callback.from_user.language_code or "ru"

    if action in ["💳 Купить VIP", "💳 Buy VIP"]:
        await callback.message.answer(
            "💳 **Оплата через Telegram Stars:**\n\n"
            "1 день — 9 ⭐\n"
            "7 дней — 19 ⭐\n"
            "30 дней — 34 ⭐\n"
            "90 дней — 59 ⭐\n\n"
            "Нажми на тариф для оплаты (требуется настройка платежей в @BotFather).",
            reply_markup=make_keyboard("vip_buy", "9⭐/1д", "19⭐/7д", "34⭐/30д", "59⭐/90д", "↩️ Назад")
        )

    elif action in ["↩️ Назад", "↩️ Back"]:
        await callback.message.answer(get_text(lang, "menu"), reply_markup=main_menu_keyboard(lang))

    await callback.answer()


# 18. Отмена (универсальная)
@dp.callback_query(F.data.startswith("cancel:"))
async def cancel_callback(callback: types.CallbackQuery, state: FSMContext):
    lang = callback.from_user.language_code or "ru"
    await state.clear()
    await callback.message.answer(
        get_text(lang, "menu"),
        reply_markup=main_menu_keyboard(lang)
    )
    await callback.answer()


# 19. Админ действия
@dp.callback_query(F.data.startswith("admin:"))
async def admin_callback(callback: types.CallbackQuery, state: FSMContext):
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return

    action = callback.data.split(":", 1)[1]
    if action == "💾 Бэкап":
        path = create_backup()
        if path:
            with open(path, "rb") as f:
                await bot.send_document(chat_id=callback.from_user.id, document=f, filename="teammates_backup.db")
        else:
            await callback.answer("❌ Бэкап не создан", show_alert=True)
    elif action == "📄 Инфо о БД":
        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = c.fetchall()
        conn.close()
        text = "📄 Информация о БД:\n"
        for t in tables:
            tname = t[0]
            c2 = sqlite3.connect(DB_PATH).cursor()
            c2.execute(f"SELECT COUNT(*) FROM {tname}")
            count = c2.fetchone()[0]
            c2.close()
            text += f"• {tname}: {count} записей\n"
        await callback.message.answer(text, reply_markup=make_keyboard("admin", "↩️ Назад"))
    elif action == "↩️ Назад":
        await callback.message.answer("🛠 Админ-панель:", reply_markup=make_keyboard("admin", "💾 Бэкап", "📄 Инфо о БД", "↩️ Назад"))
    await callback.answer()


# ── Запуск бота ────────────────────────────────────────────────────────────
async def main():
    # Удаляем webhook, если был
    await bot.delete_webhook(drop_pending_updates=True)
    # Запускаем поллинг
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())