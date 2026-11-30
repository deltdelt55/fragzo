import sqlite3

conn = sqlite3.connect(r'data\teammates.db')
c = conn.cursor()

# Check all tables
c.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = c.fetchall()
print("Tables:", tables)

# Check profiles table schema
c.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='profiles'")
result = c.fetchone()
if result:
    print("\nProfiles table schema:")
    print(result[0])
else:
    print("\nNo profiles table found")

# Check what columns exist
c.execute("PRAGMA table_info(profiles)")
cols = c.fetchall()
print("\nProfiles columns:")
for col in cols:
    print(f"  {col}")

# Check likes table
c.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='likes'")
result = c.fetchone()
if result:
    print("\nLikes table schema:")
    print(result[0])
else:
    print("\nNo likes table found")

# Check ads table
c.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='ads'")
result = c.fetchone()
if result:
    print("\nAds table schema:")
    print(result[0])
else:
    print("\nNo ads table found")

conn.close()