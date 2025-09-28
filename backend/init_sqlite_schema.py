#!/usr/bin/env python3
"""
Initialize SQLite database schema for SEO AI application
"""
import sqlite3
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_sqlite_schema(db_path='seo_ai_database.db'):
    """Initialize SQLite database with required schema"""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Create keywords table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS keywords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                keyword TEXT UNIQUE NOT NULL,
                volume INTEGER,
                difficulty REAL,
                cpc REAL,
                trend TEXT,
                related_keywords TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create competitors table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS competitors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                domain TEXT UNIQUE NOT NULL,
                keywords TEXT,
                backlinks INTEGER,
                traffic INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create content_analysis table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS content_analysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                title TEXT,
                meta_description TEXT,
                content_length INTEGER,
                keyword_density REAL,
                readability_score REAL,
                seo_score REAL,
                suggestions TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create backlinks table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS backlinks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_domain TEXT NOT NULL,
                target_domain TEXT NOT NULL,
                anchor_text TEXT,
                link_type TEXT,
                authority_score REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create rankings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS rankings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                keyword TEXT NOT NULL,
                url TEXT NOT NULL,
                position INTEGER,
                search_engine TEXT DEFAULT 'google',
                location TEXT DEFAULT 'global',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create technical_seo table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS technical_seo (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                page_speed REAL,
                mobile_friendly BOOLEAN,
                ssl_certificate BOOLEAN,
                meta_tags_count INTEGER,
                h1_count INTEGER,
                image_alt_missing INTEGER,
                internal_links INTEGER,
                external_links INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create site_audits table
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
        
        # Create serp_analysis table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS serp_analysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                keyword TEXT NOT NULL,
                search_engine TEXT DEFAULT 'google',
                location TEXT DEFAULT 'global',
                results TEXT,
                top_domains TEXT,
                avg_word_count INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create ai_predictions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ai_predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                keyword TEXT NOT NULL,
                predicted_ranking INTEGER,
                confidence_score REAL,
                factors TEXT,
                model_version TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create user_sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT UNIQUE NOT NULL,
                user_agent TEXT,
                ip_address TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create api_usage table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS api_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                endpoint TEXT NOT NULL,
                method TEXT NOT NULL,
                status_code INTEGER,
                response_time REAL,
                session_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create audit_logs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action TEXT NOT NULL,
                table_name TEXT,
                record_id INTEGER,
                old_values TEXT,
                new_values TEXT,
                user_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create indexes for better performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_keywords_keyword ON keywords(keyword)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_competitors_domain ON competitors(domain)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_content_analysis_url ON content_analysis(url)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_rankings_keyword ON rankings(keyword)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_rankings_url ON rankings(url)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_technical_seo_url ON technical_seo(url)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_serp_analysis_keyword ON serp_analysis(keyword)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_ai_predictions_keyword ON ai_predictions(keyword)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_user_sessions_session_id ON user_sessions(session_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_api_usage_endpoint ON api_usage(endpoint)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_audit_logs_table_name ON audit_logs(table_name)')
        
        conn.commit()
        conn.close()
        
        logger.info(f"SQLite database schema initialized successfully: {db_path}")
        return True
        
    except Exception as e:
        logger.error(f"Error initializing SQLite schema: {e}")
        return False

if __name__ == "__main__":
    # Load database configuration
    try:
        with open('db_config.json', 'r') as f:
            config = json.load(f)
        
        if config.get('type') == 'sqlite':
            db_path = config.get('database', 'seo_ai_database.db')
            init_sqlite_schema(db_path)
        else:
            logger.info("Database type is not SQLite, skipping schema initialization")
    
    except Exception as e:
        logger.error(f"Error loading config: {e}")
        # Default to SQLite
        init_sqlite_schema()