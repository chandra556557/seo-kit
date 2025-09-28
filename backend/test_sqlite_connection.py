#!/usr/bin/env python3
"""
Test SQLite database connection
"""
import sqlite3
import json
import os

def test_sqlite_connection():
    print("Testing SQLite database connection...")
    
    # Load config
    with open('db_config.json', 'r') as f:
        config = json.load(f)
    
    if config['type'] != 'sqlite':
        print(f"❌ Config type is {config['type']}, expected 'sqlite'")
        return False
    
    db_path = config['database']
    print(f"Database path: {db_path}")
    
    # Check if database file exists
    if os.path.exists(db_path):
        print(f"✅ Database file exists: {db_path}")
    else:
        print(f"⚠️ Database file does not exist, will be created: {db_path}")
    
    try:
        # Connect to SQLite database
        conn = sqlite3.connect(db_path)
        print("✅ SQLite connection successful!")
        
        # Test a simple query
        cursor = conn.cursor()
        cursor.execute("SELECT sqlite_version();")
        version = cursor.fetchone()[0]
        print(f"SQLite version: {version}")
        
        # Check if tables exist
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' 
            ORDER BY name;
        """)
        tables = cursor.fetchall()
        
        if tables:
            print(f"Found {len(tables)} tables in the database:")
            for table in tables[:10]:  # Show first 10 tables
                print(f"  - {table[0]}")
        else:
            print("No tables found in the database")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ SQLite connection failed: {e}")
        return False

if __name__ == "__main__":
    success = test_sqlite_connection()
    
    if success:
        print("\n🎉 SQLite connection test passed!")
    else:
        print("\n❌ SQLite connection test failed")