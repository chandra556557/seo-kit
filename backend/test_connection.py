#!/usr/bin/env python3
"""
Simple test script to debug PostgreSQL connection issues
"""
import psycopg
import json
import sys

def test_connection():
    """Test PostgreSQL connection with different configurations"""
    
    # Load config from file
    try:
        with open('db_config.json', 'r') as f:
            config = json.load(f)
        print(f"Loaded config: {config}")
    except Exception as e:
        print(f"Error loading config: {e}")
        return
    
    # Test configurations
    test_configs = [
        {
            'name': 'From config file',
            'host': config['host'],
            'port': config['port'],
            'dbname': config['database'],
            'user': config['user'],
            'password': config['password']
        },
        {
            'name': '127.0.0.1 instead of localhost',
            'host': '127.0.0.1',
            'port': config['port'],
            'dbname': config['database'],
            'user': config['user'],
            'password': config['password']
        },
        {
            'name': 'Connection string format',
            'conninfo': f"host={config['host']} port={config['port']} dbname={config['database']} user={config['user']} password={config['password']}"
        }
    ]
    
    for test_config in test_configs:
        print(f"\n--- Testing: {test_config['name']} ---")
        try:
            if 'conninfo' in test_config:
                conn = psycopg.connect(test_config['conninfo'])
            else:
                conn = psycopg.connect(**{k: v for k, v in test_config.items() if k != 'name'})
            
            print("✅ Connection successful!")
            
            # Test a simple query
            with conn.cursor() as cursor:
                cursor.execute("SELECT version();")
                version = cursor.fetchone()[0]
                print(f"PostgreSQL version: {version}")
            
            conn.close()
            print("✅ Connection closed successfully")
            return True
            
        except Exception as e:
            print(f"❌ Connection failed: {e}")
            print(f"Error type: {type(e).__name__}")
    
    return False

if __name__ == "__main__":
    print("Testing PostgreSQL connection...")
    success = test_connection()
    sys.exit(0 if success else 1)