import sqlite3
import json
from datetime import datetime

class SEODatabase:
    def __init__(self, db_path='seo_data.db'):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        """Initialize database with required tables"""
        conn = self.get_connection()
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
        
        # Locations table for geo-targeting
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS locations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                city TEXT,
                state TEXT,
                country TEXT,
                latitude REAL,
                longitude REAL,
                radius INTEGER DEFAULT 10,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Local rankings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS local_rankings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                location_id INTEGER,
                keyword TEXT NOT NULL,
                position INTEGER,
                url TEXT,
                search_volume INTEGER,
                local_pack_position INTEGER,
                gmb_ranking INTEGER,
                tracked_date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (location_id) REFERENCES locations (id)
            )
        ''')
        
        # Local competitors table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS local_competitors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                location_id INTEGER,
                competitor_name TEXT NOT NULL,
                competitor_url TEXT,
                gmb_name TEXT,
                address TEXT,
                phone TEXT,
                rating REAL,
                review_count INTEGER,
                category TEXT,
                distance_km REAL,
                visibility_score REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (location_id) REFERENCES locations (id)
            )
        ''')
        
        # Local keyword suggestions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS local_keyword_suggestions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                location_id INTEGER,
                keyword TEXT NOT NULL,
                search_volume INTEGER,
                competition TEXT,
                local_intent_score REAL,
                suggested_date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (location_id) REFERENCES locations (id)
            )
        ''')
        
        # Local SEO performance table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS local_seo_performance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                location_id INTEGER,
                metric_name TEXT NOT NULL,
                metric_value REAL,
                metric_date DATE,
                comparison_period TEXT,
                improvement_percentage REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (location_id) REFERENCES locations (id)
            )
        ''')
        
        # AI Content Generation Tables
        
        # Content templates table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS content_templates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                type TEXT NOT NULL, -- 'blog_post', 'meta_description', 'product_description', 'social_post'
                template_content TEXT NOT NULL,
                variables TEXT, -- JSON array of template variables
                seo_guidelines TEXT, -- JSON object with SEO rules
                language TEXT DEFAULT 'en',
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Generated content table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS generated_content (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                template_id INTEGER,
                title TEXT,
                content TEXT NOT NULL,
                meta_description TEXT,
                keywords TEXT, -- JSON array of target keywords
                content_type TEXT NOT NULL, -- 'blog_post', 'meta_description', 'product_description'
                language TEXT DEFAULT 'en',
                word_count INTEGER,
                readability_score REAL,
                ai_model_used TEXT,
                generation_prompt TEXT,
                user_input TEXT, -- Original user input/requirements
                status TEXT DEFAULT 'draft', -- 'draft', 'published', 'archived'
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (template_id) REFERENCES content_templates (id)
            )
        ''')
        
        # SEO scores table for real-time scoring
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS seo_scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content_id INTEGER,
                overall_score INTEGER, -- 0-100
                keyword_density REAL,
                title_optimization INTEGER, -- 0-100
                meta_description_score INTEGER, -- 0-100
                heading_structure_score INTEGER, -- 0-100
                content_length_score INTEGER, -- 0-100
                readability_score INTEGER, -- 0-100
                internal_links_score INTEGER, -- 0-100
                image_optimization_score INTEGER, -- 0-100
                suggestions TEXT, -- JSON array of improvement suggestions
                analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (content_id) REFERENCES generated_content (id)
            )
        ''')
        
        # Content gaps analysis table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS content_gaps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                competitor_domain TEXT NOT NULL,
                missing_keyword TEXT NOT NULL,
                search_volume INTEGER,
                difficulty_score INTEGER,
                content_type_suggestion TEXT,
                priority_score REAL, -- 0-1 based on opportunity
                gap_reason TEXT, -- Why this is a gap
                suggested_title TEXT,
                suggested_outline TEXT, -- JSON array of content sections
                analysis_date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Multi-language translations table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS content_translations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_content_id INTEGER,
                target_language TEXT NOT NULL,
                translated_title TEXT,
                translated_content TEXT NOT NULL,
                translated_meta_description TEXT,
                localized_keywords TEXT, -- JSON array of localized keywords
                cultural_adaptations TEXT, -- JSON array of cultural adaptation notes
                translation_quality_score REAL, -- 0-1
                seo_localization_score REAL, -- 0-1
                cultural_adaptation_notes TEXT,
                translator_model TEXT, -- AI model used for translation
                human_reviewed BOOLEAN DEFAULT 0,
                status TEXT DEFAULT 'draft', -- 'draft', 'published', 'needs_review'
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (original_content_id) REFERENCES generated_content (id)
            )
        ''')
        
        # Content performance tracking
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS content_performance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content_id INTEGER,
                metric_name TEXT NOT NULL, -- 'page_views', 'bounce_rate', 'time_on_page', 'conversions'
                metric_value REAL,
                measurement_date DATE,
                traffic_source TEXT, -- 'organic', 'social', 'direct', 'referral'
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (content_id) REFERENCES generated_content (id)
            )
        ''')
        
        # Create indexes for better performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_keywords_keyword ON keywords(keyword)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_competitors_domain ON competitors(domain)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_audits_url ON site_audits(url)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_audits_created ON site_audits(created_at)')
        
        # Create indexes for geo-location tables
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_locations_city ON locations(city)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_locations_state ON locations(state)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_local_rankings_location ON local_rankings(location_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_local_rankings_keyword ON local_rankings(keyword)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_local_competitors_location ON local_competitors(location_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_local_keywords_location ON local_keyword_suggestions(location_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_local_performance_location ON local_seo_performance(location_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_local_performance_date ON local_seo_performance(metric_date)')
        
        # Create indexes for AI content generation tables
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_content_templates_type ON content_templates(type)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_generated_content_type ON generated_content(content_type)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_generated_content_status ON generated_content(status)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_generated_content_language ON generated_content(language)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_seo_scores_content ON seo_scores(content_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_content_gaps_keyword ON content_gaps(missing_keyword)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_content_gaps_priority ON content_gaps(priority_score)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_translations_content ON content_translations(original_content_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_translations_language ON content_translations(target_language)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_content_performance_content ON content_performance(content_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_content_performance_date ON content_performance(measurement_date)')
        
        conn.commit()
        conn.close()
    
    def insert_keyword(self, keyword_data):
        """Insert or update keyword data"""
        conn = self.get_connection()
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
        conn.close()
    
    def get_keyword(self, keyword):
        """Get keyword data by keyword"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM keywords WHERE keyword = ?', (keyword,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'id': result[0],
                'keyword': result[1],
                'volume': result[2],
                'difficulty': result[3],
                'cpc': result[4],
                'trend': json.loads(result[5]),
                'related_keywords': json.loads(result[6]),
                'created_at': result[7],
                'updated_at': result[8]
            }
        return None
    
    def insert_competitor(self, competitor_data):
        """Insert or update competitor data"""
        conn = self.get_connection()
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
        conn.close()
    
    def get_competitor(self, domain):
        """Get competitor data by domain"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM competitors WHERE domain = ?', (domain,))
        result = cursor.fetchone()
        conn.close()
        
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
        conn = self.get_connection()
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
        conn.close()