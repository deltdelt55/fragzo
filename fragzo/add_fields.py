import sqlite3

conn = sqlite3.connect('fragzo/data/teammates.db')
c = conn.cursor()

# Add new columns to profiles table
# пол (gender): 0=Male, 1=Female, 2=Other
# возраст (age): integer
# cs2_mode: already exists but we'll ensure it

columns_to_add = [
    ('gender', 'INTEGER DEFAULT 0'),
    ('age', 'INTEGER DEFAULT 0'),
]

for col_name, col_type in columns_to_add:
    c.execute("PRAGMA table_info(profiles)")
    cols = [row[1] for row in c.fetchall()]
    if col_name not in cols:
        c.execute(f'ALTER TABLE profiles ADD COLUMN {col_name} {col_type}')
        print(f'✅ Added column {col_name}')
    else:
        print(f'✅ Column {col_name} already exists')

# Verify all columns
c.execute("PRAGMA table_info(profiles)")
cols = c.fetchall()
print('\nAll columns in profiles:')
for col in cols:
    print(f'  {col[1]} ({col[2]})')

# Check if likes table exists
c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='likes'")
likes_table = c.fetchone()
if likes_table:
    print('\n✅ Likes table exists')
else:
    print('\n❌ Likes table missing - need to run add_likes.py')
    # Create it
    c.execute('''CREATE TABLE IF NOT EXISTS likes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        liked_user_id INTEGER,
        created_at TEXT DEFAULT (datetime('now')),
        UNIQUE(user_id, liked_user_id)
    )''')
    print('✅ Created likes table on the fly')

conn.commit()
conn.close()
print('\n✅ Database update complete')