#!/usr/bin/env python3
"""
Script to examine the structure of SQLite databases
"""
import sqlite3
import os

def examine_database(db_path):
    """Examine the structure of a SQLite database"""
    if not os.path.exists(db_path):
        print(f"Database {db_path} does not exist")
        return
    
    print(f"\n=== Database: {db_path} ===")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        if not tables:
            print("No tables found")
            conn.close()
            return
        
        print(f"Found {len(tables)} tables:")
        
        for table in tables:
            table_name = table[0]
            print(f"\n--- Table: {table_name} ---")
            
            # Get table schema
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()
            
            print("Columns:")
            for col in columns:
                cid, name, data_type, not_null, default_value, pk = col
                nullable = "NOT NULL" if not_null else "NULL"
                primary_key = "PRIMARY KEY" if pk else ""
                default = f"DEFAULT {default_value}" if default_value else ""
                print(f"  {name} {data_type} {nullable} {default} {primary_key}".strip())
            
            # Get row count
            cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
            count = cursor.fetchone()[0]
            print(f"Row count: {count}")
        
        conn.close()
        
    except sqlite3.Error as e:
        print(f"Error examining database {db_path}: {e}")

def main():
    """Main function to examine all databases"""
    databases = [
        'seo_ai_database.db',
        'seo_data.db', 
        'social_media.db',
        'seo_ai.db'
    ]
    
    for db in databases:
        examine_database(db)

if __name__ == "__main__":
    main()