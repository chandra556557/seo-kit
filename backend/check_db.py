import sqlite3

# Check database schema
conn = sqlite3.connect('seo_ai_database.db')
cursor = conn.cursor()

# List all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [row[0] for row in cursor.fetchall()]
print("Tables:", tables)

# Check if keywords table exists and its schema
if 'keywords' in tables:
    cursor.execute("PRAGMA table_info(keywords)")
    columns = cursor.fetchall()
    print("\nKeywords table schema:")
    for col in columns:
        print(f"  {col[1]} {col[2]} (nullable: {not col[3]})")
else:
    print("\nKeywords table does not exist")

conn.close()