-- PostgreSQL initialization script for SEO AI Database
-- This script creates all tables based on the SQLite schema analysis

-- Enable UUID extension for better primary keys
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create keyword_performance table
CREATE TABLE IF NOT EXISTS keyword_performance (
    id SERIAL PRIMARY KEY,
    keyword VARCHAR(255) NOT NULL,
    search_volume INTEGER,
    difficulty REAL,
    cpc REAL,
    ranking_position INTEGER,
    organic_traffic INTEGER,
    conversion_rate REAL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    domain VARCHAR(255),
    page_url TEXT
);

-- Create content_optimization table
CREATE TABLE IF NOT EXISTS content_optimization (
    id SERIAL PRIMARY KEY,
    url TEXT NOT NULL,
    target_keyword VARCHAR(255),
    content_score REAL,
    word_count INTEGER,
    keyword_density REAL,
    title_optimization BOOLEAN,
    h1_optimization BOOLEAN,
    meta_optimization BOOLEAN,
    internal_links INTEGER,
    external_links INTEGER,
    page_speed REAL,
    mobile_friendly BOOLEAN,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    actual_ranking_change INTEGER,
    traffic_change REAL
);

-- Create backlink_analysis table
CREATE TABLE IF NOT EXISTS backlink_analysis (
    id SERIAL PRIMARY KEY,
    domain VARCHAR(255) NOT NULL,
    total_backlinks INTEGER,
    referring_domains INTEGER,
    domain_authority REAL,
    backlink_health VARCHAR(50),
    anchor_text_diversity REAL,
    spam_score REAL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ranking_impact REAL
);

-- Create technical_seo table
CREATE TABLE IF NOT EXISTS technical_seo (
    id SERIAL PRIMARY KEY,
    url TEXT NOT NULL,
    technical_score REAL,
    page_speed_score REAL,
    mobile_score REAL,
    security_score REAL,
    accessibility_score REAL,
    structured_data_score REAL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    performance_impact REAL
);

-- Create model_performance table
CREATE TABLE IF NOT EXISTS model_performance (
    id SERIAL PRIMARY KEY,
    model_name VARCHAR(255) NOT NULL,
    model_type VARCHAR(100),
    accuracy REAL,
    mse REAL,
    training_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    training_samples INTEGER,
    version VARCHAR(50)
);

-- Create predictions table
CREATE TABLE IF NOT EXISTS predictions (
    id SERIAL PRIMARY KEY,
    model_name VARCHAR(255) NOT NULL,
    input_data TEXT,
    prediction REAL,
    confidence REAL,
    actual_result REAL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    accuracy REAL
);

-- Create model_versions table
CREATE TABLE IF NOT EXISTS model_versions (
    id SERIAL PRIMARY KEY,
    model_name VARCHAR(255) NOT NULL,
    version VARCHAR(50) NOT NULL,
    metrics_json TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    model_path TEXT
);

-- Create keywords table (from seo_data.db)
CREATE TABLE IF NOT EXISTS keywords (
    id SERIAL PRIMARY KEY,
    keyword VARCHAR(255) UNIQUE NOT NULL,
    volume INTEGER,
    difficulty INTEGER,
    cpc REAL,
    trend TEXT,
    related_keywords TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create competitors table (from seo_data.db)
CREATE TABLE IF NOT EXISTS competitors (
    id SERIAL PRIMARY KEY,
    domain VARCHAR(255) UNIQUE NOT NULL,
    organic_traffic INTEGER,
    organic_keywords INTEGER,
    backlinks INTEGER,
    domain_rating INTEGER,
    top_keywords TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create site_audits table (from seo_data.db)
CREATE TABLE IF NOT EXISTS site_audits (
    id SERIAL PRIMARY KEY,
    url TEXT NOT NULL,
    crawled_pages INTEGER,
    issues_found INTEGER,
    critical_issues INTEGER,
    warnings INTEGER,
    notices INTEGER,
    audit_score REAL,
    audit_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    recommendations TEXT
);

-- Create social_media_posts table (from social_media.db)
CREATE TABLE IF NOT EXISTS social_media_posts (
    id VARCHAR(255) PRIMARY KEY,
    keyword VARCHAR(255) NOT NULL,
    platform VARCHAR(100) NOT NULL,
    content TEXT NOT NULL,
    author VARCHAR(255),
    sentiment VARCHAR(50) NOT NULL,
    confidence REAL,
    engagement INTEGER,
    created_at TIMESTAMP NOT NULL
);

-- Create oauth_tokens table (from social_media.db)
CREATE TABLE IF NOT EXISTS oauth_tokens (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    platform VARCHAR(100) NOT NULL,
    access_token TEXT NOT NULL,
    refresh_token TEXT,
    token_type VARCHAR(50) DEFAULT 'Bearer',
    expires_at TIMESTAMP,
    scope TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create oauth_states table (from social_media.db)
CREATE TABLE IF NOT EXISTS oauth_states (
    id SERIAL PRIMARY KEY,
    state VARCHAR(255) NOT NULL,
    platform VARCHAR(100) NOT NULL,
    user_id VARCHAR(255) NOT NULL,
    code_verifier TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL
);

-- Create real_time_metrics table (from seo_ai.db)
CREATE TABLE IF NOT EXISTS real_time_metrics (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    model_name VARCHAR(255) NOT NULL,
    accuracy REAL,
    mse REAL,
    learning_rate REAL,
    data_points_processed INTEGER,
    performance_change REAL
);

-- Create model_performance_history table (from seo_ai.db)
CREATE TABLE IF NOT EXISTS model_performance_history (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    model_name VARCHAR(255) NOT NULL,
    performance_metric VARCHAR(255) NOT NULL,
    value REAL,
    trend VARCHAR(50)
);

-- Create learning_events table (from seo_ai.db)
CREATE TABLE IF NOT EXISTS learning_events (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    event_type VARCHAR(255) NOT NULL,
    model_name VARCHAR(255),
    description TEXT,
    metadata TEXT
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_keyword_performance_keyword ON keyword_performance(keyword);
CREATE INDEX IF NOT EXISTS idx_keyword_performance_timestamp ON keyword_performance(timestamp);
CREATE INDEX IF NOT EXISTS idx_content_optimization_url ON content_optimization(url);
CREATE INDEX IF NOT EXISTS idx_model_performance_name ON model_performance(model_name);
CREATE INDEX IF NOT EXISTS idx_predictions_model_name ON predictions(model_name);
CREATE INDEX IF NOT EXISTS idx_keywords_keyword ON keywords(keyword);
CREATE INDEX IF NOT EXISTS idx_competitors_domain ON competitors(domain);
CREATE INDEX IF NOT EXISTS idx_social_media_posts_platform ON social_media_posts(platform);
CREATE INDEX IF NOT EXISTS idx_oauth_tokens_user_platform ON oauth_tokens(user_id, platform);
CREATE INDEX IF NOT EXISTS idx_real_time_metrics_model ON real_time_metrics(model_name);

-- Grant permissions to the application user
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO seo_ai_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO seo_ai_user;