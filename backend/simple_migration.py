#!/usr/bin/env python3
"""
Simplified migration script that uses Docker exec to bypass authentication issues
"""
import sqlite3
import subprocess
import json
import os
import tempfile
from typing import List, Dict, Any

class SimpleMigrator:
    def __init__(self):
        self.sqlite_databases = {
            'main': 'seo_ai.db',
            'data': 'seo_data.db',
            'social': 'social_media.db'
        }
        
    def get_sqlite_data(self, db_path: str, table_name: str) -> List[Dict[str, Any]]:
        """Get all data from a SQLite table"""
        if not os.path.exists(db_path):
            print(f"SQLite database {db_path} not found, skipping...")
            return []
            
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            cursor.execute(f"SELECT * FROM {table_name}")
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except sqlite3.OperationalError as e:
            print(f"Error reading from {table_name}: {e}")
            return []
        finally:
            conn.close()
    
    def execute_postgres_command(self, sql_command: str) -> bool:
        """Execute a SQL command in PostgreSQL using docker exec"""
        try:
            cmd = [
                'docker', 'exec', 'seo_ai_postgres',
                'psql', '-U', 'seo_ai_user', '-d', 'seo_ai_db',
                '-c', sql_command
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return True
        except subprocess.CalledProcessError as e:
            print(f"PostgreSQL command failed: {e}")
            print(f"stdout: {e.stdout}")
            print(f"stderr: {e.stderr}")
            return False
    
    def migrate_table_data(self, table_name: str, data: List[Dict[str, Any]]) -> bool:
        """Migrate data to PostgreSQL table"""
        if not data:
            print(f"No data to migrate for table {table_name}")
            return True
            
        print(f"Migrating {len(data)} rows to {table_name}...")
        
        # Clear existing data
        if not self.execute_postgres_command(f"DELETE FROM {table_name};"):
            return False
        
        # Insert data in batches
        batch_size = 100
        for i in range(0, len(data), batch_size):
            batch = data[i:i + batch_size]
            
            # Create INSERT statements
            for row in batch:
                columns = list(row.keys())
                values = []
                
                for value in row.values():
                    if value is None:
                        values.append('NULL')
                    elif isinstance(value, str):
                        # Escape single quotes
                        escaped_value = value.replace("'", "''")
                        values.append(f"'{escaped_value}'")
                    else:
                        values.append(str(value))
                
                columns_str = ', '.join(columns)
                values_str = ', '.join(values)
                
                insert_sql = f"INSERT INTO {table_name} ({columns_str}) VALUES ({values_str});"
                
                if not self.execute_postgres_command(insert_sql):
                    print(f"Failed to insert row into {table_name}")
                    return False
        
        # Reset sequence if there's an id column
        if any('id' in str(col).lower() for col in data[0].keys() if data):
            sequence_name = f"{table_name}_id_seq"
            reset_sql = f"SELECT setval('{sequence_name}', COALESCE((SELECT MAX(id) FROM {table_name}), 1));"
            self.execute_postgres_command(reset_sql)
        
        print(f"Successfully migrated {len(data)} rows to {table_name}")
        return True
    
    def migrate_all_data(self):
        """Migrate all data from SQLite to PostgreSQL"""
        print("Starting simplified migration...")
        
        # Define table mappings based on actual data
        table_mappings = {
            'main': ['competitors', 'backlink_analysis', 'content_optimization', 'keyword_performance', 'keywords'],
            'data': ['competitors', 'backlink_analysis', 'content_optimization', 'keyword_performance', 'keywords'],
            'social': ['social_media_accounts', 'social_media_posts', 'social_media_metrics', 'social_media_campaigns']
        }
        
        total_migrated = 0
        
        for db_name, tables in table_mappings.items():
            db_path = self.sqlite_databases.get(db_name)
            if not db_path:
                continue
                
            for table_name in tables:
                print(f"\n--- Migrating {table_name} from {db_path} ---")
                
                # Get data from SQLite
                data = self.get_sqlite_data(db_path, table_name)
                
                if data:
                    # Migrate to PostgreSQL
                    if self.migrate_table_data(table_name, data):
                        total_migrated += len(data)
                    else:
                        print(f"Failed to migrate {table_name}")
                        return False
        
        print(f"\n✅ Migration completed! Total rows migrated: {total_migrated}")
        return True

def main():
    """Main migration function"""
    migrator = SimpleMigrator()
    
    # Check if PostgreSQL container is running
    try:
        result = subprocess.run(['docker', 'ps', '--filter', 'name=seo_ai_postgres', '--format', '{{.Names}}'], 
                              capture_output=True, text=True, check=True)
        if 'seo_ai_postgres' not in result.stdout:
            print("❌ PostgreSQL container is not running. Please start it first.")
            return False
    except subprocess.CalledProcessError:
        print("❌ Docker is not available or PostgreSQL container is not running.")
        return False
    
    # Run migration
    success = migrator.migrate_all_data()
    
    if success:
        print("\n🎉 Migration completed successfully!")
        return True
    else:
        print("\n❌ Migration failed!")
        return False

if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)