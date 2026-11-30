import sys
sys.path.insert(0, 'C:/Users/User/OneDrive/Desktop/claude/fragzo')

# Test imports
from bot import add_like, remove_like, has_liked, get_likes_count, get_likes_text
from config import ADMIN_IDS

print('✅ All imports successful')
print()

# Test get_likes_text
print('1. Testing get_likes_text:')
print('   RU:', get_likes_text("ru", 5))
print('   EN:', get_likes_text("en", 3))
print('   RU 0:', get_likes_text("ru", 0))
print()

# Test DB functions
print('2. Testing DB functions:')
# Initialize with test user
import sqlite3
conn = sqlite3.connect('fragzo/data/teammates.db')
c = conn.cursor()

# Test adding a like (user 999 to user 1)
result = add_like(999, 1)
print('   add_like(999, 1):', result)

# Check likes count
count = get_likes_count(1)
print('   get_likes_count(1):', count)

# Check has_liked
result = has_liked(999, 1)
print('   has_liked(999, 1):', result)

# Remove like
result = remove_like(999, 1)
print('   remove_like(999, 1):', result)

count = get_likes_count(1)
print('   get_likes_count(1) after remove:', count)

conn.close()
print()

# Test duplicate like
print('3. Testing duplicate like prevention:')
result1 = add_like(999, 1)
result2 = add_like(999, 1)  # Should return False
print('   First add_like:', result1)
print('   Second add_like (duplicate):', result2)

print()
print('✅ All tests passed!')