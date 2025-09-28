import psycopg
from psycopg_pool import ConnectionPool
import json
import threading
from datetime import datetime
from contextlib import contextmanager
import time
import logging
from config.database_config import DatabaseConfigManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PostgreSQLConnectionPool:
    """Thread-safe PostgreSQL connection pool for improved performance"""
    
    def __init__(self, config_manager=None, min_connections=5, max_connections=20):
        self.config_manager = config_manager or DatabaseConfigManager()
        self.db_config = self.config_manager.config
        
        self.min_connections = min_connections
        self.max_connections = max_connections
        self.lock = threading.Lock()
        
        # Create connection pool
        self.pool = self._create_pool()
        logger.info(f"PostgreSQL connection pool initialized with {min_connections}-{max_connections} connections")
    
    def _create_pool(self):
        """Create a PostgreSQL connection pool"""
        try:
            connection_string = self.config_manager.get_connection_string()
            
            pool_instance = ConnectionPool(
                connection_string,
                min_size=self.min_connections,
                max_size=self.max_connections,
                timeout=30,
                max_idle=300,  # 5 minutes
                max_lifetime=3600,  # 1 hour
            )
            
            return pool_instance
            
        except Exception as e:
            logger.error(f"Failed to create PostgreSQL connection pool: {e}")
            raise
    
    @contextmanager
    def get_connection(self):
        """Get a connection from the pool using context manager"""
        conn = None
        try:
            conn = self.pool.getconn()
            yield conn
            
        except Exception as e:
            if conn:
                # If there was an error, rollback any pending transaction
                try:
                    conn.rollback()
                except:
                    pass
            logger.error(f"Database connection error: {e}")
            raise e
        finally:
            if conn:
                try:
                    # Return connection to pool
                    self.pool.putconn(conn)
                except Exception as e:
                    logger.error(f"Error returning connection to pool: {e}")
    
    def close_all(self):
        """Close all connections in the pool"""
        try:
            self.pool.close()
            logger.info("PostgreSQL connection pool closed")
        except Exception as e:
            logger.error(f"Error closing connection pool: {e}")

class SEOPostgreSQLDatabase:
    def __init__(self, config_manager=None, min_connections=5, max_connections=20):
        self.config_manager = config_manager or DatabaseConfigManager()
        self.pool = PostgreSQLConnectionPool(config_manager, min_connections, max_connections)
        logger.info("SEO PostgreSQL Database initialized")
    
    def test_connection(self):
        """Test database connection"""
        try:
            with self.pool.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT version();")
                    version = cursor.fetchone()
                    logger.info(f"Connected to PostgreSQL: {version[0]}")
                    return True
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
    
    def insert_keyword(self, keyword_data):
        """Insert or update keyword data"""
        with self.pool.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute('''
                    INSERT INTO keywords 
                    (keyword, volume, difficulty, cpc, trend, related_keywords, updated_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (keyword) DO UPDATE SET
                        volume = EXCLUDED.volume,
                        difficulty = EXCLUDED.difficulty,
                        cpc = EXCLUDED.cpc,
                        trend = EXCLUDED.trend,
                        related_keywords = EXCLUDED.related_keywords,
                        updated_at = EXCLUDED.updated_at
                ''', (
                    keyword_data['keyword'],
                    keyword_data.get('volume'),
                    keyword_data.get('difficulty'),
                    keyword_data.get('cpc'),
                    json.dumps(keyword_data.get('trend', [])),
                    json.dumps(keyword_data.get('related_keywords', [])),
                    datetime.now()
                ))
                conn.commit()
    
    def get_keyword(self, keyword):
        """Get keyword data by keyword"""
        with self.pool.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute('''
                    SELECT * FROM keywords WHERE keyword = %s
                ''', (keyword,))
                
                row = cursor.fetchone()
                if row:
                    columns = [desc[0] for desc in cursor.description]
                    return dict(zip(columns, row))
                return None
    
    def insert_competitor(self, competitor_data):
        """Insert or update competitor data"""
        with self.pool.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute('''
                    INSERT INTO competitors 
                    (domain, organic_traffic, organic_keywords, backlinks, domain_rating, top_keywords, updated_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (domain) DO UPDATE SET
                        organic_traffic = EXCLUDED.organic_traffic,
                        organic_keywords = EXCLUDED.organic_keywords,
                        backlinks = EXCLUDED.backlinks,
                        domain_rating = EXCLUDED.domain_rating,
                        top_keywords = EXCLUDED.top_keywords,
                        updated_at = EXCLUDED.updated_at
                ''', (
                    competitor_data['domain'],
                    competitor_data.get('organic_traffic'),
                    competitor_data.get('organic_keywords'),
                    competitor_data.get('backlinks'),
                    competitor_data.get('domain_rating'),
                    json.dumps(competitor_data.get('top_keywords', [])),
                    datetime.now()
                ))
                conn.commit()
    
    def insert_site_audit(self, audit_data):
        """Insert site audit data"""
        with self.pool.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute('''
                    INSERT INTO site_audits 
                    (url, crawled_pages, total_issues, errors, warnings, notices, health_score, issues)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                ''', (
                    audit_data['url'],
                    audit_data.get('crawled_pages'),
                    audit_data.get('total_issues'),
                    audit_data.get('errors'),
                    audit_data.get('warnings'),
                    audit_data.get('notices'),
                    audit_data.get('health_score'),
                    json.dumps(audit_data.get('issues', []))
                ))
                
                audit_id = cursor.fetchone()[0]
                conn.commit()
                return audit_id
    
    def insert_model_performance(self, performance_data):
        """Insert model performance data"""
        with self.pool.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute('''
                    INSERT INTO model_performance 
                    (model_name, model_type, accuracy, mse, training_samples, version)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id
                ''', (
                    performance_data['model_name'],
                    performance_data['model_type'],
                    performance_data.get('accuracy'),
                    performance_data.get('mse'),
                    performance_data.get('training_samples'),
                    performance_data.get('version')
                ))
                
                performance_id = cursor.fetchone()[0]
                conn.commit()
                return performance_id
    
    def insert_prediction(self, prediction_data):
        """Insert prediction data"""
        with self.pool.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute('''
                    INSERT INTO predictions 
                    (model_name, input_data, prediction, confidence, actual_result, accuracy)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id
                ''', (
                    prediction_data['model_name'],
                    json.dumps(prediction_data.get('input_data')),
                    prediction_data.get('prediction'),
                    prediction_data.get('confidence'),
                    prediction_data.get('actual_result'),
                    prediction_data.get('accuracy')
                ))
                
                prediction_id = cursor.fetchone()[0]
                conn.commit()
                return prediction_id
    
    def get_recent_predictions(self, model_name=None, limit=100):
        """Get recent predictions"""
        with self.pool.get_connection() as conn:
            with conn.cursor() as cursor:
                if model_name:
                    cursor.execute('''
                        SELECT * FROM predictions 
                        WHERE model_name = %s 
                        ORDER BY timestamp DESC 
                        LIMIT %s
                    ''', (model_name, limit))
                else:
                    cursor.execute('''
                        SELECT * FROM predictions 
                        ORDER BY timestamp DESC 
                        LIMIT %s
                    ''', (limit,))
                
                rows = cursor.fetchall()
                columns = [desc[0] for desc in cursor.description]
                return [dict(zip(columns, row)) for row in rows]
    
    def get_model_performance_history(self, model_name=None):
        """Get model performance history"""
        with self.pool.get_connection() as conn:
            with conn.cursor() as cursor:
                if model_name:
                    cursor.execute('''
                        SELECT * FROM model_performance 
                        WHERE model_name = %s 
                        ORDER BY training_date DESC
                    ''', (model_name,))
                else:
                    cursor.execute('''
                        SELECT * FROM model_performance 
                        ORDER BY training_date DESC
                    ''')
                
                rows = cursor.fetchall()
                columns = [desc[0] for desc in cursor.description]
                return [dict(zip(columns, row)) for row in rows]
    
    def close(self):
        """Close the database connection pool"""
        self.pool.close_all()

# Global database instance
_db_instance = None
_db_lock = threading.Lock()

def get_database():
    """Get singleton database instance"""
    global _db_instance
    if _db_instance is None:
        with _db_lock:
            if _db_instance is None:
                _db_instance = SEOPostgreSQLDatabase()
    return _db_instance

def close_database():
    """Close the global database instance"""
    global _db_instance
    if _db_instance:
        _db_instance.close()
        _db_instance = None