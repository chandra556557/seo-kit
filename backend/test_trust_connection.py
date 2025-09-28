#!/usr/bin/env python3
"""
Test PostgreSQL connection with trust authentication (no password)
"""
import psycopg2
import json

def test_trust_connection():
    print("Testing PostgreSQL connection with trust authentication...")
    
    # Load config
    with open('db_config.json', 'r') as f:
        config = json.load(f)
    
    # Try connection without password
    try:
        conn = psycopg2.connect(
            host='localhost',
            port=5432,
            database='seo_ai_db',
            user='seo_ai_user'
            # No password parameter
        )
        print("✅ Connection successful without password!")
        
        # Test a simple query
        cursor = conn.cursor()
        cursor.execute("SELECT current_user, current_database();")
        result = cursor.fetchone()
        print(f"Connected as: {result[0]} to database: {result[1]}")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

def test_with_empty_password():
    print("\nTesting with empty password...")
    
    try:
        conn = psycopg2.connect(
            host='localhost',
            port=5432,
            database='seo_ai_db',
            user='seo_ai_user',
            password=''  # Empty password
        )
        print("✅ Connection successful with empty password!")
        
        cursor = conn.cursor()
        cursor.execute("SELECT current_user, current_database();")
        result = cursor.fetchone()
        print(f"Connected as: {result[0]} to database: {result[1]}")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

if __name__ == "__main__":
    success1 = test_trust_connection()
    success2 = test_with_empty_password()
    
    if success1 or success2:
        print("\n🎉 At least one connection method worked!")
    else:
        print("\n❌ All connection attempts failed")