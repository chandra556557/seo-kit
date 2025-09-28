#!/usr/bin/env python3

import sqlite3
import os

# Database path
db_path = 'seo_data.db'

def fix_competitors_table():
    """Add the missing updated_at column to the competitors table"""
    try:
        # Connect to database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("Checking competitors table schema...")
        
        # Check current schema
        cursor.execute("PRAGMA table_info(competitors)")
        columns = cursor.fetchall()
        column_names = [col[1] for col in columns]
        
        print(f"Current columns: {column_names}")
        
        # Check if updated_at column exists
        if 'updated_at' not in column_names:
            print("Adding missing updated_at column...")
            
            # Add the updated_at column with a constant default
            cursor.execute('''
                ALTER TABLE competitors 
                ADD COLUMN updated_at TIMESTAMP DEFAULT '2025-01-01 00:00:00'
            ''')
            
            # Update existing records to have updated_at = created_at
            cursor.execute('''
                UPDATE competitors 
                SET updated_at = created_at 
                WHERE updated_at IS NULL
            ''')
            
            conn.commit()
            print("✓ Successfully added updated_at column")
            
            # Verify the fix
            cursor.execute("PRAGMA table_info(competitors)")
            new_columns = cursor.fetchall()
            print(f"New schema ({len(new_columns)} columns):")
            for i, col in enumerate(new_columns):
                print(f"  {i}: {col[1]} ({col[2]})")
                
        else:
            print("✓ updated_at column already exists")
        
        conn.close()
        
    except Exception as e:
        print(f"Error fixing competitors table: {e}")

if __name__ == "__main__":
    print(f"Fixing competitors table in {db_path}...")
    fix_competitors_table()