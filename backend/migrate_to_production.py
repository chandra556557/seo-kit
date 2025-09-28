#!/usr/bin/env python3
"""
Production Database Migration Script for SEO AI Application
This script handles database setup and migration for Ubuntu deployment
"""

import os
import sys
import sqlite3
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
import argparse

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    import psycopg2
    import psycopg2.extras
    POSTGRESQL_AVAILABLE = True
except ImportError:
    POSTGRESQL_AVAILABLE = False
    print("PostgreSQL driver not available. Install with: pip install psycopg2-binary")

try:
    import mysql.connector
    MYSQL_AVAILABLE = True
except ImportError:
    MYSQL_AVAILABLE = False
    print("MySQL driver not available. Install with: pip install mysql-connector-python")

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('migration.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DatabaseMigrator:
    """Handles database migration from SQLite to production databases"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.sqlite_dbs = [
            'seo_ai_database.db',
            'seo_data.db',
            'social_media.db'
        ]
        
    def migrate_to_postgresql(self):
        """Migrate SQLite databases to PostgreSQL"""
        if not POSTGRESQL_AVAILABLE:
            raise Exception("PostgreSQL driver not available")
            
        logger.info("Starting migration to PostgreSQL...")
        
        # Connect to PostgreSQL
        pg_conn = psycopg2.connect(
            host=self.config['host'],
            port=self.config['port'],
            database=self.config['database'],
            user=self.config['user'],
            password=self.config['password']
        )
        pg_conn.autocommit = True
        pg_cursor = pg_conn.cursor()
        
        for sqlite_db in self.sqlite_dbs:
            if os.path.exists(sqlite_db):
                logger.info(f"Migrating {sqlite_db} to PostgreSQL...")
                self._migrate_sqlite_to_postgresql(sqlite_db, pg_cursor)
            else:
                logger.warning(f"SQLite database {sqlite_db} not found, skipping...")
        
        pg_conn.close()
        logger.info("PostgreSQL migration completed successfully!")
        
    def migrate_to_mysql(self):
        """Migrate SQLite databases to MySQL"""
        if not MYSQL_AVAILABLE:
            raise Exception("MySQL driver not available")
            
        logger.info("Starting migration to MySQL...")
        
        # Connect to MySQL
        mysql_conn = mysql.connector.connect(
            host=self.config['host'],
            port=self.config['port'],
            database=self.config['database'],
            user=self.config['user'],
            password=self.config['password']
        )
        mysql_cursor = mysql_conn.cursor()
        
        for sqlite_db in self.sqlite_dbs:
            if os.path.exists(sqlite_db):
                logger.info(f"Migrating {sqlite_db} to MySQL...")
                self._migrate_sqlite_to_mysql(sqlite_db, mysql_cursor)
            else:
                logger.warning(f"SQLite database {sqlite_db} not found, skipping...")
        
        mysql_conn.commit()
        mysql_conn.close()
        logger.info("MySQL migration completed successfully!")
        
    def _migrate_sqlite_to_postgresql(self, sqlite_db: str, pg_cursor):
        """Migrate a single SQLite database to PostgreSQL"""
        sqlite_conn = sqlite3.connect(sqlite_db)
        sqlite_conn.row_factory = sqlite3.Row
        sqlite_cursor = sqlite_conn.cursor()
        
        # Get all tables
        sqlite_cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = sqlite_cursor.fetchall()
        
        for table in tables:
            table_name = table[0]
            if table_name == 'sqlite_sequence':
                continue
                
            logger.info(f"Migrating table: {table_name}")
            
            # Get table schema
            sqlite_cursor.execute(f"PRAGMA table_info({table_name})")
            columns = sqlite_cursor.fetchall()
            
            # Create PostgreSQL table
            self._create_postgresql_table(pg_cursor, table_name, columns)
            
            # Migrate data
            sqlite_cursor.execute(f"SELECT * FROM {table_name}")
            rows = sqlite_cursor.fetchall()
            
            if rows:
                self._insert_postgresql_data(pg_cursor, table_name, columns, rows)
        
        sqlite_conn.close()
        
    def _migrate_sqlite_to_mysql(self, sqlite_db: str, mysql_cursor):
        """Migrate a single SQLite database to MySQL"""
        sqlite_conn = sqlite3.connect(sqlite_db)
        sqlite_conn.row_factory = sqlite3.Row
        sqlite_cursor = sqlite_conn.cursor()
        
        # Get all tables
        sqlite_cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = sqlite_cursor.fetchall()
        
        for table in tables:
            table_name = table[0]
            if table_name == 'sqlite_sequence':
                continue
                
            logger.info(f"Migrating table: {table_name}")
            
            # Get table schema
            sqlite_cursor.execute(f"PRAGMA table_info({table_name})")
            columns = sqlite_cursor.fetchall()
            
            # Create MySQL table
            self._create_mysql_table(mysql_cursor, table_name, columns)
            
            # Migrate data
            sqlite_cursor.execute(f"SELECT * FROM {table_name}")
            rows = sqlite_cursor.fetchall()
            
            if rows:
                self._insert_mysql_data(mysql_cursor, table_name, columns, rows)
        
        sqlite_conn.close()
        
    def _create_postgresql_table(self, cursor, table_name: str, columns):
        """Create PostgreSQL table with proper column types"""
        column_defs = []
        
        for col in columns:
            col_name = col[1]
            col_type = col[2].upper()
            not_null = col[3]
            default_val = col[4]
            is_pk = col[5]
            
            # Map SQLite types to PostgreSQL types
            if col_type in ['INTEGER', 'INT']:
                pg_type = 'SERIAL' if is_pk else 'INTEGER'
            elif col_type in ['REAL', 'FLOAT', 'DOUBLE']:
                pg_type = 'REAL'
            elif col_type in ['TEXT', 'VARCHAR']:
                pg_type = 'TEXT'
            elif col_type == 'BLOB':
                pg_type = 'BYTEA'
            elif col_type == 'DATETIME':
                pg_type = 'TIMESTAMP'
            else:
                pg_type = 'TEXT'
            
            col_def = f'"{col_name}" {pg_type}'
            
            if is_pk:
                col_def += ' PRIMARY KEY'
            elif not_null:
                col_def += ' NOT NULL'
                
            if default_val and not is_pk:
                col_def += f" DEFAULT '{default_val}'"
                
            column_defs.append(col_def)
        
        create_sql = f'CREATE TABLE IF NOT EXISTS "{table_name}" ({", ".join(column_defs)})'
        cursor.execute(create_sql)
        
    def _create_mysql_table(self, cursor, table_name: str, columns):
        """Create MySQL table with proper column types"""
        column_defs = []
        
        for col in columns:
            col_name = col[1]
            col_type = col[2].upper()
            not_null = col[3]
            default_val = col[4]
            is_pk = col[5]
            
            # Map SQLite types to MySQL types
            if col_type in ['INTEGER', 'INT']:
                mysql_type = 'INT AUTO_INCREMENT' if is_pk else 'INT'
            elif col_type in ['REAL', 'FLOAT', 'DOUBLE']:
                mysql_type = 'FLOAT'
            elif col_type in ['TEXT', 'VARCHAR']:
                mysql_type = 'TEXT'
            elif col_type == 'BLOB':
                mysql_type = 'BLOB'
            elif col_type == 'DATETIME':
                mysql_type = 'DATETIME'
            else:
                mysql_type = 'TEXT'
            
            col_def = f'`{col_name}` {mysql_type}'
            
            if is_pk:
                col_def += ' PRIMARY KEY'
            elif not_null:
                col_def += ' NOT NULL'
                
            if default_val and not is_pk:
                col_def += f" DEFAULT '{default_val}'"
                
            column_defs.append(col_def)
        
        create_sql = f'CREATE TABLE IF NOT EXISTS `{table_name}` ({", ".join(column_defs)})'
        cursor.execute(create_sql)
        
    def _insert_postgresql_data(self, cursor, table_name: str, columns, rows):
        """Insert data into PostgreSQL table"""
        col_names = [col[1] for col in columns]
        placeholders = ', '.join(['%s'] * len(col_names))
        
        insert_sql = f'INSERT INTO "{table_name}" ({", ".join([f\'"{col}"\' for col in col_names])}) VALUES ({placeholders})'
        
        data = []
        for row in rows:
            row_data = []
            for i, value in enumerate(row):
                # Handle JSON data
                if isinstance(value, str) and (value.startswith('{') or value.startswith('[')):
                    try:
                        json.loads(value)  # Validate JSON
                        row_data.append(value)
                    except:
                        row_data.append(value)
                else:
                    row_data.append(value)
            data.append(tuple(row_data))
        
        cursor.executemany(insert_sql, data)
        
    def _insert_mysql_data(self, cursor, table_name: str, columns, rows):
        """Insert data into MySQL table"""
        col_names = [col[1] for col in columns]
        placeholders = ', '.join(['%s'] * len(col_names))
        
        insert_sql = f'INSERT INTO `{table_name}` ({", ".join([f"`{col}`" for col in col_names])}) VALUES ({placeholders})'
        
        data = []
        for row in rows:
            row_data = []
            for value in row:
                # Handle JSON data
                if isinstance(value, str) and (value.startswith('{') or value.startswith('[')):
                    try:
                        json.loads(value)  # Validate JSON
                        row_data.append(value)
                    except:
                        row_data.append(value)
                else:
                    row_data.append(value)
            data.append(tuple(row_data))
        
        cursor.executemany(insert_sql, data)
        
    def backup_sqlite_databases(self, backup_dir: str = 'backup'):
        """Create backup of SQLite databases before migration"""
        if not os.path.exists(backup_dir):
            os.makedirs(backup_dir)
            
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        for sqlite_db in self.sqlite_dbs:
            if os.path.exists(sqlite_db):
                backup_name = f"{backup_dir}/{sqlite_db}_{timestamp}.backup"
                os.system(f"cp {sqlite_db} {backup_name}")
                logger.info(f"Backed up {sqlite_db} to {backup_name}")

def load_config(config_file: str) -> Dict[str, Any]:
    """Load database configuration from file"""
    if os.path.exists(config_file):
        with open(config_file, 'r') as f:
            return json.load(f)
    else:
        # Default configuration
        return {
            'type': 'postgresql',
            'host': 'localhost',
            'port': 5432,
            'database': 'seo_ai_db',
            'user': 'seo_ai_user',
            'password': 'your_password_here'
        }

def main():
    parser = argparse.ArgumentParser(description='Migrate SEO AI databases to production')
    parser.add_argument('--config', default='db_config.json', help='Database configuration file')
    parser.add_argument('--backup', action='store_true', help='Create backup before migration')
    parser.add_argument('--db-type', choices=['postgresql', 'mysql'], default='postgresql', help='Target database type')
    
    args = parser.parse_args()
    
    # Load configuration
    config = load_config(args.config)
    config['type'] = args.db_type
    
    # Initialize migrator
    migrator = DatabaseMigrator(config)
    
    try:
        # Create backup if requested
        if args.backup:
            logger.info("Creating backup of SQLite databases...")
            migrator.backup_sqlite_databases()
        
        # Perform migration
        if config['type'] == 'postgresql':
            migrator.migrate_to_postgresql()
        elif config['type'] == 'mysql':
            migrator.migrate_to_mysql()
        else:
            raise ValueError(f"Unsupported database type: {config['type']}")
            
        logger.info("Migration completed successfully!")
        
    except Exception as e:
        logger.error(f"Migration failed: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()