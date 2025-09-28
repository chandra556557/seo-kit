import psycopg2
import json

# Load database configuration
with open('db_config.json', 'r') as f:
    config = json.load(f)

print("Testing PostgreSQL connection...")
print(f"Host: {config['host']}")
print(f"Port: {config['port']}")
print(f"Database: {config['database']}")
print(f"User: {config['user']}")
print(f"Password: {'*' * len(config['password'])}")
print()

# Test with different host configurations
hosts_to_test = [
    config['host'],  # localhost
    '127.0.0.1',     # IPv4 localhost
    '172.17.0.2'     # Container IP
]

for host in hosts_to_test:
    try:
        print(f"Trying host: {host}")
        connection_string = f"host={host} port={config['port']} dbname={config['database']} user={config['user']} password={config['password']}"
        print(f"Connection string: host={host} port={config['port']} dbname={config['database']} user={config['user']} password={'*' * len(config['password'])}")
        
        conn = psycopg2.connect(connection_string)
        cursor = conn.cursor()
        
        # Test the connection
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        print(f"✅ Connection successful to {host}!")
        print(f"PostgreSQL version: {version[0]}")
        
        cursor.execute("SELECT current_user;")
        user = cursor.fetchone()
        print(f"Current user: {user[0]}")
        
        cursor.close()
        conn.close()
        print(f"✅ Connection test passed for {host}!")
        break
        
    except Exception as e:
        print(f"❌ Connection failed for {host}: {e}")
        print(f"Error type: {type(e).__name__}")
        print()
        continue
else:
    print("❌ All connection attempts failed!")