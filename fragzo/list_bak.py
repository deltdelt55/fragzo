import sys
sys.path.insert(0, '.')
import backups
backs = backups.list_backups()
print("Available backups:")
for b in backs:
    print(f"  - {b}")
if not backs:
    print("  No backups found")