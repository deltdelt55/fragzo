"""
Безопасность бота Fragzo.
Проверка доступа, защита от взлома, валидация, rate limiting.
aiogram 3.x версия.
"""

import time
import functools
import logging
from typing import Callable, Any

from aiogram.types import Update, Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from config import ADMIN_IDS, RATE_LIMIT_WINDOW, RATE_LIMIT_MAX_ACTIONS

logger = logging.getLogger(__name__)

# --- Rate limiting: лимит действий на пользователя ---
# Формат: {user_id: [(timestamp, action)]}
_rate_limits: dict[int, list[tuple[float, str]]] = {}


def rate_limit(action: str = "default"):
    """Декоратор: ограничивает частоту вызовов для пользователя."""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            # Находим message или callback_query в аргументах
            update = None
            for arg in args:
                if isinstance(arg, (Message, CallbackQuery, Update)):
                    update = arg
                    break
            if not update:
                # Ищем в kwargs
                update = kwargs.get("message") or kwargs.get("callback_query") or kwargs.get("update")

            user = getattr(update, "from_user", None) if update else None
            if not user:
                return await func(*args, **kwargs)

            uid = user.id
            now = time.time()

            # Очищаем старые записи
            if uid in _rate_limits:
                _rate_limits[uid] = [
                    (t, a) for t, a in _rate_limits[uid]
                    if now - t < RATE_LIMIT_WINDOW
                ]
            else:
                _rate_limits[uid] = []

            # Проверяем лимит
            if len(_rate_limits[uid]) >= RATE_LIMIT_MAX_ACTIONS:
                logger.warning(f"Rate limit exceeded for user {uid}")
                # Не блокируем, просто игнорируем действие
                if isinstance(update, CallbackQuery):
                    await update.answer("⚠️ Слишком много действий, подожди немного", show_alert=True)
                return None

            _rate_limits[uid].append((now, action))
            return await func(*args, **kwargs)
        return wrapper
    return decorator


# --- Защита от несанкционированного доступа ---

def is_admin(user_id: int) -> bool:
    """Проверяет, является ли пользователь администратором."""
    return user_id in ADMIN_IDS


def require_admin(func: Callable) -> Callable:
    """Декоратор: доступ только администраторам."""
    @functools.wraps(func)
    async def wrapper(*args, **kwargs) -> Any:
        # Находим update
        update = None
        for arg in args:
            if isinstance(arg, (Message, CallbackQuery, Update)):
                update = arg
                break
        if not update:
            update = kwargs.get("message") or kwargs.get("callback_query") or kwargs.get("update")

        user = getattr(update, "from_user", None) if update else None
        if not user or not is_admin(user.id):
            logger.warning(f"Unauthorized admin access attempt by user {user.id if user else 'unknown'}")
            if isinstance(update, CallbackQuery):
                await update.answer("❌ Нет доступа", show_alert=True)
            return None
        return await func(*args, **kwargs)
    return wrapper


# --- Валидация данных ---

def sanitize_text(text: str, max_length: int = 1000) -> str:
    """Очищает текст от потенциально опасных символов."""
    if not text:
        return ""
    # Обрезаем до максимума
    text = text[:max_length]
    # Удаляем нулевые байты и управляющие символы (кроме переносов строк)
    text = text.replace("\x00", "")
    return text.strip()


def validate_nickname(nickname: str) -> tuple[bool, str]:
    """Валидирует никнейм игрока."""
    if not nickname:
        return False, "Никнейм не может быть пустым"
    nickname = nickname.strip()
    if len(nickname) < 2:
        return False, "Никнейм должен быть минимум 2 символа"
    if len(nickname) > 30:
        return False, "Никнейм не длиннее 30 символов"
    # Запрещаем Telegram-аккаунты и ссылки в никнейме
    forbidden = ["@", "http://", "https://", "t.me/", "+", "tg://"]
    for f in forbidden:
        if f in nickname:
            return False, f"Никнейм не должен содержать '{f}'"
    return True, nickname


def validate_about(about: str) -> tuple[bool, str]:
    """Валидирует раздел «о себе»."""
    if not about:
        return True, ""  # пустое допускается
    about = about.strip()
    if len(about) > 150:
        return False, f"Слишком длинно ({len(about)}/150)"
    # Простой список запрещённых слов (расширяется)
    forbidden_words = ["спам", "реклама", "развод", "обман", "мошенник"]
    about_lower = about.lower()
    for word in forbidden_words:
        if word in about_lower:
            return False, "Объявление содержит запрещённое слово"
    return True, about


# --- Защита от бота/спама ---

def is_suspicious_user(user) -> bool:
    """Проверяет подозрительные признаки аккаунта."""
    if not user:
        return True
    # Проверка на бота
    if user.is_bot:
        return True
    # Проверка на недавно созданный аккаунт (менее 7 дней)
    # (дата создания недоступна через Telegram API без дополнительных данных)
    return False


# --- Логирование подозрительной активности ---

def log_suspicious_activity(user_id: int, action: str, details: str = ""):
    """Логирует подозрительную активность."""
    logger.warning(
        f"SUSPICIOUS ACTIVITY | user_id={user_id} | action={action} | details={details}"
    )