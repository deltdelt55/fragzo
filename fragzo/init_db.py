import sqlite3
import os

# Remove old database
db_path = r'C:\Users\User\OneDrive\Desktop\claude\fragzo\data\teammates.db'
if os.path.exists(db_path):
    os.remove(db_path)
    print('Old database removed')

# Initialize new database
conn = sqlite3.connect(db_path)
c = conn.cursor()

# Таблица профилей - новая схема
c.execute('''
    CREATE TABLE IF NOT EXISTS profiles (
        user_id INTEGER PRIMARY KEY,
        username TEXT,
        full_name TEXT,
        gender INTEGER DEFAULT 0,
        age INTEGER DEFAULT 0,
        skill_level TEXT DEFAULT '',
        micro INTEGER DEFAULT 0,
        language TEXT DEFAULT 'ru',
        about TEXT DEFAULT '',
        platform TEXT DEFAULT 'pc',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        cs2_mode TEXT DEFAULT ''
    )
''')

# Таблица лайков
c.execute('''
    CREATE TABLE IF NOT EXISTS likes (
        user_id INTEGER,
        liked_user_id INTEGER,
        PRIMARY KEY (user_id, liked_user_id)
    )
''')

# Таблица объявлений
c.execute('''
    CREATE TABLE IF NOT EXISTS ads (
        ad_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        game TEXT DEFAULT '',
        platform TEXT DEFAULT '',
        rank TEXT DEFAULT '',
        about TEXT DEFAULT '',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
''')

conn.commit()
conn.close()

# Verify
conn = sqlite3.connect(db_path)
c = conn.cursor()
c.execute("SELECT name FROM sqlite_master WHERE type='table'")
print('Tables:', c.fetchall())
c.execute('PRAGMA table_info(profiles)')
print('Profiles cols:', c.fetchall())
c.execute('PRAGMA table_info(likes)')
print('Likes cols:', c.fetchall())
c.execute('PRAGMA table_info(ads)')
print('Ads cols:', c.fetchall())
conn.close()
print('Database initialized successfully!')