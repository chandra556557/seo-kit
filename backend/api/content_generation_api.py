from flask import Blueprint, request, jsonify
from datetime import datetime
import json
import re
from database import SEODatabase
from services.ai_content_service import AIContentService
from services.seo_scoring_service import SEOScoringService
from services.content_gap_service import ContentGapService
from services.translation_service import TranslationService

content_generation_bp = Blueprint('content_generation', __name__)
db = SEODatabase()

# Initialize services
ai_content_service = AIContentService()
seo_scoring_service = SEOScoringService()
content_gap_service = ContentGapService()
translation_service = TranslationService()

@content_generation_bp.route('/api/content/generate', methods=['POST'])
def generate_content():
    """Generate AI-powered content based on user requirements"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['content_type', 'topic', 'target_keywords']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        content_type = data['content_type']  # 'blog_post', 'meta_description', 'product_description'
        topic = data['topic']
        target_keywords = data['target_keywords']
        tone = data.get('tone', 'professional')
        language = data.get('language', 'en')
        word_count = data.get('word_count', 500)
        template_id = data.get('template_id')
        
        # Generate content using AI service
        generated_content = ai_content_service.generate_content(
            content_type=content_type,
            topic=topic,
            keywords=target_keywords,
            tone=tone,
            language=language,
            word_count=word_count,
            template_id=template_id
        )
        
        if not generated_content:
            return jsonify({'error': 'Failed to generate content'}), 500
        
        # Store generated content in database
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO generated_content 
            (template_id, title, content, meta_description, keywords, content_type, 
             language, word_count, readability_score, ai_model_used, generation_prompt, 
             user_input, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            template_id,
            generated_content.get('title'),
            generated_content.get('content'),
            generated_content.get('meta_description'),
            json.dumps(target_keywords),
            content_type,
            language,
            generated_content.get('word_count'),
            generated_content.get('readability_score'),
            generated_content.get('ai_model'),
            generated_content.get('prompt'),
            json.dumps(data),
            'draft'
        ))
        
        content_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Generate initial SEO score
        seo_score = seo_scoring_service.analyze_content(
            content_id=content_id,
            title=generated_content.get('title'),
            content=generated_content.get('content'),
            meta_description=generated_content.get('meta_description'),
            target_keywords=target_keywords
        )
        
        return jsonify({
            'success': True,
            'content_id': content_id,
            'generated_content': generated_content,
            'seo_score': seo_score
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@content_generation_bp.route('/api/content/seo-score', methods=['POST'])
def analyze_seo_score():
    """Analyze SEO score for content in real-time"""
    try:
        data = request.get_json()
        
        required_fields = ['title', 'content', 'target_keywords']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        title = data['title']
        content = data['content']
        meta_description = data.get('meta_description', '')
        target_keywords = data['target_keywords']
        content_id = data.get('content_id')
        
        # Analyze SEO performance
        seo_analysis = seo_scoring_service.analyze_content(
            content_id=content_id,
            title=title,
            content=content,
            meta_description=meta_description,
            target_keywords=target_keywords
        )
        
        return jsonify({
            'success': True,
            'seo_analysis': seo_analysis
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@content_generation_bp.route('/api/content/analyze-gaps', methods=['POST'])
def analyze_content_gaps():
    """Analyze content gaps based on competitor analysis"""
    try:
        data = request.get_json()
        
        required_fields = ['competitor_domains', 'target_keywords']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        competitor_domains = data['competitor_domains']
        target_keywords = data['target_keywords']
        industry = data.get('industry', '')
        
        # Analyze content gaps
        content_gaps = content_gap_service.analyze_gaps(
            competitor_domains=competitor_domains,
            target_keywords=target_keywords,
            industry=industry
        )
        
        # Store gaps in database
        conn = db.get_connection()
        cursor = conn.cursor()
        
        for gap in content_gaps:
            cursor.execute('''
                INSERT INTO content_gaps 
                (competitor_domain, missing_keyword, search_volume, difficulty_score,
                 content_type_suggestion, priority_score, gap_reason, suggested_title,
                 suggested_outline, analysis_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                gap['competitor_domain'],
                gap['missing_keyword'],
                gap['search_volume'],
                gap['difficulty_score'],
                gap['content_type_suggestion'],
                gap['priority_score'],
                gap['gap_reason'],
                gap['suggested_title'],
                json.dumps(gap['suggested_outline']),
                datetime.now().date()
            ))
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'content_gaps': content_gaps,
            'total_gaps': len(content_gaps)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@content_generation_bp.route('/api/content/translate', methods=['POST'])
def translate_content():
    """Translate content to multiple languages with SEO localization"""
    try:
        data = request.get_json()
        
        required_fields = ['content_id', 'target_languages']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        content_id = data['content_id']
        target_languages = data['target_languages']
        
        # Get original content
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT title, content, meta_description, keywords 
            FROM generated_content WHERE id = ?
        ''', (content_id,))
        
        original_content = cursor.fetchone()
        if not original_content:
            return jsonify({'error': 'Content not found'}), 404
        
        title, content, meta_description, keywords = original_content
        target_keywords = json.loads(keywords) if keywords else []
        
        translations = []
        
        for language in target_languages:
            # Translate content with Indian cultural adaptation
            translation = translation_service.translate_content(
                title=title,
                content=content,
                meta_description=meta_description,
                target_keywords=target_keywords,
                target_language=language,
                seo_optimized=data.get('seo_optimization', True),
                cultural_adaptation=data.get('cultural_adaptation', True)
            )
            
            if translation:
                # Store translation with cultural adaptations in database
                cursor.execute('''
                    INSERT INTO content_translations 
                    (original_content_id, target_language, translated_title, 
                     translated_content, translated_meta_description, localized_keywords,
                     cultural_adaptations, translation_quality_score, seo_localization_score, 
                     translator_model, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    content_id,
                    language,
                    translation['translated_title'],
                    translation['translated_content'],
                    translation['translated_meta_description'],
                    json.dumps(translation['localized_keywords']),
                    json.dumps(translation['cultural_adaptations']),
                    translation['quality_score'],
                    translation['seo_score'],
                    translation['model_used'],
                    'draft'
                ))
                
                translation['translation_id'] = cursor.lastrowid
                translations.append(translation)
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'translations': translations,
            'total_translations': len(translations)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@content_generation_bp.route('/api/content/templates', methods=['GET'])
def get_content_templates():
    """Get available content templates"""
    try:
        content_type = request.args.get('type')
        language = request.args.get('language', 'en')
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT id, name, type, template_content, variables, seo_guidelines, language
            FROM content_templates 
            WHERE is_active = 1 AND language = ?
        '''
        params = [language]
        
        if content_type:
            query += ' AND type = ?'
            params.append(content_type)
        
        cursor.execute(query, params)
        templates = cursor.fetchall()
        conn.close()
        
        template_list = []
        for template in templates:
            template_list.append({
                'id': template[0],
                'name': template[1],
                'type': template[2],
                'template_content': template[3],
                'variables': json.loads(template[4]) if template[4] else [],
                'seo_guidelines': json.loads(template[5]) if template[5] else {},
                'language': template[6]
            })
        
        return jsonify({
            'success': True,
            'templates': template_list
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@content_generation_bp.route('/api/content/history', methods=['GET'])
def get_content_history():
    """Get generated content history"""
    try:
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 20))
        content_type = request.args.get('type')
        status = request.args.get('status')
        
        offset = (page - 1) * limit
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT id, title, content_type, language, word_count, 
                   readability_score, status, created_at
            FROM generated_content 
            WHERE 1=1
        '''
        params = []
        
        if content_type:
            query += ' AND content_type = ?'
            params.append(content_type)
        
        if status:
            query += ' AND status = ?'
            params.append(status)
        
        query += ' ORDER BY created_at DESC LIMIT ? OFFSET ?'
        params.extend([limit, offset])
        
        cursor.execute(query, params)
        content_history = cursor.fetchall()
        
        # Get total count
        count_query = 'SELECT COUNT(*) FROM generated_content WHERE 1=1'
        count_params = []
        
        if content_type:
            count_query += ' AND content_type = ?'
            count_params.append(content_type)
        
        if status:
            count_query += ' AND status = ?'
            count_params.append(status)
        
        cursor.execute(count_query, count_params)
        total_count = cursor.fetchone()[0]
        
        conn.close()
        
        history_list = []
        for item in content_history:
            history_list.append({
                'id': item[0],
                'title': item[1],
                'content_type': item[2],
                'language': item[3],
                'word_count': item[4],
                'readability_score': item[5],
                'status': item[6],
                'created_at': item[7]
            })
        
        return jsonify({
            'success': True,
            'content_history': history_list,
            'pagination': {
                'page': page,
                'limit': limit,
                'total': total_count,
                'pages': (total_count + limit - 1) // limit
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500