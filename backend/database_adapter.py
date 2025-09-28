#!/usr/bin/env python3
"""
Database adapter that handles both SQLite and PostgreSQL based on configuration
"""
import json
import sqlite3
import threading
import logging
from contextlib import contextmanager
from typing import Dict, Any, Optional, List
from postgres_pool import SEOPostgreSQLDatabase

logger = logging.getLogger(__name__)

class DatabaseAdapter:
    """Database adapter that switches between SQLite and PostgreSQL based on configuration"""
    
    def __init__(self):
        self.config = self._load_config()
        self.db_type = self.config.get('type', 'sqlite')
        self._lock = threading.Lock()
        
        if self.db_type == 'postgresql':
            self.db = SEOPostgreSQLDatabase()
        else:
            self.db_path = self.config.get('database', 'seo_ai_database.db')
            logger.info(f"Using SQLite database: {self.db_path}")
    
    def _load_config(self) -> Dict[str, Any]:
        """Load database configuration"""
        try:
            with open('db_config.json', 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            return {'type': 'sqlite', 'database': 'seo_ai_database.db'}
    
    @contextmanager
    def get_connection(self):
        """Get database connection based on type"""
        if self.db_type == 'postgresql':
            with self.db.pool.get_connection() as conn:
                yield conn
        else:
            conn = sqlite3.connect(self.db_path)
            try:
                yield conn
            finally:
                conn.close()
    
    def test_connection(self) -> bool:
        """Test database connection"""
        try:
            if self.db_type == 'postgresql':
                return self.db.test_connection()
            else:
                with self.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("SELECT sqlite_version();")
                    version = cursor.fetchone()[0]
                    logger.info(f"Connected to SQLite: {version}")
                    return True
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
    
    def insert_keyword(self, keyword_data: Dict[str, Any]):
        """Insert or update keyword data"""
        if self.db_type == 'postgresql':
            return self.db.insert_keyword(keyword_data)
        else:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO keywords 
                    (keyword, volume, difficulty, cpc, trend, related_keywords, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    keyword_data['keyword'],
                    keyword_data.get('volume'),
                    keyword_data.get('difficulty'),
                    keyword_data.get('cpc'),
                    json.dumps(keyword_data.get('trend', [])),
                    json.dumps(keyword_data.get('related_keywords', [])),
                    keyword_data.get('updated_at', 'now')
                ))
                conn.commit()
    
    def get_keyword(self, keyword: str) -> Optional[Dict[str, Any]]:
        """Get keyword data"""
        if self.db_type == 'postgresql':
            return self.db.get_keyword(keyword)
        else:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT keyword, volume, difficulty, cpc, trend, related_keywords, created_at, updated_at
                    FROM keywords WHERE keyword = ?
                ''', (keyword,))
                row = cursor.fetchone()
                
                if row:
                    return {
                        'keyword': row[0],
                        'volume': row[1],
                        'difficulty': row[2],
                        'cpc': row[3],
                        'trend': json.loads(row[4]) if row[4] else [],
                        'related_keywords': json.loads(row[5]) if row[5] else [],
                        'created_at': row[6],
                        'updated_at': row[7]
                    }
                return None
    
    def get_keywords(self) -> List[tuple]:
        """Get all keywords"""
        if self.db_type == 'postgresql':
            return self.db.get_keywords()
        else:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, keyword, volume, difficulty, cpc, trend, related_keywords, created_at, updated_at
                    FROM keywords ORDER BY created_at DESC
                ''')
                return cursor.fetchall()
    
    def insert_competitor(self, competitor_data: Dict[str, Any]):
        """Insert competitor data"""
        if self.db_type == 'postgresql':
            return self.db.insert_competitor(competitor_data)
        else:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO competitors 
                    (domain, keywords, backlinks, traffic, updated_at)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    competitor_data['domain'],
                    json.dumps(competitor_data.get('keywords', [])),
                    competitor_data.get('backlinks', 0),
                    competitor_data.get('traffic', 0),
                    competitor_data.get('updated_at', 'now')
                ))
                conn.commit()
    
    def get_competitor(self, domain: str) -> Optional[Dict[str, Any]]:
        """Get competitor data"""
        if self.db_type == 'postgresql':
            return self.db.get_competitor(domain)
        else:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT domain, keywords, backlinks, traffic, created_at, updated_at
                    FROM competitors WHERE domain = ?
                ''', (domain,))
                row = cursor.fetchone()
                
                if row:
                    return {
                        'domain': row[0],
                        'keywords': json.loads(row[1]) if row[1] else [],
                        'backlinks': row[2],
                        'traffic': row[3],
                        'created_at': row[4],
                        'updated_at': row[5]
                    }
                return None
    
    def get_competitors(self) -> List[tuple]:
        """Get all competitors"""
        if self.db_type == 'postgresql':
            # PostgreSQL implementation would go here if it existed
            return []
        else:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, domain, keywords, backlinks, traffic, created_at, updated_at
                    FROM competitors ORDER BY created_at DESC
                ''')
                return cursor.fetchall()
    
    def insert_site_audit(self, audit_data: Dict[str, Any]):
        """Insert site audit data"""
        if self.db_type == 'postgresql':
            return self.db.insert_site_audit(audit_data)
        else:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO site_audits 
                    (url, crawled_pages, total_issues, errors, warnings, notices, health_score, issues, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    audit_data['url'],
                    audit_data.get('crawled_pages', 0),
                    audit_data.get('total_issues', 0),
                    audit_data.get('errors', 0),
                    audit_data.get('warnings', 0),
                    audit_data.get('notices', 0),
                    audit_data.get('health_score', 0),
                    json.dumps(audit_data.get('issues', [])),
                    audit_data.get('created_at', 'now')
                ))
                conn.commit()
                return cursor.lastrowid
    
    def close(self):
        """Close database connections"""
        if self.db_type == 'postgresql' and hasattr(self, 'db'):
            self.db.close()

# Global database instance
_db_instance = None
_db_lock = threading.Lock()

def get_database():
    """Get singleton database instance"""
    global _db_instance
    if _db_instance is None:
        with _db_lock:
            if _db_instance is None:
                _db_instance = DatabaseAdapter()
    return _db_instance

def close_database():
    """Close the global database instance"""
    global _db_instance
    if _db_instance:
        _db_instance.close()
        _db_instance = None