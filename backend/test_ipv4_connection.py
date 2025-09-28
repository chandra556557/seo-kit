#!/usr/bin/env python3
"""
Test PostgreSQL connection specifically to IPv4 localhost with trust authentication
"""
import psycopg2

def test_ipv4_connection():
    print("Testing PostgreSQL connection to IPv4 localhost (127.0.0.1)...")
    
    try:
        conn = psycopg2.connect(
            host='127.0.0.1',  # Explicitly use IPv4
            port=5432,
            database='seo_ai_db',
            user='seo_ai_user'
            # No password for trust authentication
        )
        print("✅ Connection successful to IPv4 localhost!")
        
        # Test a simple query
        cursor = conn.cursor()
        cursor.execute("SELECT current_user, current_database(), version();")
        result = cursor.fetchone()
        print(f"Connected as: {result[0]} to database: {result[1]}")
        print(f"PostgreSQL version: {result[2]}")
        
        # Test table existence
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            ORDER BY table_name;
        """)
        tables = cursor.fetchall()
        print(f"Found {len(tables)} tables in the database:")
        for table in tables[:5]:  # Show first 5 tables
            print(f"  - {table[0]}")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

def test_with_empty_password():
    print("\nTesting IPv4 with empty password...")
    
    try:
        conn = psycopg2.connect(
            host='127.0.0.1',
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
    success1 = test_ipv4_connection()
    success2 = test_with_empty_password()
    
    if success1 or success2:
        print("\n🎉 IPv4 connection worked!")
    else:
        print("\n❌ All IPv4 connection attempts failed")