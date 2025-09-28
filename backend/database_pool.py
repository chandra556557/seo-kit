import sqlite3
import json
import threading
import queue
from datetime import datetime
from contextlib import contextmanager
import time

class DatabaseConnectionPool:
    """Thread-safe SQLite connection pool for improved performance"""
    
    def __init__(self, db_path='seo_data.db', pool_size=10, max_overflow=20, timeout=30):
        self.db_path = db_path
        self.pool_size = pool_size
        self.max_overflow = max_overflow
        self.timeout = timeout
        self.pool = queue.Queue(maxsize=pool_size)
        self.overflow_connections = 0
        self.lock = threading.Lock()
        
        # Initialize the pool with connections
        for _ in range(pool_size):
            conn = self._create_connection()
            self.pool.put(conn)
    
    def _create_connection(self):
        """Create a new database connection with optimized settings"""
        conn = sqlite3.connect(
            self.db_path,
            check_same_thread=False,
            timeout=self.timeout
        )
        # Enable WAL mode for better concurrency
        conn.execute('PRAGMA journal_mode=WAL')
        # Optimize SQLite settings
        conn.execute('PRAGMA synchronous=NORMAL')
        conn.execute('PRAGMA cache_size=10000')
        conn.execute('PRAGMA temp_store=MEMORY')
        conn.execute('PRAGMA mmap_size=268435456')  # 256MB
        return conn
    
    @contextmanager
    def get_connection(self):
        """Get a connection from the pool using context manager"""
        conn = None
        try:
            # Try to get a connection from the pool
            try:
                conn = self.pool.get_nowait()
            except queue.Empty:
                # Pool is empty, check if we can create overflow connection
                with self.lock:
                    if self.overflow_connections < self.max_overflow:
                        conn = self._create_connection()
                        self.overflow_connections += 1
                    else:
                        # Wait for a connection to become available
                        conn = self.pool.get(timeout=self.timeout)
            
            yield conn
            
        except Exception as e:
            if conn:
                # If there was an error, rollback any pending transaction
                try:
                    conn.rollback()
                except:
                    pass
            raise e
        finally:
            if conn:
                try:
                    # Return connection to pool or close if overflow
                    if self.overflow_connections > 0:
                        with self.lock:
                            self.overflow_connections -= 1
                        conn.close()
                    else:
                        self.pool.put(conn)
                except:
                    # If we can't return to pool, close the connection
                    try:
                        conn.close()
                    except:
                        pass
    
    def close_all(self):
        """Close all connections in the pool"""
        while not self.pool.empty():
            try:
                conn = self.pool.get_nowait()
                conn.close()
            except queue.Empty:
                break

class SEODatabase:
    def __init__(self, db_path='seo_data.db', pool_size=10):
        self.db_path = db_path
        self.pool = DatabaseConnectionPool(db_path, pool_size)
        self.init_database()
    
    def init_database(self):
        """Initialize database with required tables"""
        with self.pool.get_connection() as conn:
            cursor = conn.cursor()
            
            # Keywords table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS keywords (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    keyword TEXT UNIQUE NOT NULL,
                    volume INTEGER,
                    difficulty INTEGER,
                    cpc REAL,
                    trend TEXT,
                    related_keywords TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Competitors table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS competitors (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    domain TEXT UNIQUE NOT NULL,
                    organic_traffic INTEGER,
                    organic_keywords INTEGER,
                    backlinks INTEGER,
                    domain_rating INTEGER,
                    top_keywords TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Site audits table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS site_audits (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    url TEXT NOT NULL,
                    crawled_pages INTEGER,
                    total_issues INTEGER,
                    errors INTEGER,
                    warnings INTEGER,
                    notices INTEGER,
                    health_score INTEGER,
                    issues TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create model performance table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS model_performance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    model_name TEXT NOT NULL,
                    model_type TEXT NOT NULL,
                    accuracy REAL,
                    mse REAL,
                    training_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    training_samples INTEGER,
                    version TEXT
                )
            ''')
            
            # Create predictions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS predictions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    model_name TEXT NOT NULL,
                    input_data TEXT,
                    prediction REAL,
                    confidence REAL,
                    actual_result REAL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    accuracy REAL
                )
            ''')
            
            # Create indexes for better performance
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_keywords_keyword ON keywords(keyword)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_competitors_domain ON competitors(domain)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_audits_url ON site_audits(url)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_audits_created ON site_audits(created_at)')
            
            conn.commit()
    
    def insert_keyword(self, keyword_data):
        """Insert or update keyword data"""
        with self.pool.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO keywords 
                (keyword, volume, difficulty, cpc, trend, related_keywords, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                keyword_data['keyword'],
                keyword_data['volume'],
                keyword_data['difficulty'],
                keyword_data['cpc'],
                json.dumps(keyword_data['trend']),
                json.dumps(keyword_data['related_keywords']),
                datetime.now().isoformat()
            ))
            
            conn.commit()
    
    def get_keyword(self, keyword):
        """Get keyword data by keyword"""
        with self.pool.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM keywords WHERE keyword = ?', (keyword,))
            result = cursor.fetchone()
            
            if result:
                try:
                    # Ensure we have enough columns in the result
                    if len(result) < 9:
                        print(f"Warning: Incomplete keyword data for '{keyword}', got {len(result)} columns, expected 9")
                        return None
                    
                    return {
                        'id': result[0],
                        'keyword': result[1],
                        'volume': result[2] if result[2] is not None else 0,
                        'difficulty': result[3] if result[3] is not None else 0,
                        'cpc': result[4] if result[4] is not None else 0.0,
                        'trend': json.loads(result[5]) if result[5] else [],
                        'related_keywords': json.loads(result[6]) if result[6] else [],
                        'created_at': result[7],
                        'updated_at': result[8]
                    }
                except (IndexError, json.JSONDecodeError) as e:
                    print(f"Error parsing keyword data for '{keyword}': {e}")
                    return None
            return None
    
    def insert_competitor(self, competitor_data):
        """Insert or update competitor data"""
        with self.pool.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO competitors 
                (domain, organic_traffic, organic_keywords, backlinks, domain_rating, top_keywords, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                competitor_data['domain'],
                competitor_data['organic_traffic'],
                competitor_data['organic_keywords'],
                competitor_data['backlinks'],
                competitor_data['domain_rating'],
                json.dumps(competitor_data['top_keywords']),
                datetime.now().isoformat()
            ))
            
            conn.commit()
    
    def get_competitor(self, domain):
        """Get competitor data by domain"""
        with self.pool.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM competitors WHERE domain = ?', (domain,))
            result = cursor.fetchone()
            
            if result:
                return {
                    'id': result[0],
                    'domain': result[1],
                    'organic_traffic': result[2],
                    'organic_keywords': result[3],
                    'backlinks': result[4],
                    'domain_rating': result[5],
                    'top_keywords': json.loads(result[6]),
                    'created_at': result[7],
                    'updated_at': result[8]
                }
            return None
    
    def insert_site_audit(self, audit_data):
        """Insert site audit data"""
        with self.pool.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO site_audits 
                (url, crawled_pages, total_issues, errors, warnings, notices, health_score, issues)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                audit_data['url'],
                audit_data['crawled_pages'],
                audit_data['total_issues'],
                audit_data['errors'],
                audit_data['warnings'],
                audit_data['notices'],
                audit_data['health_score'],
                json.dumps(audit_data['issues'])
            ))
            
            conn.commit()
    
    def batch_insert_keywords(self, keywords_data):
        """Batch insert multiple keywords for better performance"""
        with self.pool.get_connection() as conn:
            cursor = conn.cursor()
            
            data_tuples = [
                (
                    kw['keyword'],
                    kw['volume'],
                    kw['difficulty'],
                    kw['cpc'],
                    json.dumps(kw['trend']),
                    json.dumps(kw['related_keywords']),
                    datetime.now().isoformat()
                )
                for kw in keywords_data
            ]
            
            cursor.executemany('''
                INSERT OR REPLACE INTO keywords 
                (keyword, volume, difficulty, cpc, trend, related_keywords, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', data_tuples)
            
            conn.commit()
    
    def get_recent_audits(self, limit=10):
        """Get recent site audits with limit"""
        with self.pool.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM site_audits 
                ORDER BY created_at DESC 
                LIMIT ?
            ''', (limit,))
            
            results = cursor.fetchall()
            return [
                {
                    'id': row[0],
                    'url': row[1],
                    'crawled_pages': row[2],
                    'total_issues': row[3],
                    'errors': row[4],
                    'warnings': row[5],
                    'notices': row[6],
                    'health_score': row[7],
                    'issues': json.loads(row[8]),
                    'created_at': row[9]
                }
                for row in results
            ]
    
    def close(self):
        """Close all database connections"""
        self.pool.close_all()