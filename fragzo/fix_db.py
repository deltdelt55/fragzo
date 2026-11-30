import sqlite3, os

db_path = os.path.join('data', 'teammates.db')
conn = sqlite3.connect(db_path)
c = conn.cursor()

# Check current columns
c.execute('PRAGMA table_info(profiles)')
cols = [row[1] for row in c.fetchall()]
print('Current columns:', cols)

# Add games column if missing
if 'games' not in cols:
    print('Adding games column...')
    c.execute('ALTER TABLE profiles ADD COLUMN games TEXT DEFAULT "[]"')
    conn.commit()
    print('✅ games column added')
else:
    print('✅ games column already exists')

# Add other common columns
for col in ['rank', 'cs2_mode', 'microphone', 'language', 'time', 'about']:
    if col not in cols:
        print(f'Adding {col} column...')
        c.execute(f'ALTER TABLE profiles ADD COLUMN {col} TEXT DEFAULT ""')
conn.commit()

# Final check
c.execute('PRAGMA table_info(profiles)')
cols = [row[1] for row in c.fetchall()]
print('Final columns:', cols)

conn.close()
print('Done!')