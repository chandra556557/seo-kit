from flask import Flask, request, jsonify, make_response
import sqlite3
import requests
from bs4 import BeautifulSoup
import json
import random
import time
from datetime import datetime, timedelta
import os
import numpy as np
from dotenv import load_dotenv
from services.keyword_service import KeywordService
from services.competitor_service import CompetitorService
from services.audit_service import AuditService
from services.advanced_seo_service import AdvancedSEOService
from services.ai_engine_service import AIEngineService
from services.seo_learning_service import SEOLearningService
from services.real_time_learning_service import real_time_learning_service
from services.advanced_ai_engine import AdvancedAIEngineService
from services.nlp_seo_service import NLPSEOService
from services.report_service import ReportService
from services.social_media_service import SocialMediaService
from services.oauth_service import OAuthService
from services.platform_api_service import PlatformAPIService
from services.geo_service import GeoService
from api.content_generation_api import content_generation_bp
from api.languages_api import languages_bp
from utils.rate_limiter import RateLimitExceeded, get_client_identifier, apply_rate_limit_config
from database_adapter import get_database
from swagger_config import api_bp, api

load_dotenv()

# Initialize database with connection pooling
db = get_database()

# Custom JSON encoder to handle numpy data types
class NumpyJSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        return super().default(obj)

app = Flask(__name__)
app.json_encoder = NumpyJSONEncoder

# Register Swagger API blueprint EARLY to avoid conflicts
app.register_blueprint(api_bp)

# Register AI Content Generation and Languages API blueprints
app.register_blueprint(content_generation_bp)
app.register_blueprint(languages_bp)

# Import API modules to register routes after blueprint registration
from api.keyword_api import *
from api.competitor_api import *
from api.audit_api import *
from api.social_media_api import register_social_media_routes
from api.marketing_automation_api import register_marketing_automation_routes
from api.paid_advertising_api import register_paid_advertising_routes
from api.content_marketing_api import register_content_marketing_routes
from api.email_marketing_api import register_email_marketing_routes
from api.lead_generation_api import register_lead_generation_routes
from api.analytics_reporting_api import register_analytics_reporting_routes
from api.integration_management_api import register_integration_management_routes

# Register all API routes immediately after imports
register_social_media_routes(app)
register_marketing_automation_routes(app)
register_paid_advertising_routes(app)
register_content_marketing_routes(app)
register_email_marketing_routes(app)
register_lead_generation_routes(app)
register_analytics_reporting_routes(app)
register_integration_management_routes(app)

# CORS middleware
@app.after_request
def after_request(response):
    origin = request.headers.get('Origin', '')
    # Allow all origins for development
    if origin:
        response.headers.add('Access-Control-Allow-Origin', origin)
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization,Accept')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    response.headers.add('Access-Control-Allow-Credentials', 'true')
    return response

# Root route handler
@app.route('/', methods=['GET'])
def root():
    """Root endpoint - API status"""
    return jsonify({
        'message': 'SEO AI API is running',
        'version': '1.0.0',
        'status': 'healthy',
        'endpoints': {
            'keyword_research': '/api/keywords/research',
            'competitor_analysis': '/api/competitors/analyze',
            'site_audit': '/api/site-audit',
            'health_check': '/api/health'
        }
    })

# Handle preflight requests - but exclude swagger routes
@app.route('/', defaults={'path': ''}, methods=['OPTIONS'])
@app.route('/<path:path>', methods=['OPTIONS'])
def options_handler(path):
    # Skip swagger routes to avoid conflicts
    if path.startswith('swagger/'):
        return '', 404
    
    origin = request.headers.get('Origin', '')
    response = jsonify({'message': 'Preflight check passed'})
    if origin:
        response.headers.add('Access-Control-Allow-Origin', origin)
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization,Accept')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    response.headers.add('Access-Control-Allow-Credentials', 'true')
    return response

# Rate limiting error handler
@app.errorhandler(RateLimitExceeded)
def handle_rate_limit_exceeded(e):
    response = jsonify({
        'error': 'Rate limit exceeded',
        'message': str(e),
        'retry_after': e.retry_after
    })
    response.status_code = 429
    if e.retry_after:
        response.headers['Retry-After'] = str(e.retry_after)
    return response

# Database initialization is now handled by the SEODatabase class
# The pooled database is already initialized above

# Initialize services
keyword_service = KeywordService()
competitor_service = CompetitorService()
audit_service = AuditService()
advanced_seo_service = AdvancedSEOService()
ai_engine_service = AIEngineService()
seo_learning_service = SEOLearningService(ai_engine_service)
advanced_ai_engine = AdvancedAIEngineService()
nlp_seo_service = NLPSEOService()
report_service = ReportService()
social_media_service = SocialMediaService()
oauth_service = OAuthService()
platform_api_service = PlatformAPIService(oauth_service)
geo_service = GeoService()

# Helper functions
def generate_mock_keyword_data(keyword):
    """Generate realistic mock data for keyword research"""
    base_volume = random.randint(1000, 50000)
    difficulty = random.randint(20, 95)
    cpc = round(random.uniform(0.50, 8.00), 2)
    trend = [random.randint(80, 120) for _ in range(7)]
    
    related_keywords = [
        f"{keyword} tutorial",
        f"learn {keyword}",
        f"{keyword} guide",
        f"best {keyword}",
        f"{keyword} tips"
    ]
    
    return {
        'keyword': keyword,
        'volume': base_volume,
        'difficulty': difficulty,
        'cpc': cpc,
        'trend': trend,
        'related_keywords': related_keywords
    }

def generate_mock_competitor_data(domain):
    """Generate realistic mock data for competitor analysis"""
    return {
        'domain': domain,
        'organic_traffic': random.randint(100000, 5000000),
        'organic_keywords': random.randint(10000, 500000),
        'backlinks': random.randint(5000, 200000),
        'domain_rating': random.randint(40, 95),
        'top_keywords': [
            {'keyword': f'{domain.split(".")[0]} keyword 1', 'position': 1, 'traffic': random.randint(10000, 100000)},
            {'keyword': f'{domain.split(".")[0]} keyword 2', 'position': 2, 'traffic': random.randint(5000, 50000)},
            {'keyword': f'{domain.split(".")[0]} keyword 3', 'position': 1, 'traffic': random.randint(3000, 30000)},
            {'keyword': f'{domain.split(".")[0]} keyword 4', 'position': 3, 'traffic': random.randint(2000, 20000)}
        ]
    }

def crawl_basic_seo_issues(url):
    """Basic site crawling for SEO issues"""
    try:
        response = requests.get(url, timeout=10)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        issues = []
        
        # Check for missing meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if not meta_desc or not meta_desc.get('content'):
            issues.append({
                'type': 'error',
                'category': 'Technical SEO',
                'title': 'Missing meta description',
                'description': 'This page is missing a meta description.',
                'url': url
            })
        
        # Check for missing title tag
        title = soup.find('title')
        if not title or not title.get_text().strip():
            issues.append({
                'type': 'error',
                'category': 'Technical SEO',
                'title': 'Missing title tag',
                'description': 'This page is missing a title tag.',
                'url': url
            })
        
        # Check for multiple H1 tags
        h1_tags = soup.find_all('h1')
        if len(h1_tags) > 1:
            issues.append({
                'type': 'warning',
                'category': 'Content',
                'title': 'Multiple H1 tags',
                'description': f'Found {len(h1_tags)} H1 tags. Should have only one.',
                'url': url
            })
        
        # Check for images without alt text
        images = soup.find_all('img')
        images_without_alt = [img for img in images if not img.get('alt')]
        if images_without_alt:
            issues.append({
                'type': 'warning',
                'category': 'Accessibility',
                'title': 'Images without alt text',
                'description': f'{len(images_without_alt)} images are missing alt text.',
                'url': url,
                'count': len(images_without_alt)
            })
        
        return issues
        
    except Exception as e:
        return [{
            'type': 'error',
            'category': 'Technical SEO',
            'title': 'Crawl error',
            'description': f'Unable to crawl the website: {str(e)}',
            'url': url
        }]

# API Routes

@app.route('/api/keywords/research', methods=['POST'])
@apply_rate_limit_config('free_tier', lambda: get_client_identifier(request))
def keyword_research():
    """Keyword research endpoint with free implementation"""
    try:
        data = request.get_json()
        query = data.get('query', '').strip()
        
        if not query:
            return jsonify({'error': 'Query parameter is required'}), 400
        
        # Check if keyword exists in database
        existing_data = db.get_keyword(query)
        
        if existing_data:
            # Return existing data
            keyword_data = {
                'keyword': existing_data['keyword'],
                'volume': existing_data['volume'],
                'difficulty': existing_data['difficulty'],
                'cpc': existing_data['cpc'],
                'trend': existing_data['trend'],
                'related_keywords': existing_data['related_keywords'],
                'source': 'cache'
            }
        else:
            # Get keyword data using our free implementation
            keyword_data = keyword_service.get_keyword_data(query)
            
            # Store in database using pooled connection
            db.insert_keyword(keyword_data)
            
            # Add source information
            keyword_data['source'] = 'free_api'
        
        return jsonify(keyword_data)
        
    except Exception as e:
        print(f"Error in keyword research: {str(e)}")
        return jsonify({
            'error': 'Failed to process keyword research',
            'details': str(e)
        }), 500

@app.route('/api/keywords/list', methods=['GET'])
def list_keywords():
    """Get all researched keywords"""
    try:
        # Use database adapter connection
        with db.get_connection() as conn:
            cursor = conn.cursor()
            
            # Check if table exists
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name='keywords'
            """)
            
            if not cursor.fetchone():
                return jsonify([])  # Return empty array if table doesn't exist
                
            cursor.execute('SELECT * FROM keywords ORDER BY created_at DESC LIMIT 50')
            keywords = cursor.fetchall()
            
            result = []
            for keyword in keywords:
                try:
                    result.append({
                        'id': keyword[0],
                        'keyword': keyword[1],
                        'volume': keyword[2],
                        'difficulty': keyword[3],
                        'cpc': keyword[4],
                        'trend': json.loads(keyword[5]) if keyword[5] else [],
                        'related_keywords': json.loads(keyword[6]) if keyword[6] else []
                    })
                except (json.JSONDecodeError, IndexError) as e:
                    print(f"Error parsing keyword {keyword}: {e}")
                    continue
        
        return jsonify(result)
        
    except Exception as e:
        print(f"Error in list_keywords: {str(e)}")
        return jsonify({'error': 'Failed to fetch keywords', 'details': str(e)}), 500

@app.route('/api/competitors/analyze', methods=['POST'])
@apply_rate_limit_config('free_tier', lambda: get_client_identifier(request))
def analyze_competitor():
    """Competitor analysis endpoint"""
    try:
        data = request.get_json()
        domain = data.get('domain', '').strip()
        
        if not domain:
            return jsonify({'error': 'Domain parameter is required'}), 400
        
        # Clean domain (remove protocol if present)
        if domain.startswith('http'):
            domain = domain.split('//')[1]
        
        # Check if competitor exists in database
        existing_data = db.get_competitor(domain)
        
        if existing_data:
            # Return existing data
            competitor_data = {
                'domain': existing_data['domain'],
                'organic_traffic': existing_data['organic_traffic'],
                'organic_keywords': existing_data['organic_keywords'],
                'backlinks': existing_data['backlinks'],
                'domain_rating': existing_data['domain_rating'],
                'top_keywords': existing_data['top_keywords']
            }
        else:
            # Get real competitor data
            competitor_data = competitor_service.analyze_competitor(domain)
            
            # Store in database
            db.insert_competitor(competitor_data)
        
        return jsonify(competitor_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/competitors/list', methods=['GET'])
def list_competitors():
    """Get all analyzed competitors"""
    try:
        with db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM competitors ORDER BY created_at DESC LIMIT 20')
            competitors = cursor.fetchall()
            
            result = []
            for comp in competitors:
                # SQLite competitors table structure: id, domain, keywords, backlinks, traffic, created_at, updated_at
                keywords_data = json.loads(comp[2]) if comp[2] else []
                result.append({
                    'domain': comp[1],
                    'organic_traffic': comp[4],  # traffic column
                    'organic_keywords': len(keywords_data) if isinstance(keywords_data, list) else 0,
                    'backlinks': comp[3],
                    'domain_rating': 50,  # Default value since not in SQLite schema
                    'top_keywords': keywords_data[:5] if isinstance(keywords_data, list) else []
                })
            
            return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/site-audit', methods=['POST'])
@apply_rate_limit_config('heavy_computation', lambda: get_client_identifier(request))
def site_audit():
    """Site audit endpoint"""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        
        if not url:
            return jsonify({'error': 'URL parameter is required'}), 400
        
        # Add protocol if missing
        if not url.startswith('http'):
            url = 'https://' + url
        
        # Perform real site audit
        audit_data = audit_service.audit_site(url)
        
        # Store in database
        db.insert_site_audit(audit_data)
        
        return jsonify(audit_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/bulk-audit', methods=['POST'])
@apply_rate_limit_config('heavy_computation', lambda: get_client_identifier(request))
def bulk_audit():
    """Bulk site audit endpoint"""
    try:
        data = request.get_json()
        urls = data.get('urls', [])
        
        if not urls or not isinstance(urls, list):
            return jsonify({'error': 'URLs array is required'}), 400
        
        if len(urls) > 50:  # Limit to 50 URLs per batch
            return jsonify({'error': 'Maximum 50 URLs allowed per batch'}), 400
        
        results = []
        for url in urls:
            try:
                url = url.strip()
                if not url:
                    continue
                    
                # Add protocol if missing
                if not url.startswith('http'):
                    url = 'https://' + url
                
                # Perform real site audit
                audit_data = audit_service.audit_site(url)
                
                # Store in database
                db.insert_site_audit(audit_data)
                
                results.append({
                    'url': url,
                    'status': 'success',
                    'data': audit_data
                })
                
            except Exception as e:
                results.append({
                    'url': url,
                    'status': 'error',
                    'error': str(e)
                })
        
        return jsonify({
            'results': results,
            'total_processed': len(results),
            'successful': len([r for r in results if r['status'] == 'success']),
            'failed': len([r for r in results if r['status'] == 'error'])
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/site-audit/history', methods=['GET'])
def audit_history():
    """Get site audit history"""
    try:
        with db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM site_audits ORDER BY created_at DESC LIMIT 20')
            audits = cursor.fetchall()
            
            result = []
            for audit in audits:
                result.append({
                    'url': audit[1],
                    'crawled_pages': audit[2],
                    'total_issues': audit[3],
                    'errors': audit[4],
                    'warnings': audit[5],
                    'notices': audit[6],
                    'health_score': audit[7],
                    'issues': json.loads(audit[8]),
                    'created_at': audit[9]
                })
            
            return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Advanced SEO Endpoints

@app.route('/api/content/optimize', methods=['POST'])
@apply_rate_limit_config('heavy_computation', lambda: get_client_identifier(request))
def content_optimization():
    """Content optimization analysis endpoint"""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        keyword = data.get('keyword', '').strip()
        
        if not url or not keyword:
            return jsonify({'error': 'URL and keyword parameters are required'}), 400
        
        # Add protocol if missing
        if not url.startswith('http'):
            url = 'https://' + url
        
        # Perform content optimization analysis
        optimization_data = advanced_seo_service.analyze_content_optimization(url, keyword)
        
        return jsonify(optimization_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/backlinks/analyze', methods=['POST'])
@apply_rate_limit_config('heavy_computation', lambda: get_client_identifier(request))
def backlink_analysis():
    """Backlink analysis endpoint"""
    try:
        data = request.get_json()
        domain = data.get('domain', '').strip()
        
        if not domain:
            return jsonify({'error': 'Domain parameter is required'}), 400
        
        # Clean domain
        if domain.startswith('http'):
            domain = domain.split('//')[1]
        
        # Perform backlink analysis
        backlink_data = advanced_seo_service.analyze_backlinks(domain)
        
        return jsonify(backlink_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/technical/analyze', methods=['POST'])
def technical_seo_analysis():
    """Technical SEO analysis endpoint"""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        
        if not url:
            return jsonify({'error': 'URL parameter is required'}), 400
        
        # Add protocol if missing
        if not url.startswith('http'):
            url = 'https://' + url
        
        # Perform technical SEO analysis
        technical_data = advanced_seo_service.analyze_technical_seo(url)
        
        return jsonify(technical_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/competitive/intelligence', methods=['POST'])
def competitive_intelligence():
    """Competitive intelligence endpoint"""
    try:
        data = request.get_json()
        domain = data.get('domain', '').strip()
        
        if not domain:
            return jsonify({'error': 'Domain parameter is required'}), 400
        
        # Clean domain
        if domain.startswith('http'):
            domain = domain.split('//')[1]
        
        # Perform competitive intelligence analysis
        competitive_data = advanced_seo_service.analyze_competitive_intelligence(domain)
        
        return jsonify(competitive_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/content/brief', methods=['POST'])
def content_brief():
    """Content brief generation endpoint"""
    try:
        data = request.get_json()
        keyword = data.get('keyword', '').strip()
        competitor_urls = data.get('competitor_urls', [])
        
        if not keyword:
            return jsonify({'error': 'Keyword parameter is required'}), 400
        
        # Generate content brief
        content_brief_data = advanced_seo_service.generate_content_brief(keyword, competitor_urls)
        
        return jsonify(content_brief_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# NEW ADVANCED SEO ENDPOINTS

@app.route('/api/ai/content/optimize', methods=['POST'])
@apply_rate_limit_config('heavy_computation', lambda: get_client_identifier(request))
def ai_content_optimization():
    """AI-powered content optimization analysis endpoint"""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        keyword = data.get('keyword', '').strip()
        
        if not url or not keyword:
            return jsonify({'error': 'URL and keyword parameters are required'}), 400
        
        # Add protocol if missing
        if not url.startswith('http'):
            url = 'https://' + url
        
        # Perform AI content optimization analysis
        ai_analysis_data = advanced_seo_service.analyze_ai_content_optimization(url, keyword)
        
        return jsonify(ai_analysis_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/local/seo', methods=['POST'])
def local_seo_analysis():
    """Local SEO analysis endpoint"""
    try:
        data = request.get_json()
        business_name = data.get('business_name', '').strip()
        location = data.get('location', '').strip()
        
        if not business_name or not location:
            return jsonify({'error': 'Business name and location parameters are required'}), 400
        
        # Perform local SEO analysis
        local_seo_data = advanced_seo_service.analyze_local_seo(business_name, location)
        
        return jsonify(local_seo_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ecommerce/seo', methods=['POST'])
def ecommerce_seo_analysis():
    """E-commerce SEO analysis endpoint"""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        
        if not url:
            return jsonify({'error': 'URL parameter is required'}), 400
        
        # Add protocol if missing
        if not url.startswith('http'):
            url = 'https://' + url
        
        # Perform e-commerce SEO analysis
        ecommerce_data = advanced_seo_service.analyze_ecommerce_seo(url)
        
        return jsonify(ecommerce_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/schema/generate', methods=['POST'])
def generate_schema_markup():
    """Schema markup generation endpoint"""
    try:
        data = request.get_json()
        page_type = data.get('page_type', '').strip()
        schema_data = data.get('data', {})
        
        if not page_type:
            return jsonify({'error': 'Page type parameter is required'}), 400
        
        # Generate schema markup
        schema_result = advanced_seo_service.generate_schema_markup(page_type, schema_data)
        
        return jsonify(schema_result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/core-web-vitals', methods=['POST'])
def core_web_vitals_analysis():
    """Core Web Vitals analysis endpoint"""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        
        if not url:
            return jsonify({'error': 'URL parameter is required'}), 400
        
        # Add protocol if missing
        if not url.startswith('http'):
            url = 'https://' + url
        
        # Perform Core Web Vitals analysis
        vitals_data = advanced_seo_service.analyze_core_web_vitals(url)
        
        return jsonify(vitals_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/voice-search/optimize', methods=['POST'])
def voice_search_optimization():
    """Voice search optimization analysis endpoint"""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        target_keywords = data.get('target_keywords', [])
        
        if not url or not target_keywords:
            return jsonify({'error': 'URL and target keywords parameters are required'}), 400
        
        # Add protocol if missing
        if not url.startswith('http'):
            url = 'https://' + url
        
        # Perform voice search optimization analysis
        voice_data = advanced_seo_service.analyze_voice_search_optimization(url, target_keywords)
        
        return jsonify(voice_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/international/seo', methods=['POST'])
def international_seo_analysis():
    """International SEO analysis endpoint"""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        target_markets = data.get('target_markets', [])
        
        if not url or not target_markets:
            return jsonify({'error': 'URL and target markets parameters are required'}), 400
        
        # Add protocol if missing
        if not url.startswith('http'):
            url = 'https://' + url
        
        # Perform international SEO analysis
        international_data = advanced_seo_service.analyze_international_seo(url, target_markets)
        
        return jsonify(international_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/performance/track', methods=['POST'])
def seo_performance_tracking():
    """SEO performance tracking endpoint"""
    try:
        data = request.get_json()
        domain = data.get('domain', '').strip()
        metrics = data.get('metrics', [])
        
        if not domain:
            return jsonify({'error': 'Domain parameter is required'}), 400
        
        # Track SEO performance
        performance_data = advanced_seo_service.track_seo_performance(domain, metrics)
        
        return jsonify(performance_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# NEW ADVANCED KEYWORD RESEARCH ENDPOINTS

@app.route('/api/keyword/magic', methods=['POST'])
def keyword_magic_tool():
    """Advanced keyword discovery and magic tool functionality"""
    try:
        data = request.get_json()
        seed_keyword = data.get('seed_keyword', '').strip()
        language = data.get('language', 'en')
        country = data.get('country', 'us')
        
        if not seed_keyword:
            return jsonify({'error': 'Seed keyword parameter is required'}), 400
        
        # Perform advanced keyword discovery
        keyword_data = advanced_seo_service.keyword_magic_discovery(seed_keyword, language, country)
        
        return jsonify(keyword_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/keyword/gap-analysis', methods=['POST'])
def keyword_gap_analysis():
    """Sophisticated keyword gap analysis"""
    try:
        data = request.get_json()
        domain = data.get('domain', '').strip()
        competitor_domains = data.get('competitor_domains', [])
        
        if not domain:
            return jsonify({'error': 'Domain parameter is required'}), 400
        
        # Perform keyword gap analysis
        gap_data = advanced_seo_service.analyze_keyword_gaps(domain, competitor_domains)
        
        return jsonify(gap_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/backlinks/advanced', methods=['POST'])
def advanced_backlink_analysis():
    """Advanced backlink analysis with referring domains and anchor text"""
    try:
        data = request.get_json()
        domain = data.get('domain', '').strip()
        
        if not domain:
            return jsonify({'error': 'Domain parameter is required'}), 400
        
        # Perform advanced backlink analysis
        backlink_data = advanced_seo_service.advanced_backlink_analysis(domain)
        
        return jsonify(backlink_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/content/topic-research', methods=['POST'])
def content_topic_research():
    """Content topic research based on trending topics and user queries"""
    try:
        data = request.get_json()
        niche = data.get('niche', '').strip()
        target_audience = data.get('target_audience', '').strip()
        
        if not niche:
            return jsonify({'error': 'Niche parameter is required'}), 400
        
        # Perform content topic research
        topic_data = advanced_seo_service.research_content_topics(niche, target_audience)
        
        return jsonify(topic_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/onpage/advanced-checker', methods=['POST'])
def advanced_onpage_checker():
    """Advanced on-page SEO checker with detailed optimization suggestions"""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        target_keywords = data.get('target_keywords', [])
        
        if not url:
            return jsonify({'error': 'URL parameter is required'}), 400
        
        # Add protocol if missing
        if not url.startswith('http'):
            url = 'https://' + url
        
        # Perform advanced on-page SEO check
        onpage_data = advanced_seo_service.advanced_onpage_analysis(url, target_keywords)
        
        return jsonify(onpage_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# AI-POWERED SEO ENDPOINTS

@app.route('/api/ai/predict-keyword-ranking', methods=['POST'])
@apply_rate_limit_config('heavy_computation', lambda: get_client_identifier(request))
def predict_keyword_ranking():
    """Predict keyword ranking position using AI"""
    try:
        data = request.get_json()
        keyword_data = {
            'keyword': data.get('keyword', '').strip(),
            'search_volume': data.get('search_volume', 0),
            'difficulty': data.get('difficulty', 0),
            'cpc': data.get('cpc', 0),
            'organic_traffic': data.get('organic_traffic', 0),
            'conversion_rate': data.get('conversion_rate', 0),
            'domain': data.get('domain', '').strip()
        }
        
        if not keyword_data['keyword']:
            return jsonify({'error': 'Keyword parameter is required'}), 400
        
        # Make prediction
        prediction = ai_engine_service.predict_keyword_ranking(keyword_data)
        
        return jsonify(prediction)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ai/predict-content-impact', methods=['POST'])
def predict_content_optimization_impact():
    """Predict content optimization impact using AI"""
    try:
        data = request.get_json()
        content_data = {
            'content_score': data.get('content_score', 0),
            'word_count': data.get('word_count', 0),
            'keyword_density': data.get('keyword_density', 0),
            'title_optimization': data.get('title_optimization', False),
            'h1_optimization': data.get('h1_optimization', False),
            'meta_optimization': data.get('meta_optimization', False),
            'internal_links': data.get('internal_links', 0),
            'external_links': data.get('external_links', 0),
            'page_speed': data.get('page_speed', 0),
            'mobile_friendly': data.get('mobile_friendly', False)
        }
        
        # Make prediction
        prediction = ai_engine_service.predict_content_optimization_impact(content_data)
        
        return jsonify(prediction)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ai/analyze-patterns', methods=['POST'])
@apply_rate_limit_config('heavy_computation', lambda: get_client_identifier(request))
def analyze_seo_patterns():
    """Analyze SEO patterns and trends using AI"""
    try:
        data = request.get_json()
        domain = data.get('domain', '').strip()
        
        if not domain:
            return jsonify({'error': 'Domain parameter is required'}), 400
        
        # Analyze patterns
        patterns = ai_engine_service.analyze_seo_patterns(domain)
        
        return jsonify(patterns)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ai/insights', methods=['POST'])
def get_ai_insights():
    """Get comprehensive AI insights for a domain"""
    try:
        data = request.get_json()
        domain = data.get('domain', '').strip()
        
        if not domain:
            return jsonify({'error': 'Domain parameter is required'}), 400
        
        # Get AI insights
        insights = ai_engine_service.get_ai_insights(domain)
        
        return jsonify(insights)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ai/learn', methods=['POST'])
def learn_from_results():
    """Learn from SEO analysis results and actual performance"""
    try:
        data = request.get_json()
        data_type = data.get('data_type', '').strip()
        analysis_data = data.get('analysis_data', {})
        actual_results = data.get('actual_results', {})
        
        if not data_type:
            return jsonify({'error': 'Data type parameter is required'}), 400
        
        # Learn from the data
        if data_type == 'keyword_performance':
            success = seo_learning_service.learn_from_keyword_analysis(analysis_data, actual_results)
        elif data_type == 'content_optimization':
            success = seo_learning_service.learn_from_content_optimization(analysis_data, actual_results)
        elif data_type == 'backlink_analysis':
            success = seo_learning_service.learn_from_backlink_analysis(analysis_data, actual_results)
        elif data_type == 'technical_seo':
            success = seo_learning_service.learn_from_technical_analysis(analysis_data, actual_results)
        else:
            return jsonify({'error': 'Invalid data type'}), 400
        
        return jsonify({'success': success, 'message': 'Learning completed successfully'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ai/learning-insights', methods=['GET'])
def get_learning_insights():
    """Get insights about the learning progress and model performance"""
    try:
        domain = request.args.get('domain', '').strip()
        
        # Get learning insights
        insights = seo_learning_service.get_learning_insights(domain if domain else None)
        
        return jsonify(insights)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ai/retrain', methods=['POST'])
def retrain_models():
    """Retrain AI models with latest data"""
    try:
        # Retrain models
        results = seo_learning_service.auto_retrain_models()
        
        return jsonify({
            'success': True,
            'results': results,
            'message': 'Model retraining completed'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ai/optimize-config', methods=['POST'])
def optimize_learning_config():
    """Optimize learning configuration based on performance"""
    try:
        # Optimize configuration
        optimization = seo_learning_service.optimize_learning_config()
        
        return jsonify(optimization)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ai/predictive-insights', methods=['POST'])
def get_predictive_insights():
    """Get predictive insights for SEO optimization"""
    try:
        data = request.get_json()
        domain = data.get('domain', '').strip()
        keyword = data.get('keyword', '').strip()
        
        if not domain:
            return jsonify({'error': 'Domain parameter is required'}), 400
        
        # Get predictive insights
        insights = seo_learning_service.get_predictive_insights(domain, keyword if keyword else None)
        
        return jsonify(insights)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ai/export-data', methods=['GET'])
def export_learning_data():
    """Export learning data for analysis"""
    try:
        format_type = request.args.get('format', 'json')
        
        # Export data
        export_data = seo_learning_service.export_learning_data(format_type)
        
        return jsonify(export_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ai/model-performance', methods=['GET'])
def get_model_performance():
    """Get performance metrics for all AI models"""
    try:
        # Get model performance
        performance = ai_engine_service.get_model_performance()
        
        return jsonify(performance)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ai/train-models', methods=['POST'])
def train_ai_models():
    """Train AI models endpoint"""
    try:
        data = request.get_json()
        model_type = data.get('model_type', 'all')  # 'keyword', 'content', or 'all'
        
        results = {}
        
        if model_type in ['keyword', 'all']:
            success = ai_engine_service.train_keyword_ranking_model()
            results['keyword_model_trained'] = success
            
        if model_type in ['content', 'all']:
            # Add content model training here when implemented
            results['content_model_trained'] = False  # TODO: Implement content model training
            
        return jsonify({
            'success': True,
            'results': results,
            'message': 'Model training completed'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Advanced AI Engine Endpoints

@app.route('/api/ai/neural-network/predict', methods=['POST'])
def neural_network_predict():
    """Make predictions using neural network models"""
    try:
        data = request.get_json()
        keyword = data.get('keyword', '')
        content = data.get('content', '')
        
        if not keyword:
            return jsonify({
                'success': False,
                'error': 'Keyword is required'
            }), 400
        
        prediction = advanced_ai_engine.predict_with_neural_network(keyword, content)
        return jsonify({
            'success': True,
            'prediction': prediction
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/ai/ensemble/predict', methods=['POST'])
def ensemble_predict():
    """Make predictions using ensemble models"""
    try:
        data = request.get_json()
        keyword = data.get('keyword', '')
        content = data.get('content', '')
        
        if not keyword:
            return jsonify({
                'success': False,
                'error': 'Keyword is required'
            }), 400
        
        prediction = advanced_ai_engine.ensemble_predict(keyword, content)
        return jsonify({
            'success': True,
            'prediction': prediction
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/ai/content/deep-optimize', methods=['POST'])
def deep_content_optimize():
    """Optimize content using deep learning models"""
    try:
        data = request.get_json()
        content = data.get('content', '')
        target_keywords = data.get('target_keywords', [])
        
        if not content:
            return jsonify({
                'success': False,
                'error': 'Content is required'
            }), 400
        
        optimization = advanced_ai_engine.optimize_content_with_deep_learning(content, target_keywords)
        return jsonify({
            'success': True,
            'optimization': optimization
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# NLP SEO Service Endpoints

@app.route('/api/ai/content/analyze', methods=['POST'])
def analyze_content_nlp():
    """Analyze content using NLP techniques"""
    try:
        data = request.get_json()
        content = data.get('content', '')
        target_keywords = data.get('target_keywords', [])
        
        if not content:
            return jsonify({
                'success': False,
                'error': 'Content is required'
            }), 400
        
        analysis = nlp_seo_service.analyze_content(content, target_keywords)
        return jsonify({
            'success': True,
            'analysis': analysis
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/ai/content/score', methods=['POST'])
def score_content_seo():
    """Score content for SEO effectiveness"""
    try:
        data = request.get_json()
        content = data.get('content', '')
        target_keywords = data.get('target_keywords', [])
        
        if not content:
            return jsonify({
                'success': False,
                'error': 'Content is required'
            }), 400
        
        score = nlp_seo_service.calculate_seo_score(content, target_keywords)
        return jsonify({
            'success': True,
            'score': score
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/ai/content/competitive-analysis', methods=['POST'])
def competitive_content_analysis():
    """Perform competitive content analysis"""
    try:
        data = request.get_json()
        your_content = data.get('your_content', '')
        competitor_contents = data.get('competitor_contents', [])
        target_keywords = data.get('target_keywords', [])
        
        if not your_content or not competitor_contents:
            return jsonify({
                'success': False,
                'error': 'Your content and competitor contents are required'
            }), 400
        
        analysis = nlp_seo_service.competitive_content_analysis(your_content, competitor_contents, target_keywords)
        return jsonify({
            'success': True,
            'analysis': analysis
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Real-Time Learning Endpoints

@app.route('/api/ai/real-time-status', methods=['GET'])
def get_real_time_learning_status():
    """Get real-time learning status"""
    try:
        status = real_time_learning_service.get_real_time_status()
        return jsonify({
            'success': True,
            'status': status
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/ai/real-time-learning/start', methods=['POST'])
def start_real_time_learning():
    """Start real-time learning"""
    try:
        real_time_learning_service.start_learning()
        return jsonify({
            'success': True,
            'message': 'Real-time learning started'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/ai/real-time-learning/stop', methods=['POST'])
def stop_real_time_learning():
    """Stop real-time learning"""
    try:
        real_time_learning_service.stop_learning()
        return jsonify({
            'success': True,
            'message': 'Real-time learning stopped'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/ai/real-time-learning/history', methods=['GET'])
def get_learning_history():
    """Get learning history"""
    try:
        hours = request.args.get('hours', 24, type=int)
        history = real_time_learning_service.get_learning_history(hours)
        return jsonify({
            'success': True,
            'history': history
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/ai/real-time-learning/adjust', methods=['POST'])
def adjust_learning_parameters():
    """Adjust learning parameters"""
    try:
        data = request.get_json()
        learning_rate = data.get('learning_rate')
        retrain_interval = data.get('retrain_interval')
        
        real_time_learning_service.adjust_learning_parameters(
            learning_rate=learning_rate,
            retrain_interval=retrain_interval
        )
        
        return jsonify({
            'success': True,
            'message': 'Learning parameters adjusted'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/ai/real-time-learning/force-retrain', methods=['POST'])
def force_retrain_models():
    """Force retrain all models"""
    try:
        result = real_time_learning_service.force_retrain_all_models()
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '3.0.0'
    })

# Report Endpoints

@app.route('/api/reports/generate', methods=['POST'])
def generate_report():
    """Generate an SEO report"""
    try:
        data = request.json
        period = data.get('period', 'weekly')  # 'weekly' or 'monthly'
        email = data.get('email')
        
        if period not in ['weekly', 'monthly']:
            return jsonify({"error": "Invalid period. Must be 'weekly' or 'monthly'"}), 400
        
        # Generate the report
        report = report_service.generate_seo_report(period)
        
        # If email is provided, send the report
        if email:
            if not report_service.send_email_report(email, report):
                return jsonify({"error": "Failed to send email report"}), 500
        
        return jsonify({
            "message": "Report generated successfully",
            "report": report
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/reports/alert', methods=['POST'])
def send_alert():
    """Send a critical alert"""
    try:
        data = request.get_json()
        message = data.get('message')
        include_report = data.get('include_report', False)
        
        if not message:
            return jsonify({'error': 'Message is required'}), 400
            
        # In a real implementation, you would send the alert via email/Slack
        report_service = ReportService()
        
        if include_report:
            # Generate a weekly report to include with the alert
            report = report_service.generate_seo_report(period='weekly')
            message += f"\n\nIncluded Report Summary:\n{json.dumps(report, indent=2)}"
        
        # Send the alert (mock implementation)
        alert_id = report_service.send_alert(
            message=message,
            alert_type='critical',
            recipients=['admin@example.com']
        )
        
        return jsonify({
            'success': True,
            'message': 'Alert sent successfully',
            'alert_id': alert_id
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/seo/metrics', methods=['GET'])
def get_seo_metrics():
    try:
        # In a real implementation, this would fetch actual metrics from your database or analytics service
        # For now, we'll return mock data that matches the frontend's expectations
        import random
        from datetime import datetime, timedelta
        
        # Generate dates for the last 7 days
        end_date = datetime.now()
        dates = [(end_date - timedelta(days=i)).strftime('%Y-%m-%d') for i in range(6, -1, -1)]
        
        # Generate mock data for trends
        traffic_trend = [random.randint(20000, 30000) for _ in range(7)]
        rankings_trend = [random.randint(140, 170) for _ in range(7)]
        backlinks_trend = [random.randint(1000, 1400) for _ in range(7)]
        
        metrics = {
            'organicTraffic': random.randint(20000, 30000),
            'keywordRankings': random.randint(140, 170),
            'backlinks': random.randint(1000, 1400),
            'pageSpeedScore': round(random.uniform(1.5, 3.0), 1),
            'seoScore': random.randint(75, 95),
            'trends': {
                'dates': dates,
                'traffic': traffic_trend,
                'rankings': rankings_trend,
                'backlinks': backlinks_trend
            }
        }
        
        return jsonify(metrics)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/reports/alerts', methods=['GET'])
def get_seo_alerts():
    try:
        # In a real implementation, this would fetch actual alerts from your database
        # For now, we'll return mock data that matches the frontend's expectations
        import random
        from datetime import datetime, timedelta
        
        # Sample alert messages
        alert_messages = [
            "Drop in organic traffic detected",
            "New backlinks from high-authority domains",
            "Page speed decreased on key landing pages",
            "New ranking opportunities identified",
            "Broken links detected on your site",
            "Mobile usability issues found",
            "New competitor in top search results"
        ]
        
        # Generate mock alerts
        alerts = []
        for i in range(5):  # Return 5 recent alerts
            alert_date = (datetime.now() - timedelta(days=random.randint(0, 7))).isoformat()
            severity = random.choice(['low', 'medium', 'high', 'critical'])
            
            alerts.append({
                'id': f'alert_{i+1}',
                'message': random.choice(alert_messages),
                'severity': severity,
                'timestamp': alert_date,
                'resolved': random.choice([True, False])
            })
        
        # Sort by timestamp (newest first)
        alerts.sort(key=lambda x: x['timestamp'], reverse=True)
        
        return jsonify(alerts)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Social Media Marketing API Endpoints

@app.route('/api/social/accounts/legacy', methods=['GET'])
def get_social_accounts():
    """Get all connected social media accounts (legacy endpoint)"""
    try:
        accounts = social_media_service.get_social_accounts()
        return jsonify({
            'accounts': accounts,
            'total': len(accounts)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/social/accounts/legacy', methods=['POST'])
def add_social_account():
    """Add a new social media account (legacy endpoint)"""
    try:
        data = request.get_json()
        platform = data.get('platform')
        username = data.get('username')
        access_token = data.get('access_token')
        
        if not platform or not username:
            return jsonify({'error': 'Platform and username are required'}), 400
        
        account = social_media_service.add_social_account(platform, username, access_token)
        return jsonify(account)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/social/posts', methods=['GET'])
def get_social_posts():
    """Get social media posts with optional filtering"""
    try:
        platform = request.args.get('platform')
        status = request.args.get('status')
        
        posts = social_media_service.get_posts(platform, status)
        return jsonify({
            'posts': posts,
            'total': len(posts)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/social/posts', methods=['POST'])
def create_social_post():
    """Create a new social media post"""
    try:
        data = request.get_json()
        account_id = data.get('account_id')
        content = data.get('content')
        media_urls = data.get('media_urls', [])
        scheduled_time = data.get('scheduled_time')
        
        if not account_id or not content:
            return jsonify({'error': 'Account ID and content are required'}), 400
        
        # Parse scheduled time if provided
        if scheduled_time:
            from datetime import datetime
            scheduled_time = datetime.fromisoformat(scheduled_time.replace('Z', '+00:00'))
        
        post = social_media_service.create_post(account_id, content, media_urls, scheduled_time)
        return jsonify(post)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/social/posts/<post_id>/publish', methods=['POST'])
def publish_social_post(post_id):
    """Publish a social media post"""
    try:
        result = social_media_service.publish_post(post_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/social/analytics', methods=['GET'])
def get_social_analytics():
    """Get social media analytics and metrics"""
    try:
        platform = request.args.get('platform')
        days = int(request.args.get('days', 30))
        
        analytics = social_media_service.get_analytics(platform, days)
        return jsonify(analytics)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/social/campaigns', methods=['GET'])
def get_social_campaigns():
    """Get all social media campaigns"""
    try:
        campaigns = social_media_service.get_campaigns()
        return jsonify({
            'campaigns': campaigns,
            'total': len(campaigns)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/social/campaigns', methods=['POST'])
def create_social_campaign():
    """Create a new social media campaign"""
    try:
        data = request.get_json()
        name = data.get('name')
        description = data.get('description', '')
        platforms = data.get('platforms', [])
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        budget = float(data.get('budget', 0))
        
        if not name or not platforms or not start_date or not end_date:
            return jsonify({'error': 'Name, platforms, start_date, and end_date are required'}), 400
        
        from datetime import datetime
        start_date = datetime.fromisoformat(start_date).date()
        end_date = datetime.fromisoformat(end_date).date()
        
        campaign = social_media_service.create_campaign(name, description, platforms, start_date, end_date, budget)
        return jsonify(campaign)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/social/sentiment/enhanced', methods=['POST'])
def enhanced_sentiment_analysis():
    """Perform enhanced sentiment analysis with keyword extraction"""
    try:
        data = request.get_json()
        texts = data.get('texts', [])
        platform = data.get('platform')
        
        if not texts:
            return jsonify({'error': 'Texts array is required'}), 400
        
        analysis = social_media_service.enhanced_sentiment_analysis(texts, platform)
        return jsonify(analysis)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/social/listening/monitor', methods=['POST'])
def social_listening_monitor():
    """Start social media monitoring for keywords"""
    try:
        data = request.get_json()
        keywords = data.get('keywords', [])
        platforms = data.get('platforms')
        
        if not keywords:
            return jsonify({'error': 'Keywords array is required'}), 400
        
        monitoring_results = social_media_service.social_listening_monitor(keywords, platforms)
        return jsonify(monitoring_results)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/social/listening/results', methods=['GET'])
def get_listening_results():
    """Get social listening results with filtering"""
    try:
        keyword = request.args.get('keyword')
        platform = request.args.get('platform')
        sentiment = request.args.get('sentiment')
        days = int(request.args.get('days', 7))
        
        results = social_media_service.get_listening_results(keyword, platform, sentiment, days)
        return jsonify(results)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/social/roi', methods=['GET'])
def get_social_roi():
    """Get ROI metrics for social media campaigns"""
    try:
        campaign_id = request.args.get('campaign_id')
        
        roi_metrics = social_media_service.get_roi_metrics(campaign_id)
        return jsonify(roi_metrics)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/social/metrics/update', methods=['POST'])
def update_social_metrics():
    """Update social media metrics for a platform"""
    try:
        data = request.get_json()
        platform = data.get('platform')
        metrics = data.get('metrics', {})
        
        if not platform:
            return jsonify({'error': 'Platform is required'}), 400
        
        result = social_media_service.update_metrics(platform, metrics)
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Social Media Campaign Management Endpoints
@app.route('/api/social-media/campaigns/<campaign_id>/status', methods=['PUT'])
def update_campaign_status(campaign_id):
    """Update campaign status"""
    try:
        data = request.get_json()
        status = data.get('status')
        
        if status not in ['active', 'paused', 'completed']:
            return jsonify({'error': 'Invalid status'}), 400
        
        result = social_media_service.update_campaign_status(campaign_id, status)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/social-media/campaigns/<campaign_id>/posts', methods=['POST'])
def add_post_to_campaign(campaign_id):
    """Add a post to a campaign"""
    try:
        data = request.get_json()
        post_id = data.get('post_id')
        
        if not post_id:
            return jsonify({'error': 'Post ID is required'}), 400
        
        result = social_media_service.add_post_to_campaign(campaign_id, post_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/social-media/campaigns/<campaign_id>/performance', methods=['GET'])
def get_campaign_performance(campaign_id):
    """Get campaign performance metrics"""
    try:
        result = social_media_service.get_campaign_performance(campaign_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/social-media/campaigns/bulk-action', methods=['POST'])
def bulk_campaign_action():
    """Perform bulk actions on multiple campaigns"""
    try:
        data = request.get_json()
        campaign_ids = data.get('campaign_ids', [])
        action = data.get('action')  # 'pause', 'activate', 'delete'
        
        if not campaign_ids or not action:
            return jsonify({'error': 'Campaign IDs and action are required'}), 400
        
        results = []
        for campaign_id in campaign_ids:
            if action in ['pause', 'activate']:
                status = 'paused' if action == 'pause' else 'active'
                result = social_media_service.update_campaign_status(campaign_id, status)
                results.append(result)
        
        return jsonify({'results': results})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
        result = social_media_service.update_metrics(platform, metrics)
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# OAuth Authentication Endpoints
@app.route('/auth/<platform>/connect', methods=['GET'])
def connect_social_account(platform):
    """Initiate OAuth connection for a social media platform"""
    try:
        user_id = request.args.get('user_id', 'default_user')  # In production, get from session/JWT
        
        auth_url = oauth_service.generate_auth_url(platform, user_id)
        if not auth_url:
            return jsonify({'error': 'Platform not supported or not configured'}), 400
            
        return jsonify({'auth_url': auth_url})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/auth/<platform>/callback', methods=['GET'])
def oauth_callback(platform):
    """Handle OAuth callback from social media platforms"""
    try:
        code = request.args.get('code')
        state = request.args.get('state')
        
        if not code or not state:
            return jsonify({'error': 'Missing authorization code or state'}), 400
            
        result = oauth_service.handle_callback(platform, code, state)
        
        if result['success']:
            # Redirect to frontend with success message
            return redirect(f"http://localhost:5173/social-media?connected={platform}&success=true")
        else:
            return redirect(f"http://localhost:5173/social-media?error={result['error']}")
            
    except Exception as e:
        return redirect(f"http://localhost:5173/social-media?error={str(e)}")

@app.route('/api/social/accounts', methods=['GET'])
def get_connected_accounts():
    """Get all connected social media accounts for a user"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        accounts = oauth_service.get_connected_accounts(user_id)
        return jsonify({'accounts': accounts})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/social/accounts/<platform>/disconnect', methods=['DELETE'])
def disconnect_account(platform):
    """Disconnect a social media account"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        success = oauth_service.disconnect_account(user_id, platform)
        
        if success:
            return jsonify({'message': f'{platform} account disconnected successfully'})
        else:
            return jsonify({'error': 'Account not found or already disconnected'}), 404
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/social/profile/<platform>', methods=['GET'])
def get_platform_profile(platform):
    """Get user profile from a connected platform"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        profile = platform_api_service.get_user_profile(user_id, platform)
        return jsonify(profile)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/social/posts/<platform>', methods=['GET'])
def get_platform_posts(platform):
    """Get posts from a connected platform"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        limit = int(request.args.get('limit', 10))
        posts = platform_api_service.get_posts(user_id, platform, limit)
        return jsonify(posts)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/social/post/<platform>', methods=['POST'])
def create_platform_post(platform):
    """Create a post on a connected platform"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        content = request.get_json()
        
        if not content:
            return jsonify({'error': 'Post content is required'}), 400
            
        result = platform_api_service.create_post(user_id, platform, content)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/social/analytics/<platform>', methods=['GET'])
def get_platform_analytics(platform):
    """Get analytics from a connected platform"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        date_range = int(request.args.get('date_range', 30))
        analytics = platform_api_service.get_analytics(user_id, platform, date_range)
        return jsonify(analytics)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/social/unified-post', methods=['POST'])
def create_unified_post():
    """Create a post across multiple platforms simultaneously"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        data = request.get_json()
        
        platforms = data.get('platforms', [])
        content = data.get('content', {})
        
        if not platforms or not content:
            return jsonify({'error': 'Platforms and content are required'}), 400
            
        results = {}
        for platform in platforms:
            try:
                result = platform_api_service.create_post(user_id, platform, content)
                results[platform] = result
            except Exception as e:
                results[platform] = {'success': False, 'error': str(e)}
        
        return jsonify({'results': results})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Email Marketing Endpoints
@app.route('/api/email/campaigns', methods=['GET'])
def get_email_campaigns():
    """Get all email campaigns"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock data for demonstration
        campaigns = [
            {
                'id': '1',
                'name': 'Welcome Series - Week 1',
                'subject': 'Welcome to our community!',
                'content': 'Thank you for joining us. Here\'s what you can expect...',
                'recipients': 1250,
                'status': 'sent',
                'created_date': '2024-01-15T10:00:00Z',
                'send_date': '2024-01-15T14:00:00Z',
                'open_rate': 24.5,
                'click_rate': 3.2,
                'bounce_rate': 1.1,
                'unsubscribe_rate': 0.2
            },
            {
                'id': '2',
                'name': 'Product Update Newsletter',
                'subject': 'New features you\'ll love',
                'content': 'We\'ve been working hard on some exciting updates...',
                'recipients': 2100,
                'status': 'sent',
                'created_date': '2024-01-10T09:30:00Z',
                'send_date': '2024-01-12T10:00:00Z',
                'open_rate': 28.7,
                'click_rate': 4.1,
                'bounce_rate': 0.8,
                'unsubscribe_rate': 0.3
            },
            {
                'id': '3',
                'name': 'Holiday Special Offer',
                'subject': 'Limited time: 50% off everything!',
                'content': 'Don\'t miss out on our biggest sale of the year...',
                'recipients': 3200,
                'status': 'draft',
                'created_date': '2024-01-20T11:15:00Z'
            }
        ]
        
        return jsonify({'campaigns': campaigns})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/email/campaigns', methods=['POST'])
def create_email_campaign():
    """Create a new email campaign"""
    try:
        data = request.get_json()
        user_id = request.args.get('user_id', 'default_user')
        
        # Validate required fields
        required_fields = ['name', 'subject', 'content']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Create new campaign (mock implementation)
        new_campaign = {
            'id': str(len(data) + 4),  # Simple ID generation
            'name': data['name'],
            'subject': data['subject'],
            'content': data['content'],
            'recipients': 1500,  # Mock recipient count
            'status': 'sent' if data.get('send_immediately') else 'draft',
            'created_date': datetime.now().isoformat() + 'Z',
            'send_date': data.get('send_date') if not data.get('send_immediately') else datetime.now().isoformat() + 'Z'
        }
        
        # If sending immediately, add mock analytics
        if data.get('send_immediately'):
            new_campaign.update({
                'open_rate': 22.3,
                'click_rate': 2.8,
                'bounce_rate': 1.2,
                'unsubscribe_rate': 0.1
            })
        
        return jsonify(new_campaign), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/email/campaigns/<campaign_id>/send', methods=['POST'])
def send_email_campaign(campaign_id):
    """Send an email campaign"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock sending process
        result = {
            'success': True,
            'campaign_id': campaign_id,
            'status': 'sending',
            'message': 'Campaign is being sent to recipients',
            'estimated_completion': (datetime.now() + timedelta(minutes=30)).isoformat() + 'Z'
        }
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/email/campaigns/<campaign_id>', methods=['DELETE'])
def delete_email_campaign(campaign_id):
    """Delete an email campaign"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock deletion
        return jsonify({'success': True, 'message': 'Campaign deleted successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/email/analytics', methods=['GET'])
def get_email_analytics():
    """Get email marketing analytics"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock analytics data
        analytics = {
            'total_campaigns': 15,
            'total_sent': 45000,
            'avg_open_rate': 25.2,
            'avg_click_rate': 3.4,
            'total_subscribers': 5200,
            'recent_activity': [
                {
                    'campaign_name': 'Welcome Series - Week 1',
                    'action': 'Email Opened',
                    'timestamp': '2024-01-20T14:30:00Z',
                    'count': 156
                },
                {
                    'campaign_name': 'Product Update Newsletter',
                    'action': 'Link Clicked',
                    'timestamp': '2024-01-20T13:45:00Z',
                    'count': 42
                },
                {
                    'campaign_name': 'Holiday Special Offer',
                    'action': 'Email Sent',
                    'timestamp': '2024-01-20T10:00:00Z',
                    'count': 3200
                },
                {
                    'campaign_name': 'Welcome Series - Week 2',
                    'action': 'Email Opened',
                    'timestamp': '2024-01-19T16:20:00Z',
                    'count': 89
                },
                {
                    'campaign_name': 'Monthly Newsletter',
                    'action': 'Unsubscribed',
                    'timestamp': '2024-01-19T11:15:00Z',
                    'count': 8
                }
            ]
        }
        
        return jsonify(analytics)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Lead Generation Endpoints
@app.route('/api/leads/forms', methods=['GET'])
def get_lead_forms():
    """Get all lead generation forms"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock data for demonstration
        forms = [
            {
                'id': '1',
                'name': 'Newsletter Signup',
                'title': 'Subscribe to Our Newsletter',
                'description': 'Get the latest updates and insights delivered to your inbox',
                'fields': [
                    {'id': '1', 'type': 'text', 'label': 'Full Name', 'placeholder': 'Enter your name', 'required': True},
                    {'id': '2', 'type': 'email', 'label': 'Email Address', 'placeholder': 'Enter your email', 'required': True}
                ],
                'status': 'active',
                'created_date': '2024-01-15T10:00:00Z',
                'submissions': 245,
                'conversion_rate': 12.5,
                'embed_code': '<iframe src="https://forms.example.com/newsletter" width="100%" height="400"></iframe>',
                'landing_page_url': 'https://yoursite.com/forms/newsletter'
            },
            {
                'id': '2',
                'name': 'Contact Form',
                'title': 'Get in Touch',
                'description': 'We\'d love to hear from you. Send us a message!',
                'fields': [
                    {'id': '1', 'type': 'text', 'label': 'Name', 'placeholder': 'Your name', 'required': True},
                    {'id': '2', 'type': 'email', 'label': 'Email', 'placeholder': 'Your email', 'required': True},
                    {'id': '3', 'type': 'phone', 'label': 'Phone', 'placeholder': 'Your phone number', 'required': False},
                    {'id': '4', 'type': 'textarea', 'label': 'Message', 'placeholder': 'Your message', 'required': True}
                ],
                'status': 'active',
                'created_date': '2024-01-10T09:30:00Z',
                'submissions': 89,
                'conversion_rate': 8.3,
                'embed_code': '<iframe src="https://forms.example.com/contact" width="100%" height="500"></iframe>',
                'landing_page_url': 'https://yoursite.com/forms/contact'
            },
            {
                'id': '3',
                'name': 'Free Trial Signup',
                'title': 'Start Your Free Trial',
                'description': 'Try our platform free for 14 days',
                'fields': [
                    {'id': '1', 'type': 'text', 'label': 'Company Name', 'placeholder': 'Your company', 'required': True},
                    {'id': '2', 'type': 'text', 'label': 'Full Name', 'placeholder': 'Your name', 'required': True},
                    {'id': '3', 'type': 'email', 'label': 'Work Email', 'placeholder': 'Your work email', 'required': True},
                    {'id': '4', 'type': 'select', 'label': 'Company Size', 'required': True, 'options': ['1-10', '11-50', '51-200', '200+']}
                ],
                'status': 'draft',
                'created_date': '2024-01-20T11:15:00Z',
                'submissions': 0,
                'conversion_rate': 0,
                'embed_code': '<iframe src="https://forms.example.com/trial" width="100%" height="450"></iframe>',
                'landing_page_url': 'https://yoursite.com/forms/trial'
            }
        ]
        
        return jsonify({'forms': forms})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/leads/forms', methods=['POST'])
def create_lead_form():
    """Create a new lead generation form"""
    try:
        data = request.get_json()
        user_id = request.args.get('user_id', 'default_user')
        
        # Validate required fields
        required_fields = ['name', 'title', 'fields']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Create new form (mock implementation)
        new_form = {
            'id': str(len(data) + 4),  # Simple ID generation
            'name': data['name'],
            'title': data['title'],
            'description': data.get('description', ''),
            'fields': data['fields'],
            'status': 'active',
            'created_date': datetime.now().isoformat() + 'Z',
            'submissions': 0,
            'conversion_rate': 0,
            'embed_code': f'<iframe src="https://forms.example.com/{data["name"].lower().replace(" ", "-")}" width="100%" height="400"></iframe>',
            'landing_page_url': f'https://yoursite.com/forms/{data["name"].lower().replace(" ", "-")}'
        }
        
        return jsonify(new_form), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/leads/forms/<form_id>', methods=['DELETE'])
def delete_lead_form(form_id):
    """Delete a lead generation form"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock deletion
        return jsonify({'success': True, 'message': 'Form deleted successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/leads/forms/<form_id>/status', methods=['PUT'])
def update_form_status(form_id):
    """Update form status (active/inactive)"""
    try:
        data = request.get_json()
        user_id = request.args.get('user_id', 'default_user')
        
        status = data.get('status')
        if status not in ['active', 'inactive']:
            return jsonify({'error': 'Invalid status'}), 400
        
        # Mock status update
        return jsonify({'success': True, 'status': status})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/leads/submissions', methods=['GET'])
def get_lead_submissions():
    """Get all lead submissions"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock submissions data
        submissions = [
            {
                'id': '1',
                'form_id': '1',
                'form_name': 'Newsletter Signup',
                'submitted_date': '2024-01-20T14:30:00Z',
                'data': {
                    'name': 'John Smith',
                    'email': 'john.smith@example.com'
                },
                'source': 'Website',
                'status': 'new'
            },
            {
                'id': '2',
                'form_id': '2',
                'form_name': 'Contact Form',
                'submitted_date': '2024-01-20T13:45:00Z',
                'data': {
                    'name': 'Sarah Johnson',
                    'email': 'sarah.j@company.com',
                    'phone': '+1-555-0123',
                    'message': 'Interested in your services'
                },
                'source': 'Landing Page',
                'status': 'contacted'
            },
            {
                'id': '3',
                'form_id': '1',
                'form_name': 'Newsletter Signup',
                'submitted_date': '2024-01-20T12:15:00Z',
                'data': {
                    'name': 'Mike Davis',
                    'email': 'mike.davis@email.com'
                },
                'source': 'Social Media',
                'status': 'qualified'
            },
            {
                'id': '4',
                'form_id': '2',
                'form_name': 'Contact Form',
                'submitted_date': '2024-01-19T16:20:00Z',
                'data': {
                    'name': 'Lisa Chen',
                    'email': 'lisa.chen@startup.io',
                    'phone': '+1-555-0456',
                    'message': 'Looking for enterprise solution'
                },
                'source': 'Google Ads',
                'status': 'converted'
            }
        ]
        
        return jsonify({'submissions': submissions})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/leads/analytics', methods=['GET'])
def get_lead_analytics():
    """Get lead generation analytics"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock analytics data
        analytics = {
            'total_forms': 8,
            'total_submissions': 334,
            'avg_conversion_rate': 9.2,
            'total_leads': 334,
            'recent_submissions': [
                {
                    'id': '1',
                    'form_id': '1',
                    'form_name': 'Newsletter Signup',
                    'submitted_date': '2024-01-20T14:30:00Z',
                    'data': {'name': 'John Smith', 'email': 'john.smith@example.com'},
                    'source': 'Website',
                    'status': 'new'
                },
                {
                    'id': '2',
                    'form_id': '2',
                    'form_name': 'Contact Form',
                    'submitted_date': '2024-01-20T13:45:00Z',
                    'data': {'name': 'Sarah Johnson', 'email': 'sarah.j@company.com'},
                    'source': 'Landing Page',
                    'status': 'contacted'
                }
            ],
            'top_performing_forms': [
                {
                    'form_name': 'Newsletter Signup',
                    'submissions': 245,
                    'conversion_rate': 12.5
                },
                {
                    'form_name': 'Contact Form',
                    'submissions': 89,
                    'conversion_rate': 8.3
                },
                {
                    'form_name': 'Free eBook Download',
                    'submissions': 156,
                    'conversion_rate': 15.2
                },
                {
                    'form_name': 'Webinar Registration',
                    'submissions': 78,
                    'conversion_rate': 6.8
                }
            ]
        }
        
        return jsonify(analytics)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Paid Advertising Endpoints
@app.route('/api/ads/campaigns', methods=['GET'])
def get_ad_campaigns():
    """Get all advertising campaigns"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock campaigns data
        campaigns = [
            {
                'id': '1',
                'name': 'Brand Awareness Campaign',
                'platform': 'google',
                'status': 'active',
                'budget': 50.0,
                'spent': 42.30,
                'impressions': 15420,
                'clicks': 234,
                'conversions': 12,
                'ctr': 1.52,
                'cpc': 0.18,
                'roas': 3.2,
                'created_date': '2024-01-15T10:00:00Z',
                'end_date': '2024-02-15T10:00:00Z'
            },
            {
                'id': '2',
                'name': 'Lead Generation - Facebook',
                'platform': 'facebook',
                'status': 'active',
                'budget': 75.0,
                'spent': 68.90,
                'impressions': 22100,
                'clicks': 445,
                'conversions': 28,
                'ctr': 2.01,
                'cpc': 0.15,
                'roas': 4.1,
                'created_date': '2024-01-10T09:30:00Z',
                'end_date': '2024-02-10T09:30:00Z'
            },
            {
                'id': '3',
                'name': 'Product Promotion',
                'platform': 'google',
                'status': 'paused',
                'budget': 100.0,
                'spent': 89.45,
                'impressions': 18750,
                'clicks': 312,
                'conversions': 18,
                'ctr': 1.66,
                'cpc': 0.29,
                'roas': 2.8,
                'created_date': '2024-01-08T14:15:00Z',
                'end_date': '2024-02-08T14:15:00Z'
            },
            {
                'id': '4',
                'name': 'Retargeting Campaign',
                'platform': 'facebook',
                'status': 'draft',
                'budget': 30.0,
                'spent': 0.0,
                'impressions': 0,
                'clicks': 0,
                'conversions': 0,
                'ctr': 0.0,
                'cpc': 0.0,
                'roas': 0.0,
                'created_date': '2024-01-20T11:45:00Z'
            }
        ]
        
        return jsonify({'campaigns': campaigns})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ads/campaigns', methods=['POST'])
def create_ad_campaign():
    """Create a new advertising campaign"""
    try:
        data = request.get_json()
        user_id = request.args.get('user_id', 'default_user')
        
        # Validate required fields
        required_fields = ['name', 'platform', 'budget']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Create new campaign (mock implementation)
        new_campaign = {
            'id': str(len(data) + 5),  # Simple ID generation
            'name': data['name'],
            'platform': data['platform'],
            'status': 'draft',
            'budget': float(data['budget']),
            'spent': 0.0,
            'impressions': 0,
            'clicks': 0,
            'conversions': 0,
            'ctr': 0.0,
            'cpc': 0.0,
            'roas': 0.0,
            'created_date': datetime.now().isoformat() + 'Z',
            'objective': data.get('objective', ''),
            'target_audience': data.get('target_audience', ''),
            'keywords': data.get('keywords', ''),
            'ad_copy': data.get('ad_copy', '')
        }
        
        return jsonify(new_campaign), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ads/campaigns/<campaign_id>', methods=['DELETE'])
def delete_ad_campaign(campaign_id):
    """Delete an advertising campaign"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock deletion
        return jsonify({'success': True, 'message': 'Campaign deleted successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ads/campaigns/<campaign_id>/pause', methods=['POST'])
def pause_ad_campaign(campaign_id):
    """Pause an advertising campaign"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock pause
        return jsonify({'success': True, 'status': 'paused'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ads/campaigns/<campaign_id>/resume', methods=['POST'])
def resume_ad_campaign(campaign_id):
    """Resume an advertising campaign"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock resume
        return jsonify({'success': True, 'status': 'active'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ads/accounts', methods=['GET'])
def get_ad_accounts():
    """Get connected advertising accounts"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock accounts data
        accounts = [
            {
                'id': '1',
                'platform': 'google',
                'name': 'My Google Ads Account',
                'status': 'connected',
                'currency': 'USD',
                'balance': 1250.75
            },
            {
                'id': '2',
                'platform': 'facebook',
                'name': 'My Facebook Ads Account',
                'status': 'connected',
                'currency': 'USD',
                'balance': 890.50
            }
        ]
        
        return jsonify({'accounts': accounts})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ads/accounts/connect', methods=['POST'])
def connect_ad_account():
    """Connect an advertising account"""
    try:
        data = request.get_json()
        user_id = request.args.get('user_id', 'default_user')
        platform = data.get('platform')
        
        if platform not in ['google', 'facebook']:
            return jsonify({'error': 'Invalid platform'}), 400
        
        # Mock connection process
        new_account = {
            'id': str(len(data) + 3),
            'platform': platform,
            'name': f'My {platform.title()} Ads Account',
            'status': 'connected',
            'currency': 'USD',
            'balance': 1000.0
        }
        
        return jsonify(new_account), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ads/analytics', methods=['GET'])
def get_ads_analytics():
    """Get advertising analytics"""
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock analytics data
        analytics = {
            'total_campaigns': 12,
            'total_spend': 2456.78,
            'total_impressions': 145670,
            'total_clicks': 3421,
            'total_conversions': 156,
            'avg_ctr': 2.35,
            'avg_cpc': 0.72,
            'avg_roas': 3.8,
            'spend_by_platform': [
                {
                    'platform': 'Google Ads',
                    'spend': 1456.78,
                    'percentage': 59.3
                },
                {
                    'platform': 'Facebook Ads',
                    'spend': 1000.00,
                    'percentage': 40.7
                }
            ],
            'performance_trend': [
                {
                    'date': '2024-01-15',
                    'spend': 245.50,
                    'conversions': 12,
                    'roas': 3.2
                },
                {
                    'date': '2024-01-16',
                    'spend': 289.30,
                    'conversions': 15,
                    'roas': 3.8
                },
                {
                    'date': '2024-01-17',
                    'spend': 312.75,
                    'conversions': 18,
                    'roas': 4.1
                },
                {
                    'date': '2024-01-18',
                    'spend': 298.45,
                    'conversions': 14,
                    'roas': 3.6
                },
                {
                    'date': '2024-01-19',
                    'spend': 334.20,
                    'conversions': 21,
                    'roas': 4.3
                },
                {
                    'date': '2024-01-20',
                    'spend': 276.90,
                    'conversions': 16,
                    'roas': 3.9
                }
            ]
        }
        
        return jsonify(analytics)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Content Marketing Endpoints
@app.route('/api/content/items', methods=['GET'])
def get_content_items():
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock content items data
        content_items = [
            {
                'id': 'content_1',
                'title': 'Complete Guide to Social Media Marketing',
                'type': 'blog',
                'status': 'published',
                'author': 'Marketing Team',
                'published_date': '2024-01-15T10:00:00Z',
                'platform': ['Website', 'LinkedIn'],
                'tags': ['social media', 'marketing', 'strategy'],
                'views': 15420,
                'engagement': 892,
                'shares': 156,
                'description': 'A comprehensive guide covering all aspects of social media marketing for businesses.'
            },
            {
                'id': 'content_2',
                'title': 'Email Marketing Best Practices Video Series',
                'type': 'video',
                'status': 'scheduled',
                'author': 'Content Creator',
                'scheduled_date': '2024-01-25T14:00:00Z',
                'platform': ['YouTube', 'Website'],
                'tags': ['email marketing', 'video', 'tutorial'],
                'views': 0,
                'engagement': 0,
                'shares': 0,
                'description': 'A 5-part video series covering email marketing strategies and best practices.'
            },
            {
                'id': 'content_3',
                'title': 'Marketing Automation Podcast Episode',
                'type': 'podcast',
                'status': 'draft',
                'author': 'Podcast Host',
                'platform': ['Spotify', 'Apple Podcasts'],
                'tags': ['automation', 'podcast', 'marketing'],
                'views': 0,
                'engagement': 0,
                'shares': 0,
                'description': 'Discussion about the latest trends in marketing automation and AI.'
            },
            {
                'id': 'content_4',
                'title': 'Content Marketing ROI Infographic',
                'type': 'infographic',
                'status': 'published',
                'author': 'Design Team',
                'published_date': '2024-01-10T09:00:00Z',
                'platform': ['Instagram', 'Pinterest', 'Website'],
                'tags': ['infographic', 'roi', 'content marketing'],
                'views': 8750,
                'engagement': 445,
                'shares': 89,
                'description': 'Visual representation of content marketing ROI statistics and trends.'
            },
            {
                'id': 'content_5',
                'title': 'Weekly Social Media Tips',
                'type': 'social',
                'status': 'published',
                'author': 'Social Media Manager',
                'published_date': '2024-01-20T12:00:00Z',
                'platform': ['Twitter', 'LinkedIn', 'Facebook'],
                'tags': ['social media', 'tips', 'weekly'],
                'views': 3200,
                'engagement': 180,
                'shares': 45,
                'description': 'Weekly tips and tricks for effective social media management.'
            }
        ]
        
        return jsonify({'content': content_items})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/content/items', methods=['POST'])
def create_content_item():
    try:
        user_id = request.args.get('user_id', 'default_user')
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['title', 'type', 'description']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Mock content creation
        new_content = {
            'id': f"content_{len(data.get('title', '')) + random.randint(1000, 9999)}",
            'title': data['title'],
            'type': data['type'],
            'status': 'scheduled' if data.get('scheduled_date') else 'draft',
            'author': data.get('author', 'Current User'),
            'scheduled_date': data.get('scheduled_date'),
            'platform': data.get('platform', []),
            'tags': data.get('tags', []),
            'views': 0,
            'engagement': 0,
            'shares': 0,
            'description': data['description']
        }
        
        return jsonify(new_content), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/content/items/<content_id>', methods=['DELETE'])
def delete_content_item(content_id):
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock deletion
        return jsonify({'message': f'Content {content_id} deleted successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/content/items/<content_id>/publish', methods=['POST'])
def publish_content_item(content_id):
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock publishing
        return jsonify({'message': f'Content {content_id} published successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/content/items/<content_id>/schedule', methods=['POST'])
def schedule_content_item(content_id):
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock scheduling
        return jsonify({'message': f'Content {content_id} scheduled successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/content/items/<content_id>/archive', methods=['POST'])
def archive_content_item(content_id):
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock archiving
        return jsonify({'message': f'Content {content_id} archived successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/content/calendar', methods=['GET'])
def get_content_calendar():
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock calendar data
        calendar_data = [
            {
                'date': '2024-01-25',
                'content': [
                    {
                        'id': 'content_2',
                        'title': 'Email Marketing Best Practices Video Series',
                        'type': 'video',
                        'status': 'scheduled',
                        'platform': ['YouTube', 'Website']
                    }
                ]
            },
            {
                'date': '2024-01-28',
                'content': [
                    {
                        'id': 'content_6',
                        'title': 'Monthly Newsletter',
                        'type': 'blog',
                        'status': 'scheduled',
                        'platform': ['Email', 'Website']
                    },
                    {
                        'id': 'content_7',
                        'title': 'Product Demo Video',
                        'type': 'video',
                        'status': 'scheduled',
                        'platform': ['YouTube', 'LinkedIn']
                    }
                ]
            },
            {
                'date': '2024-02-01',
                'content': [
                    {
                        'id': 'content_8',
                        'title': 'Industry Trends Infographic',
                        'type': 'infographic',
                        'status': 'scheduled',
                        'platform': ['Instagram', 'Twitter']
                    }
                ]
            }
        ]
        
        return jsonify({'calendar': calendar_data})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/content/analytics', methods=['GET'])
def get_content_analytics():
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock analytics data
        analytics = {
            'total_content': 25,
            'published_this_month': 8,
            'total_views': 45670,
            'total_engagement': 2340,
            'avg_engagement_rate': 5.2,
            'top_performing_content': [
                {
                    'id': 'content_1',
                    'title': 'Complete Guide to Social Media Marketing',
                    'type': 'blog',
                    'views': 15420,
                    'engagement': 892,
                    'shares': 156
                },
                {
                    'id': 'content_4',
                    'title': 'Content Marketing ROI Infographic',
                    'type': 'infographic',
                    'views': 8750,
                    'engagement': 445,
                    'shares': 89
                },
                {
                    'id': 'content_5',
                    'title': 'Weekly Social Media Tips',
                    'type': 'social',
                    'views': 3200,
                    'engagement': 180,
                    'shares': 45
                }
            ],
            'content_by_type': [
                {'type': 'Blog Posts', 'count': 12, 'percentage': 48.0},
                {'type': 'Videos', 'count': 6, 'percentage': 24.0},
                {'type': 'Social Media', 'count': 4, 'percentage': 16.0},
                {'type': 'Infographics', 'count': 2, 'percentage': 8.0},
                {'type': 'Podcasts', 'count': 1, 'percentage': 4.0}
            ],
            'performance_trend': [
                {'date': '2024-01-01', 'views': 1200, 'engagement': 85},
                {'date': '2024-01-08', 'views': 1850, 'engagement': 125},
                {'date': '2024-01-15', 'views': 2400, 'engagement': 180},
                {'date': '2024-01-22', 'views': 1950, 'engagement': 145}
            ]
        }
        
        return jsonify(analytics)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Marketing Automation Endpoints
@app.route('/api/automation/workflows', methods=['GET'])
def get_automation_workflows():
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock workflows data
        workflows = [
            {
                'id': 'workflow_1',
                'name': 'Welcome Email Series',
                'description': 'Automated welcome sequence for new subscribers',
                'status': 'active',
                'trigger_type': 'form_submission',
                'steps': [
                    {'id': 'step_1', 'type': 'trigger', 'name': 'Form Submitted', 'description': 'User submits newsletter form'},
                    {'id': 'step_2', 'type': 'delay', 'name': 'Wait 1 hour', 'description': 'Delay before first email'},
                    {'id': 'step_3', 'type': 'action', 'name': 'Send Welcome Email', 'description': 'Send personalized welcome email'},
                    {'id': 'step_4', 'type': 'delay', 'name': 'Wait 3 days', 'description': 'Delay before second email'},
                    {'id': 'step_5', 'type': 'action', 'name': 'Send Tips Email', 'description': 'Send helpful tips and resources'}
                ],
                'created_date': '2024-01-10T09:00:00Z',
                'last_run': '2024-01-22T14:30:00Z',
                'total_runs': 1250,
                'success_rate': 94.5,
                'conversion_rate': 12.8
            },
            {
                'id': 'workflow_2',
                'name': 'Lead Nurturing Campaign',
                'description': 'Nurture leads based on engagement and behavior',
                'status': 'active',
                'trigger_type': 'tag_added',
                'steps': [
                    {'id': 'step_1', 'type': 'trigger', 'name': 'Lead Tag Added', 'description': 'Lead is tagged as qualified'},
                    {'id': 'step_2', 'type': 'condition', 'name': 'Check Engagement', 'description': 'Check if lead has opened recent emails'},
                    {'id': 'step_3', 'type': 'action', 'name': 'Send Case Study', 'description': 'Send relevant case study'},
                    {'id': 'step_4', 'type': 'delay', 'name': 'Wait 1 week', 'description': 'Wait for engagement'},
                    {'id': 'step_5', 'type': 'action', 'name': 'Schedule Sales Call', 'description': 'Trigger sales team notification'}
                ],
                'created_date': '2024-01-05T11:00:00Z',
                'last_run': '2024-01-22T16:45:00Z',
                'total_runs': 890,
                'success_rate': 87.2,
                'conversion_rate': 18.5
            },
            {
                'id': 'workflow_3',
                'name': 'Re-engagement Campaign',
                'description': 'Win back inactive subscribers',
                'status': 'paused',
                'trigger_type': 'date_based',
                'steps': [
                    {'id': 'step_1', 'type': 'trigger', 'name': '30 Days Inactive', 'description': 'User inactive for 30 days'},
                    {'id': 'step_2', 'type': 'action', 'name': 'Send Re-engagement Email', 'description': 'Send "We miss you" email'},
                    {'id': 'step_3', 'type': 'delay', 'name': 'Wait 1 week', 'description': 'Wait for response'},
                    {'id': 'step_4', 'type': 'condition', 'name': 'Check Response', 'description': 'Check if user engaged'},
                    {'id': 'step_5', 'type': 'action', 'name': 'Send Special Offer', 'description': 'Send discount or special content'}
                ],
                'created_date': '2024-01-15T13:00:00Z',
                'last_run': '2024-01-20T10:15:00Z',
                'total_runs': 456,
                'success_rate': 76.8,
                'conversion_rate': 8.3
            },
            {
                'id': 'workflow_4',
                'name': 'Product Launch Sequence',
                'description': 'Announce new product to segmented audience',
                'status': 'draft',
                'trigger_type': 'page_visit',
                'steps': [
                    {'id': 'step_1', 'type': 'trigger', 'name': 'Product Page Visit', 'description': 'User visits product page'},
                    {'id': 'step_2', 'type': 'delay', 'name': 'Wait 2 hours', 'description': 'Delay for consideration'},
                    {'id': 'step_3', 'type': 'action', 'name': 'Send Product Info', 'description': 'Send detailed product information'},
                    {'id': 'step_4', 'type': 'delay', 'name': 'Wait 2 days', 'description': 'Wait for engagement'},
                    {'id': 'step_5', 'type': 'action', 'name': 'Send Demo Invite', 'description': 'Invite to product demo'}
                ],
                'created_date': '2024-01-20T15:00:00Z',
                'last_run': '',
                'total_runs': 0,
                'success_rate': 0,
                'conversion_rate': 0
            }
        ]
        
        return jsonify({'workflows': workflows})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/automation/workflows', methods=['POST'])
def create_automation_workflow():
    try:
        user_id = request.args.get('user_id', 'default_user')
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'description', 'trigger_type']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Mock workflow creation
        new_workflow = {
            'id': f"workflow_{len(data.get('name', '')) + random.randint(1000, 9999)}",
            'name': data['name'],
            'description': data['description'],
            'status': 'draft',
            'trigger_type': data['trigger_type'],
            'steps': data.get('steps', []),
            'created_date': datetime.now().isoformat() + 'Z',
            'last_run': '',
            'total_runs': 0,
            'success_rate': 0,
            'conversion_rate': 0
        }
        
        return jsonify(new_workflow), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/automation/workflows/<workflow_id>', methods=['DELETE'])
def delete_automation_workflow(workflow_id):
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock deletion
        return jsonify({'message': f'Workflow {workflow_id} deleted successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/automation/workflows/<workflow_id>/start', methods=['POST'])
def start_automation_workflow(workflow_id):
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock workflow start
        return jsonify({'message': f'Workflow {workflow_id} started successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/automation/workflows/<workflow_id>/pause', methods=['POST'])
def pause_automation_workflow(workflow_id):
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock workflow pause
        return jsonify({'message': f'Workflow {workflow_id} paused successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/automation/workflows/<workflow_id>/stop', methods=['POST'])
def stop_automation_workflow(workflow_id):
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock workflow stop
        return jsonify({'message': f'Workflow {workflow_id} stopped successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/automation/stats', methods=['GET'])
def get_automation_stats():
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock automation statistics
        stats = {
            'total_workflows': 12,
            'active_workflows': 8,
            'total_executions': 15420,
            'avg_conversion_rate': 14.2,
            'leads_generated': 2180,
            'emails_sent': 45670,
            'recent_activity': [
                {
                    'workflow_name': 'Welcome Email Series',
                    'action': 'Email sent to new subscriber',
                    'timestamp': '2024-01-22T16:30:00Z',
                    'status': 'success'
                },
                {
                    'workflow_name': 'Lead Nurturing Campaign',
                    'action': 'Case study sent to qualified lead',
                    'timestamp': '2024-01-22T16:15:00Z',
                    'status': 'success'
                },
                {
                    'workflow_name': 'Re-engagement Campaign',
                    'action': 'Re-engagement email sent',
                    'timestamp': '2024-01-22T15:45:00Z',
                    'status': 'failed'
                },
                {
                    'workflow_name': 'Welcome Email Series',
                    'action': 'Welcome email sent',
                    'timestamp': '2024-01-22T15:30:00Z',
                    'status': 'success'
                },
                {
                    'workflow_name': 'Lead Nurturing Campaign',
                    'action': 'Sales call scheduled',
                    'timestamp': '2024-01-22T15:00:00Z',
                    'status': 'success'
                }
            ],
            'performance_metrics': [
                {
                    'workflow_id': 'workflow_1',
                    'workflow_name': 'Welcome Email Series',
                    'executions': 1250,
                    'conversion_rate': 12.8,
                    'revenue_generated': 15600
                },
                {
                    'workflow_id': 'workflow_2',
                    'workflow_name': 'Lead Nurturing Campaign',
                    'executions': 890,
                    'conversion_rate': 18.5,
                    'revenue_generated': 28900
                },
                {
                    'workflow_id': 'workflow_3',
                    'workflow_name': 'Re-engagement Campaign',
                    'executions': 456,
                    'conversion_rate': 8.3,
                    'revenue_generated': 4200
                }
            ]
        }
        
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ===== GEO-LOCATION & LOCAL SEO ENDPOINTS =====

@app.route('/api/geo/locations', methods=['GET'])
def get_locations():
    """Get all locations"""
    try:
        locations = geo_service.get_locations()
        return jsonify({
            'success': True,
            'locations': locations,
            'total': len(locations)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/geo/locations', methods=['POST'])
def add_location():
    """Add a new location"""
    try:
        data = request.get_json()
        name = data.get('name')
        address = data.get('address')
        
        if not name or not address:
            return jsonify({'success': False, 'error': 'Name and address are required'}), 400
        
        result = geo_service.add_location(name, address)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/geo/locations/<int:location_id>/rankings', methods=['GET'])
def get_local_rankings(location_id):
    """Get local rankings for a location"""
    try:
        days = request.args.get('days', 30, type=int)
        rankings = geo_service.get_local_rankings(location_id, days)
        return jsonify({
            'success': True,
            'rankings': rankings,
            'location_id': location_id,
            'period_days': days
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/geo/locations/<int:location_id>/rankings', methods=['POST'])
def track_local_ranking(location_id):
    """Track a local ranking"""
    try:
        data = request.get_json()
        keyword = data.get('keyword')
        position = data.get('position')
        search_volume = data.get('search_volume', 0)
        local_pack_position = data.get('local_pack_position')
        
        if not keyword or position is None:
            return jsonify({'success': False, 'error': 'Keyword and position are required'}), 400
        
        result = geo_service.track_local_ranking(
            location_id, keyword, position, search_volume, local_pack_position
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/geo/locations/<int:location_id>/competitors', methods=['GET'])
def get_local_competitors(location_id):
    """Get local competitors for a location"""
    try:
        radius = request.args.get('radius', 10.0, type=float)
        competitors = geo_service.find_local_competitors(location_id, radius)
        return jsonify({
            'success': True,
            'competitors': competitors,
            'location_id': location_id,
            'radius_km': radius
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/geo/locations/<int:location_id>/keywords/suggestions', methods=['GET'])
def get_local_keyword_suggestions(location_id):
    """Get local keyword suggestions"""
    try:
        business_type = request.args.get('business_type', 'business')
        suggestions = geo_service.get_local_search_suggestions(location_id, business_type)
        return jsonify({
            'success': True,
            'suggestions': suggestions,
            'location_id': location_id,
            'business_type': business_type
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/geo/locations/<int:location_id>/performance', methods=['GET'])
def get_local_seo_performance(location_id):
    """Get local SEO performance analysis"""
    try:
        performance = geo_service.analyze_local_seo_performance(location_id)
        return jsonify({
            'success': True,
            'performance': performance,
            'location_id': location_id
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/geo/locations/<int:location_id>/dashboard', methods=['GET'])
def get_geo_dashboard(location_id):
    """Get comprehensive geo analytics dashboard"""
    try:
        dashboard_data = geo_service.get_geo_analytics_dashboard(location_id)
        return jsonify({
            'success': True,
            'dashboard': dashboard_data,
            'location_id': location_id
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

# Analytics and Reporting Endpoints
@app.route('/api/analytics/overview', methods=['GET'])
def get_analytics_overview():
    try:
        user_id = request.args.get('user_id', 'default_user')
        period = request.args.get('period', '30d')
        
        # Mock analytics overview data
        overview_data = {
            'overview': {
                'totalVisitors': 125430,
                'totalConversions': 3240,
                'totalRevenue': 89650,
                'avgSessionDuration': '3m 42s',
                'bounceRate': 34.2,
                'conversionRate': 2.58
            },
            'traffic': {
                'organic': 45230,
                'paid': 28940,
                'social': 18650,
                'direct': 15420,
                'referral': 12890,
                'email': 4300
            },
            'campaigns': [
                {
                    'id': 'camp_1',
                    'name': 'Summer Sale Campaign',
                    'type': 'Google Ads',
                    'impressions': 245000,
                    'clicks': 12300,
                    'conversions': 456,
                    'spend': 8900,
                    'roi': 145.2,
                    'status': 'active'
                },
                {
                    'id': 'camp_2',
                    'name': 'Brand Awareness Drive',
                    'type': 'Facebook Ads',
                    'impressions': 189000,
                    'clicks': 8900,
                    'conversions': 234,
                    'spend': 5600,
                    'roi': 89.4,
                    'status': 'active'
                },
                {
                    'id': 'camp_3',
                    'name': 'Product Launch',
                    'type': 'LinkedIn Ads',
                    'impressions': 67000,
                    'clicks': 3400,
                    'conversions': 123,
                    'spend': 3200,
                    'roi': 67.8,
                    'status': 'paused'
                },
                {
                    'id': 'camp_4',
                    'name': 'Retargeting Campaign',
                    'type': 'Google Ads',
                    'impressions': 156000,
                    'clicks': 9800,
                    'conversions': 567,
                    'spend': 4500,
                    'roi': 234.6,
                    'status': 'active'
                },
                {
                    'id': 'camp_5',
                    'name': 'Holiday Promotion',
                    'type': 'Facebook Ads',
                    'impressions': 298000,
                    'clicks': 15600,
                    'conversions': 789,
                    'spend': 12000,
                    'roi': 178.9,
                    'status': 'completed'
                }
            ],
            'reports': [
                {
                    'id': 'report_1',
                    'name': 'Monthly Traffic Report - January 2024',
                    'type': 'Traffic Analysis',
                    'lastGenerated': '2024-01-22T10:30:00Z',
                    'status': 'ready',
                    'size': '2.4 MB'
                },
                {
                    'id': 'report_2',
                    'name': 'Conversion Funnel Analysis',
                    'type': 'Conversion Report',
                    'lastGenerated': '2024-01-21T14:15:00Z',
                    'status': 'ready',
                    'size': '1.8 MB'
                },
                {
                    'id': 'report_3',
                    'name': 'Campaign Performance Summary',
                    'type': 'Campaign Report',
                    'lastGenerated': '2024-01-22T09:00:00Z',
                    'status': 'generating',
                    'size': 'Pending'
                },
                {
                    'id': 'report_4',
                    'name': 'SEO Performance Report',
                    'type': 'SEO Analysis',
                    'lastGenerated': '2024-01-20T16:45:00Z',
                    'status': 'ready',
                    'size': '3.1 MB'
                },
                {
                    'id': 'report_5',
                    'name': 'Social Media Analytics',
                    'type': 'Social Report',
                    'lastGenerated': '2024-01-19T11:20:00Z',
                    'status': 'failed',
                    'size': 'N/A'
                }
            ]
        }
        
        return jsonify(overview_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analytics/reports', methods=['POST'])
def generate_analytics_report():
    try:
        user_id = request.args.get('user_id', 'default_user')
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['type', 'period']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Mock report generation
        report_names = {
            'traffic': 'Traffic Analysis Report',
            'conversion': 'Conversion Funnel Report',
            'campaign': 'Campaign Performance Report',
            'revenue': 'Revenue Analysis Report',
            'seo': 'SEO Performance Report',
            'social': 'Social Media Analytics Report'
        }
        
        new_report = {
            'id': f"report_{len(data.get('type', '')) + random.randint(1000, 9999)}",
            'name': f"{report_names.get(data['type'], 'Custom Report')} - {datetime.now().strftime('%B %Y')}",
            'type': data['type'].title() + ' Report',
            'lastGenerated': datetime.now().isoformat() + 'Z',
            'status': 'generating',
            'size': 'Pending',
            'format': data.get('format', 'pdf'),
            'period': data['period']
        }
        
        return jsonify(new_report), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analytics/reports/<report_id>/download', methods=['GET'])
def download_analytics_report(report_id):
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock report download
        return jsonify({
            'message': f'Report {report_id} download initiated',
            'download_url': f'/downloads/reports/{report_id}.pdf',
            'expires_at': (datetime.now() + timedelta(hours=24)).isoformat() + 'Z'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analytics/metrics', methods=['GET'])
def get_analytics_metrics():
    try:
        user_id = request.args.get('user_id', 'default_user')
        metric_type = request.args.get('type', 'traffic')
        period = request.args.get('period', '30d')
        
        # Mock metrics data based on type
        if metric_type == 'traffic':
            metrics = {
                'labels': ['Week 1', 'Week 2', 'Week 3', 'Week 4'],
                'datasets': [
                    {
                        'label': 'Organic Traffic',
                        'data': [12500, 13200, 14100, 15300],
                        'color': '#10B981'
                    },
                    {
                        'label': 'Paid Traffic',
                        'data': [8900, 9400, 8700, 9800],
                        'color': '#3B82F6'
                    },
                    {
                        'label': 'Social Traffic',
                        'data': [4200, 4800, 5100, 4900],
                        'color': '#8B5CF6'
                    }
                ]
            }
        elif metric_type == 'conversion':
            metrics = {
                'labels': ['Landing Page', 'Product View', 'Add to Cart', 'Checkout', 'Purchase'],
                'datasets': [
                    {
                        'label': 'Conversion Funnel',
                        'data': [100, 65, 45, 32, 28],
                        'color': '#F59E0B'
                    }
                ]
            }
        elif metric_type == 'revenue':
            metrics = {
                'labels': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                'datasets': [
                    {
                        'label': 'Revenue',
                        'data': [45000, 52000, 48000, 61000, 58000, 67000],
                        'color': '#EF4444'
                    },
                    {
                        'label': 'Profit',
                        'data': [18000, 21000, 19000, 24000, 23000, 27000],
                        'color': '#10B981'
                    }
                ]
            }
        else:
            metrics = {
                'labels': ['Data Point 1', 'Data Point 2', 'Data Point 3'],
                'datasets': [
                    {
                        'label': 'Generic Metric',
                        'data': [100, 150, 120],
                        'color': '#6B7280'
                    }
                ]
            }
        
        return jsonify(metrics)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analytics/dashboard', methods=['GET'])
def get_analytics_dashboard():
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock dashboard data
        dashboard_data = {
            'kpis': [
                {
                    'name': 'Total Revenue',
                    'value': 89650,
                    'change': 12.5,
                    'trend': 'up',
                    'format': 'currency'
                },
                {
                    'name': 'Conversion Rate',
                    'value': 2.58,
                    'change': -0.3,
                    'trend': 'down',
                    'format': 'percentage'
                },
                {
                    'name': 'Average Order Value',
                    'value': 127.45,
                    'change': 8.2,
                    'trend': 'up',
                    'format': 'currency'
                },
                {
                    'name': 'Customer Lifetime Value',
                    'value': 456.78,
                    'change': 15.7,
                    'trend': 'up',
                    'format': 'currency'
                }
            ],
            'top_pages': [
                {'page': '/products/premium-plan', 'views': 15420, 'conversions': 234},
                {'page': '/landing/summer-sale', 'views': 12890, 'conversions': 189},
                {'page': '/products/basic-plan', 'views': 11650, 'conversions': 156},
                {'page': '/about', 'views': 9870, 'conversions': 45},
                {'page': '/contact', 'views': 8900, 'conversions': 67}
            ],
            'top_campaigns': [
                {'name': 'Retargeting Campaign', 'conversions': 567, 'roi': 234.6},
                {'name': 'Summer Sale Campaign', 'conversions': 456, 'roi': 145.2},
                {'name': 'Brand Awareness Drive', 'conversions': 234, 'roi': 89.4},
                {'name': 'Product Launch', 'conversions': 123, 'roi': 67.8}
            ],
            'recent_activity': [
                {
                    'type': 'conversion',
                    'description': 'New conversion from Summer Sale Campaign',
                    'timestamp': '2024-01-22T16:45:00Z',
                    'value': 127.50
                },
                {
                    'type': 'report',
                    'description': 'Monthly Traffic Report generated',
                    'timestamp': '2024-01-22T16:30:00Z',
                    'value': None
                },
                {
                    'type': 'alert',
                    'description': 'Conversion rate dropped below threshold',
                    'timestamp': '2024-01-22T16:15:00Z',
                    'value': 2.1
                },
                {
                    'type': 'conversion',
                    'description': 'High-value conversion from Retargeting Campaign',
                    'timestamp': '2024-01-22T16:00:00Z',
                    'value': 450.00
                }
            ]
        }
        
        return jsonify(dashboard_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Integration Management Endpoints
@app.route('/api/integrations', methods=['GET'])
def get_integrations():
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock integrations data
        integrations = [
            {
                'id': 'google-analytics',
                'name': 'Google Analytics',
                'category': 'analytics',
                'description': 'Web analytics and reporting platform',
                'status': 'connected',
                'icon': '/icons/google-analytics.png',
                'lastSync': '2 hours ago',
                'dataPoints': 125000,
                'version': '4.0',
                'provider': 'Google'
            },
            {
                'id': 'mailchimp',
                'name': 'Mailchimp',
                'category': 'email',
                'description': 'Email marketing automation platform',
                'status': 'connected',
                'icon': '/icons/mailchimp.png',
                'lastSync': '1 hour ago',
                'dataPoints': 45000,
                'version': '3.2',
                'provider': 'Mailchimp'
            },
            {
                'id': 'facebook-ads',
                'name': 'Facebook Ads',
                'category': 'social',
                'description': 'Social media advertising platform',
                'status': 'error',
                'icon': '/icons/facebook.png',
                'lastSync': '6 hours ago',
                'dataPoints': 78000,
                'version': '2.1',
                'provider': 'Meta'
            },
            {
                'id': 'salesforce',
                'name': 'Salesforce',
                'category': 'crm',
                'description': 'Customer relationship management platform',
                'status': 'connected',
                'icon': '/icons/salesforce.png',
                'lastSync': '30 minutes ago',
                'dataPoints': 95000,
                'version': '1.8',
                'provider': 'Salesforce'
            },
            {
                'id': 'hubspot',
                'name': 'HubSpot',
                'category': 'crm',
                'description': 'Inbound marketing and sales platform',
                'status': 'pending',
                'icon': '/icons/hubspot.png',
                'lastSync': 'Never',
                'dataPoints': 0,
                'version': '2.5',
                'provider': 'HubSpot'
            },
            {
                'id': 'zapier',
                'name': 'Zapier',
                'category': 'automation',
                'description': 'Workflow automation platform',
                'status': 'connected',
                'icon': '/icons/zapier.png',
                'lastSync': '15 minutes ago',
                'dataPoints': 25000,
                'version': '1.4',
                'provider': 'Zapier'
            },
            {
                'id': 'google-drive',
                'name': 'Google Drive',
                'category': 'cloud',
                'description': 'Cloud storage and file sharing',
                'status': 'connected',
                'icon': '/icons/google-drive.png',
                'lastSync': '4 hours ago',
                'dataPoints': 15000,
                'version': '3.0',
                'provider': 'Google'
            },
            {
                'id': 'slack',
                'name': 'Slack',
                'category': 'automation',
                'description': 'Team communication and collaboration',
                'status': 'connected',
                'icon': '/icons/slack.png',
                'lastSync': '10 minutes ago',
                'dataPoints': 8000,
                'version': '2.3',
                'provider': 'Slack'
            }
        ]
        
        return jsonify({'integrations': integrations})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/integrations/<integration_id>/connect', methods=['POST'])
def connect_integration(integration_id):
    try:
        # Mock connection logic
        return jsonify({
            'success': True,
            'message': f'Integration {integration_id} connected successfully',
            'status': 'connected'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/integrations/<integration_id>/disconnect', methods=['POST'])
def disconnect_integration(integration_id):
    try:
        # Mock disconnection logic
        return jsonify({
            'success': True,
            'message': f'Integration {integration_id} disconnected successfully',
            'status': 'disconnected'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/integrations/<integration_id>/sync', methods=['POST'])
def sync_integration(integration_id):
    try:
        # Mock sync logic
        return jsonify({
            'success': True,
            'message': f'Integration {integration_id} synced successfully',
            'lastSync': 'Just now',
            'dataPoints': 1000
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/integrations/stats', methods=['GET'])
def get_integration_stats():
    try:
        user_id = request.args.get('user_id', 'default_user')
        
        # Mock integration statistics
        stats = {
            'totalIntegrations': 24,
            'activeConnections': 18,
            'dataSyncedToday': 1200000,
            'issues': 2,
            'recentActivity': [
                {
                    'action': 'Google Analytics connected',
                    'time': '2 minutes ago',
                    'status': 'success'
                },
                {
                    'action': 'Mailchimp sync completed',
                    'time': '15 minutes ago',
                    'status': 'success'
                },
                {
                    'action': 'Facebook Ads connection failed',
                    'time': '1 hour ago',
                    'status': 'error'
                },
                {
                    'action': 'Salesforce data imported',
                    'time': '2 hours ago',
                    'status': 'success'
                },
                {
                    'action': 'Slack webhook configured',
                    'time': '3 hours ago',
                    'status': 'success'
                }
            ],
            'categoryBreakdown': {
                'analytics': 6,
                'email': 4,
                'social': 5,
                'crm': 3,
                'automation': 4,
                'cloud': 2
            }
        }
        
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)