"""
Платёжная система бота Fragzo.
Проверка чеков, защита от подмены, начисление VIP.
"""

import os
import hashlib
import logging
from datetime import datetime, timedelta
from typing import Optional

from config import VIP_PRICES, DATA_DIR

logger = logging.getLogger(__name__)

# --- Проверка чека от Telegram Stars ---
# Telegram отправляет чек в формате, который нужно проверять.
# Мы проверяем: сумма, описание, инициатора.

def verify_payment_receipt(receipt_data: dict, expected_user_id: int, expected_amount: int) -> bool:
    """
    Проверяет чек на оплату.
    Проверяет: сумма совпадает, оплата от ожидаемого пользователя.
    """
    try:
        # Telegram Stars чеки приходят через Telegram Bot API
        # Проверяем основные поля
        amount = receipt_data.get("amount")
        user_id = receipt_data.get("user", {}).get("id")
        description = receipt_data.get("description", "")

        if amount != expected_amount:
            logger.warning(f"Payment amount mismatch: expected {expected_amount}, got {amount}")
            return False

        if user_id != expected_user_id:
            logger.warning(f"Payment user mismatch: expected {expected_user_id}, got {user_id}")
            return False

        # Проверяем, что описание содержит ID пользователя ( protections against receipt reuse)
        if str(expected_user_id) not in description:
            logger.warning(f"Payment description does not contain user ID")
            return False

        logger.info(f"Payment verified: user={user_id}, amount={amount}")
        return True

    except Exception as e:
        logger.error(f"Payment verification error: {e}")
        return False


def calculate_vip_days(amount: int) -> int:
    """Возвращает количество дней VIP за указанную сумму (в звёздах)."""
    # Соответствие суммы дням (тарифы 9/19/34/59)
    mapping = {
        9: 1,
        19: 7,
        34: 30,
        59: 90,
    }
    return mapping.get(amount, 0)


def is_vip_expired(vip_until: Optional[datetime]) -> bool:
    """Проверяет, истёк ли VIP."""
    if not vip_until:
        return True
    return datetime.now() > vip_until


def get_vip_remaining_days(vip_until: Optional[datetime]) -> int:
    """Возвращает оставшиеся дни VIP."""
    if not vip_until:
        return 0
    delta = vip_until - datetime.now()
    return max(0, delta.days)


# --- Защита от дублирования оплаты ---
# Храним ID обработанных чеков, чтобы не начислить дважды
_processed_receipts: set[str] = set()


def is_receipt_processed(receipt_id: str) -> bool:
    """Проверяет, обрабатывался ли чек раньше."""
    return receipt_id in _processed_receipts


def mark_receipt_processed(receipt_id: str):
    """Отмечает чек как обработанный."""
    _processed_receipts.add(receipt_id)
    # Ограничиваем размер множества (удаляем старые)
    if len(_processed_receipts) > 1000:
        # Удаляем случайные старые элементы
        old = list(_processed_receipts)[:500]
        for r in old:
            _processed_receipts.discard(r)