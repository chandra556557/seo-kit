#!/usr/bin/env python3
"""
Script to check what data exists in SQLite databases
"""
import sqlite3
import os

def check_database(db_path):
    """Check tables and data in a SQLite database"""
    if not os.path.exists(db_path):
        print(f"❌ Database {db_path} not found")
        return
    
    print(f"\n📊 Checking database: {db_path}")
    print("=" * 50)
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        if not tables:
            print("No tables found in database")
            return
        
        for (table_name,) in tables:
            print(f"\n📋 Table: {table_name}")
            
            # Get row count
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            print(f"   Rows: {count}")
            
            if count > 0:
                # Get column info
                cursor.execute(f"PRAGMA table_info({table_name})")
                columns = cursor.fetchall()
                print(f"   Columns: {[col[1] for col in columns]}")
                
                # Show sample data
                cursor.execute(f"SELECT * FROM {table_name} LIMIT 3")
                sample_rows = cursor.fetchall()
                if sample_rows:
                    print("   Sample data:")
                    for i, row in enumerate(sample_rows, 1):
                        print(f"     Row {i}: {row}")
        
        conn.close()
        
    except Exception as e:
        print(f"Error checking database: {e}")

def main():
    """Check all SQLite databases"""
    databases = [
        'seo_ai.db',
        'seo_ai_database.db', 
        'seo_data.db',
        'social_media.db',
        'keywords.db',
        'competitors.db',
        'content_optimization.db',
        'backlink_analysis.db',
        'keyword_performance.db'
    ]
    
    print("🔍 Checking SQLite databases for existing data...")
    
    for db in databases:
        check_database(db)
    
    print("\n✅ Database check completed!")

if __name__ == "__main__":
    main()