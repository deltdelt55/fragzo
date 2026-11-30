"""
Автоматические бэкапы бота Fragzo.
Регулярное копирование SQLite базы с ротацией старых бэкапов.
"""

import os
import shutil
import logging
from datetime import datetime
from pathlib import Path

from config import DB_PATH, BACKUP_DIR, MAX_BACKUPS, DATA_DIR

logger = logging.getLogger(__name__)


def ensure_directories():
    """Создаёт необходимые директории."""
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(BACKUP_DIR, exist_ok=True)


def create_backup() -> Optional[str]:
    """
    Создаёт бэкап базы данных.
    Возвращает путь к бэкапу или None при ошибке.
    """
    try:
        ensure_directories()

        if not os.path.exists(DB_PATH):
            logger.warning("Database file does not exist, skipping backup")
            return None

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = os.path.join(BACKUP_DIR, f"teammates_{timestamp}.db")

        shutil.copy2(DB_PATH, backup_path)
        logger.info(f"Backup created: {backup_path}")

        # Ротация: удаляем старые бэкапы
        _rotate_backups()

        return backup_path

    except Exception as e:
        logger.error(f"Backup creation failed: {e}")
        return None


def _rotate_backups():
    """Удаляет старые бэкапы, оставляя только MAX_BACKUPS."""
    try:
        backups = sorted(
            [f for f in os.listdir(BACKUP_DIR) if f.endswith('.db')],
            reverse=True
        )

        # Удаляем старые, оставляем MAX_BACKUPS последних
        for old_backup in backups[MAX_BACKUPS:]:
            old_path = os.path.join(BACKUP_DIR, old_backup)
            os.remove(old_path)
            logger.info(f"Old backup removed: {old_path}")

    except Exception as e:
        logger.error(f"Backup rotation failed: {e}")


def restore_backup(backup_filename: str) -> bool:
    """
    Восстанавливает базу из бэкапа.
    backup_filename — имя файла в BACKUP_DIR.
    """
    try:
        backup_path = os.path.join(BACKUP_DIR, backup_filename)
        if not os.path.exists(backup_path):
            logger.error(f"Backup file not found: {backup_path}")
            return False

        shutil.copy2(backup_path, DB_PATH)
        logger.info(f"Database restored from: {backup_path}")
        return True

    except Exception as e:
        logger.error(f"Restore failed: {e}")
        return False


def list_backups() -> list[str]:
    """Возвращает список доступных бэкапов."""
    try:
        ensure_directories()
        backups = [f for f in os.listdir(BACKUP_DIR) if f.endswith('.db')]
        return sorted(backups, reverse=True)
    except Exception as e:
        logger.error(f"List backups failed: {e}")
        return []


# Импортируем Optional для type hints
from typing import Optional