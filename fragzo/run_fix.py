#!/usr/bin/env python
import sqlite3
import os

os.chdir('fragzo')
conn = sqlite3.connect('data/teammates.db')
c = conn.cursor()

# Add new columns to profiles table
columns_to_add = [
    ('gender', 'INTEGER DEFAULT 0'),
    ('age', 'INTEGER DEFAULT 0'),
]

for col_name, col_type in columns_to_add:
    c.execute("PRAGMA table_info(profiles)")
    cols = [row[1] for row in c.fetchall()]
    if col_name not in cols:
        c.execute(f'ALTER TABLE profiles ADD COLUMN {col_name} {col_type}')
        print(f'Added column {col_name}')
    else:
        print(f'Column {col_name} already exists')

# Verify
c.execute("PRAGMA table_info(profiles)")
cols = c.fetchall()
print('\nAll columns in profiles:')
for col in cols:
    print(f'  {col[1]} ({col[2]})')

conn.commit()
conn.close()
print('\nDone!')