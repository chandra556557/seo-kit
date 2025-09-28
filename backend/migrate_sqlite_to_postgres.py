#!/usr/bin/env python3
"""
SQLite to PostgreSQL Migration Script for SEO AI Application
This script migrates all data from SQLite databases to PostgreSQL
"""

import sqlite3
import psycopg
import json
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
import os
# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('migration.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class SQLiteToPostgreSQLMigrator:
    """Migrates data from SQLite databases to PostgreSQL"""
    
    def __init__(self, postgres_config: Dict[str, Any]):
        self.postgres_config = postgres_config
        self.sqlite_databases = {
            'seo_ai_database.db': [
                'keyword_performance',
                'content_optimization', 
                'backlink_analysis',
                'technical_seo',
                'model_performance',
                'predictions',
                'model_versions'
            ],
            'seo_data.db': [
                'keywords',
                'competitors',
                'site_audits'
            ],
            'social_media.db': [
                'social_media_posts',
                'oauth_tokens',
                'oauth_states'
            ],
            'seo_ai.db': [
                'real_time_metrics',
                'model_performance_history',
                'learning_events'
            ]
        }
        
    def connect_postgres(self):
        """Create PostgreSQL connection"""
        try:
            conn = psycopg.connect(
                host=self.postgres_config['host'],
                port=self.postgres_config['port'],
                dbname=self.postgres_config['database'],
                user=self.postgres_config['user'],
                password=self.postgres_config['password']
            )
            conn.autocommit = False
            logger.info("Successfully connected to PostgreSQL")
            return conn
        except psycopg.Error as e:
            logger.error(f"Failed to connect to PostgreSQL: {e}")
            raise
    
    def connect_sqlite(self, db_path: str):
        """Create SQLite connection"""
        try:
            if not os.path.exists(db_path):
                logger.warning(f"SQLite database {db_path} does not exist, skipping...")
                return None
            
            conn = sqlite3.connect(db_path)
            conn.row_factory = sqlite3.Row
            return conn
        except sqlite3.Error as e:
            logger.error(f"Failed to connect to SQLite database {db_path}: {e}")
            raise
    
    def get_table_columns(self, pg_cursor, table_name: str) -> List[str]:
        """Get column names from PostgreSQL table"""
        pg_cursor.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = %s 
            ORDER BY ordinal_position
        """, (table_name,))
        
        columns = [row[0] for row in pg_cursor.fetchall()]
        # Remove 'id' column as it's auto-generated
        if 'id' in columns:
            columns.remove('id')
        return columns
    
    def convert_sqlite_row_to_postgres(self, row: sqlite3.Row, columns: List[str]) -> tuple:
        """Convert SQLite row to PostgreSQL compatible format"""
        values = []
        for col in columns:
            value = row[col] if col in row.keys() else None
            
            # Handle boolean conversion
            if isinstance(value, int) and col.endswith(('_optimization', '_friendly', 'is_active')):
                value = bool(value)
            
            # Handle JSON fields
            if col in ('related_keywords', 'top_keywords', 'metadata', 'metrics_json'):
                if value and isinstance(value, str):
                    try:
                        # Validate JSON
                        json.loads(value)
                    except json.JSONDecodeError:
                        value = None
            
            values.append(value)
        
        return tuple(values)
    
    def migrate_table(self, sqlite_conn: sqlite3.Connection, 
                     pg_conn: psycopg.Connection, 
                     table_name: str) -> Dict[str, Any]:
        """Migrate a single table from SQLite to PostgreSQL."""
        result = {
            'table': table_name,
            'success': False,
            'rows_migrated': 0,
            'error': None
        }
        
        try:
            # Get table columns from PostgreSQL
            pg_columns = self.get_table_columns(pg_conn.cursor(), table_name)
            if not pg_columns:
                result['error'] = f"Table {table_name} not found in PostgreSQL"
                return result
            
            # Get data from SQLite
            sqlite_cursor = sqlite_conn.cursor()
            sqlite_cursor.execute(f"SELECT * FROM {table_name}")
            rows = sqlite_cursor.fetchall()
            
            if not rows:
                logger.info(f"No data found in SQLite table {table_name}")
                result['success'] = True
                return result
            
            # Get column names from SQLite
            sqlite_columns = [description[0] for description in sqlite_cursor.description]
            
            # Prepare PostgreSQL insert statement
            placeholders = ', '.join(['%s'] * len(pg_columns))
            insert_sql = f"INSERT INTO {table_name} ({', '.join(pg_columns)}) VALUES ({placeholders})"
            
            # Convert and insert data in batches
            batch_size = 1000
            migrated_count = 0
            
            with pg_conn.cursor() as pg_cursor:
                for i in range(0, len(rows), batch_size):
                    batch_rows = rows[i:i + batch_size]
                    batch_data = []
                    
                    for row in batch_rows:
                        converted_row = self.convert_sqlite_row_to_postgres(row, pg_columns)
                        batch_data.append(converted_row)
                    
                    if batch_data:
                        try:
                            pg_cursor.executemany(insert_sql, batch_data)
                            migrated_count += len(batch_data)
                            logger.info(f"Migrated {migrated_count}/{len(rows)} rows for {table_name}")
                        except psycopg.Error as e:
                            logger.error(f"Failed to insert batch for {table_name}: {e}")
                            pg_conn.rollback()
                            result['error'] = str(e)
                            return result
                
                # Reset sequence if table has an id column
                try:
                    pg_cursor.execute(f"""
                        SELECT setval(pg_get_serial_sequence('{table_name}', 'id'), 
                                      COALESCE(MAX(id), 1)) 
                        FROM {table_name}
                    """)
                except psycopg.Error:
                    # Some tables might not have SERIAL id column
                    pass
                
                pg_conn.commit()
            
            result['success'] = True
            result['rows_migrated'] = migrated_count
            logger.info(f"Successfully migrated {migrated_count} rows for table {table_name}")
            
        except Exception as e:
            logger.error(f"Error migrating table {table_name}: {e}")
            result['error'] = str(e)
            pg_conn.rollback()
        
        return result
    
    def migrate_database(self, sqlite_db_path: str, tables: List[str]) -> Dict[str, int]:
        """Migrate all tables from a SQLite database"""
        logger.info(f"Starting migration of database: {sqlite_db_path}")
        
        sqlite_conn = self.connect_sqlite(sqlite_db_path)
        if not sqlite_conn:
            return {}
        
        pg_conn = self.connect_postgres()
        migration_results = {}
        
        try:
            for table in tables:
                try:
                    count = self.migrate_table(sqlite_conn, pg_conn, table)
                    migration_results[table] = count
                except Exception as e:
                    logger.error(f"Failed to migrate table {table}: {e}")
                    migration_results[table] = -1
                    continue
            
        finally:
            sqlite_conn.close()
            pg_conn.close()
        
        return migration_results
    
    def run_migration(self) -> Dict[str, Dict[str, int]]:
        """Run the complete migration process"""
        logger.info("Starting SQLite to PostgreSQL migration")
        
        total_results = {}
        
        for db_path, tables in self.sqlite_databases.items():
            logger.info(f"Processing database: {db_path}")
            results = self.migrate_database(db_path, tables)
            total_results[db_path] = results
        
        # Print summary
        logger.info("\n" + "="*50)
        logger.info("MIGRATION SUMMARY")
        logger.info("="*50)
        
        total_migrated = 0
        for db_path, results in total_results.items():
            logger.info(f"\nDatabase: {db_path}")
            for table, count in results.items():
                if count >= 0:
                    logger.info(f"  {table}: {count} rows migrated")
                    total_migrated += count
                else:
                    logger.info(f"  {table}: FAILED")
        
        logger.info(f"\nTotal rows migrated: {total_migrated}")
        logger.info("Migration completed!")
        
        return total_results

def main():
    """Main migration function"""
    logger.info("Starting SQLite to PostgreSQL migration")
    
    # Load PostgreSQL configuration from db_config.json
    try:
        with open('db_config.json', 'r') as f:
            config = json.load(f)
        
        postgres_config = {
            'host': config['host'],
            'port': config['port'],
            'database': config['database'],
            'user': config['user'],
            'password': config['password']
        }
    except FileNotFoundError:
        logger.error("db_config.json not found. Using default configuration.")
        # Fallback to hardcoded configuration
        postgres_config = {
            'host': 'localhost',
            'port': 5432,
            'database': 'seo_ai_db',
            'user': 'seo_ai_user',
            'password': 'seo_ai_secure_password_2024'
        }
    except Exception as e:
        logger.error(f"Error loading configuration: {e}")
        raise
    
    # Create migrator instance
    migrator = SQLiteToPostgreSQLMigrator(postgres_config)
    
    try:
        # Run migration
        results = migrator.run_migration()
        
        # Save results to file
        with open('migration_results.json', 'w') as f:
            json.dump(results, f, indent=2)
        
        logger.info("Migration results saved to migration_results.json")
        
    except Exception as e:
        logger.error(f"Migration failed: {e}")
        raise

if __name__ == "__main__":
    main()