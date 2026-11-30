import sqlite3

conn = sqlite3.connect('fragzo/data/teammates.db')
c = conn.cursor()

# Create likes table
c.execute('''
    CREATE TABLE IF NOT EXISTS likes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        liked_user_id INTEGER,
        created_at TEXT DEFAULT (datetime('now')),
        UNIQUE(user_id, liked_user_id)
    )
''')

# Add likes_count column to profiles if not exists
c.execute("PRAGMA table_info(profiles)")
cols = [row[1] for row in c.fetchall()]
print('Profiles columns:', cols)

if 'likes_count' not in cols:
    c.execute('ALTER TABLE profiles ADD COLUMN likes_count INTEGER DEFAULT 0')
    print('✅ Added likes_count column to profiles')
else:
    print('✅ likes_count column already exists')

# Verify
c.execute('SELECT name FROM sqlite_master WHERE type="table"')
tables = c.fetchall()
print('Tables:', tables)

conn.commit()
conn.close()
print('\n✅ Database updated successfully')