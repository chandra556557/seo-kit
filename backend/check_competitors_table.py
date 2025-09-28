#!/usr/bin/env python3

import sqlite3
import os

# Database path
db_path = 'seo_data.db'

def check_competitors_table():
    """Check the competitors table schema and data"""
    try:
        # Connect to database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='competitors'")
        table_exists = cursor.fetchone()
        
        if table_exists:
            print("✓ Competitors table exists")
            
            # Get table schema
            cursor.execute("PRAGMA table_info(competitors)")
            columns = cursor.fetchall()
            
            print(f"\nTable schema ({len(columns)} columns):")
            for i, col in enumerate(columns):
                print(f"  {i}: {col[1]} ({col[2]})")
            
            # Check if there's any data
            cursor.execute("SELECT COUNT(*) FROM competitors")
            count = cursor.fetchone()[0]
            print(f"\nNumber of records: {count}")
            
            if count > 0:
                # Show sample data
                cursor.execute("SELECT * FROM competitors LIMIT 1")
                sample = cursor.fetchone()
                print(f"\nSample record ({len(sample) if sample else 0} fields):")
                if sample:
                    for i, value in enumerate(sample):
                        print(f"  {i}: {value}")
        else:
            print("✗ Competitors table does not exist")
            
            # List all tables
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            print(f"\nAvailable tables:")
            for table in tables:
                print(f"  - {table[0]}")
        
        conn.close()
        
    except Exception as e:
        print(f"Error checking competitors table: {e}")

if __name__ == "__main__":
    print(f"Checking competitors table in {db_path}...")
    check_competitors_table()