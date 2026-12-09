
import sqlite3
from coinnest.config import DATABASE_PATH

conn = sqlite3.connect(DATABASE_PATH)

tables = conn.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    AND name NOT LIKE 'sqlite_%'
    ORDER BY name
""").fetchall()

print("\nCOINNEST DATABASE RECORD COUNTS")
print("-" * 35)

for (table_name,) in tables:
    count = conn.execute(
        f'SELECT COUNT(*) FROM "{table_name}"'
    ).fetchone()[0]

    print(f"{table_name}: {count}")

conn.close()
