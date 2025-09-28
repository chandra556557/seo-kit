import psycopg2
import os

# Test with environment variable
os.environ['PGPASSWORD'] = 'seo_ai_secure_password_2024'

print("Testing simple PostgreSQL connection...")

try:
    # Simple connection test
    conn = psycopg2.connect(
        host='localhost',
        port=5432,
        database='seo_ai_db',
        user='seo_ai_user',
        password='seo_ai_secure_password_2024'
    )
    
    cursor = conn.cursor()
    cursor.execute("SELECT current_user, version();")
    result = cursor.fetchone()
    
    print(f"✅ Connection successful!")
    print(f"Current user: {result[0]}")
    print(f"PostgreSQL version: {result[1]}")
    
    cursor.close()
    conn.close()
    
except Exception as e:
    print(f"❌ Connection failed: {e}")
    print(f"Error type: {type(e).__name__}")
    
    # Try with explicit connection parameters
    try:
        print("\nTrying with explicit parameters...")
        conn = psycopg2.connect(
            "host=localhost port=5432 dbname=seo_ai_db user=seo_ai_user password=seo_ai_secure_password_2024"
        )
        cursor = conn.cursor()
        cursor.execute("SELECT current_user;")
        result = cursor.fetchone()
        print(f"✅ Second attempt successful! User: {result[0]}")
        cursor.close()
        conn.close()
    except Exception as e2:
        print(f"❌ Second attempt also failed: {e2}")