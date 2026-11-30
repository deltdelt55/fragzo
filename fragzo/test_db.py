import sqlite3, os
db_path = os.path.join('data', 'teammates.db')
conn = sqlite3.connect(db_path)
c = conn.cursor()

# Check tables
c.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = c.fetchall()
print('Tables:', tables)

# Check profiles schema
c.execute('PRAGMA table_info(profiles)')
cols = c.fetchall()
print('Profiles columns:', [c[1] for c in cols])

# Check cs2_mode
c.execute('SELECT cs2_mode FROM profiles LIMIT 1')
row = c.fetchone()
print('Sample cs2_mode:', row)

# Check users
c.execute('SELECT count(*) FROM users')
print('Users count:', c.fetchone()[0])

# Check ads
c.execute('SELECT count(*) FROM ads')
print('Ads count:', c.fetchone()[0])

conn.close()