import sqlite3
import os

db_path = os.path.join("data", "teammates.db")
conn = sqlite3.connect(db_path)
c = conn.cursor()

# Проверяем есть ли колонка cs2_mode
c.execute("PRAGMA table_info(profiles)")
cols = [row[1] for row in c.fetchall()]

if "cs2_mode" not in cols:
    print("Добавляем колонку cs2_mode...")
    c.execute("ALTER TABLE profiles ADD COLUMN cs2_mode TEXT DEFAULT ''")
    conn.commit()
    print("✅ Колонка cs2_mode добавлена")
else:
    print("✅ Колонка cs2_mode уже существует")

conn.close()