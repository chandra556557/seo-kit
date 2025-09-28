import sqlite3
import json

# Connect to the database
conn = sqlite3.connect('seo_ai_database.db')
cursor = conn.cursor()

# Check if there's any data in keywords table
cursor.execute('SELECT COUNT(*) FROM keywords')
count = cursor.fetchone()[0]
print(f"Number of rows in keywords table: {count}")

if count > 0:
    # Get a sample row to see the actual structure
    cursor.execute('SELECT * FROM keywords LIMIT 1')
    sample = cursor.fetchone()
    print(f"Sample row: {sample}")
    print(f"Number of columns in sample: {len(sample) if sample else 0}")
    
    # Get column info
    cursor.execute('PRAGMA table_info(keywords)')
    columns = cursor.fetchall()
    print(f"Column info: {columns}")
    print(f"Expected columns: {len(columns)}")

conn.close()