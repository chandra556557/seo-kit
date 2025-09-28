import sqlite3
import json

# Connect to the correct database that the app uses
conn = sqlite3.connect('seo_data.db')
cursor = conn.cursor()

print("Fixing keywords table schema in seo_data.db...")

# Drop the existing keywords table
cursor.execute('DROP TABLE IF EXISTS keywords')

# Recreate the keywords table with the correct schema
cursor.execute('''
    CREATE TABLE keywords (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        keyword TEXT NOT NULL UNIQUE,
        volume INTEGER DEFAULT 0,
        difficulty INTEGER DEFAULT 0,
        cpc REAL DEFAULT 0.0,
        trend TEXT DEFAULT '[]',
        related_keywords TEXT DEFAULT '[]',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
''')

# Commit the changes
conn.commit()

# Verify the table was created correctly
cursor.execute('PRAGMA table_info(keywords)')
columns = cursor.fetchall()
print("\nNew keywords table schema in seo_data.db:")
for col in columns:
    print(f"  {col[1]} {col[2]} (nullable: {not col[3]})")

print("\nKeywords table in seo_data.db has been fixed successfully!")

conn.close()