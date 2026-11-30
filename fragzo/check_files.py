"""
Fragzo Bot — минимальный запуск.
Без FSM декораторов, просто проверка файлов и БД.
"""
import sys
import os

print("📁 Проверка файлов fragzo-bot...")

# Проверяем главные файлы
files = ["games.py", "config.py", "bot.py"]
for f in files:
    path = os.path.join("fragzo", f)
    if os.path.exists(path):
        size = os.path.getsize(path)
        print(f"  ✅ {f} — {size:,} байт")
    else:
        print(f"  ❌ {f} — НЕ НАЙДЕН")

# Проверяем БД
db_path = os.path.join("fragzo", "data", "teammates.db")
if os.path.exists(db_path):
    print(f"  ✅ База данных есть")
else:
    print(f"  ❌ База данных НЕТ — создайте data/teammates.db")

# Проверяем импорты
try:
    sys.path.insert(0, "fragzo")
    from games import search_game
    print(f"  ✅ games.py импортируется OK")
    r = search_game("cs2")
    print(f"    -> search_game('cs2') = {r['name'] if r else 'None'}")
    r = search_game("fortnite")
    print(f"    -> search_game('fortnite') = {r['name'] if r else 'None'}")
except Exception as e:
    print(f"  ❌ Ошибка импорта games.py: {e}")

try:
    sys.path.insert(0, "fragzo")
    from config import GENDER_CHOICES, AGE_MIN, AGE_MAX, get_text
    print(f"  ✅ config.py импортируется OK")
    print(f"    -> GENDER_CHOICES = {GENDER_CHOICES}")
    print(f"    -> AGE_MIN = {AGE_MIN}, AGE_MAX = {AGE_MAX}")
    print(f"    -> get_text('ru', 'start') = {get_text('ru', 'start')[:30]}...")
except Exception as e:
    print(f"  ❌ Ошибка импорта config.py: {e}")

print("\n🎯 Проверка завершена!")
print("Запускай полный бот командой: python bot.py (когда исправлен)")