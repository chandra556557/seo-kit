"""
Content Marketing API Module
Handles content calendar, publishing, performance tracking, and content optimization
"""

from flask import Blueprint, request, jsonify
from flask_restx import Api, Resource, fields, Namespace
from datetime import datetime, timedelta
import json
from typing import Dict, List, Any
import uuid
from swagger_config import content_marketing_ns

# Create blueprint
content_marketing_bp = Blueprint('content_marketing', __name__)

# Use the namespace from swagger_config
content_ns = content_marketing_ns

# Data models for Swagger documentation
content_item_model = content_ns.model('ContentItem', {
    'id': fields.String(required=True, description='Content ID'),
    'title': fields.String(required=True, description='Content title'),
    'type': fields.String(required=True, description='Content type'),
    'status': fields.String(required=True, description='Content status'),
    'author': fields.String(description='Content author'),
    'category': fields.String(description='Content category'),
    'tags': fields.List(fields.String, description='Content tags'),
    'content_body': fields.String(description='Content body/text'),
    'meta_description': fields.String(description='SEO meta description'),
    'keywords': fields.List(fields.String, description='Target keywords'),
    'scheduled_date': fields.String(description='Scheduled publication date'),
    'published_date': fields.String(description='Actual publication date'),
    'platforms': fields.List(fields.String, description='Publishing platforms'),
    'performance': fields.Raw(description='Content performance metrics'),
    'seo_score': fields.Integer(description='SEO optimization score'),
    'readability_score': fields.Integer(description='Content readability score'),
    'word_count': fields.Integer(description='Content word count'),
    'estimated_reading_time': fields.Integer(description='Estimated reading time in minutes')
})

content_calendar_model = content_ns.model('ContentCalendar', {
    'date': fields.String(required=True, description='Calendar date'),
    'content_items': fields.List(fields.Nested(content_item_model), description='Content items for the date'),
    'total_items': fields.Integer(description='Total content items for the date'),
    'published_count': fields.Integer(description='Published content count'),
    'scheduled_count': fields.Integer(description='Scheduled content count'),
    'draft_count': fields.Integer(description='Draft content count')
})

content_template_model = content_ns.model('ContentTemplate', {
    'id': fields.String(required=True, description='Template ID'),
    'name': fields.String(required=True, description='Template name'),
    'type': fields.String(required=True, description='Template type'),
    'category': fields.String(description='Template category'),
    'structure': fields.Raw(description='Template structure/fields'),
    'sample_content': fields.String(description='Sample content'),
    'usage_count': fields.Integer(description='Template usage count'),
    'created_date': fields.String(description='Template creation date'),
    'last_used': fields.String(description='Last usage date')
})

content_performance_model = content_ns.model('ContentPerformance', {
    'content_id': fields.String(required=True, description='Content ID'),
    'views': fields.Integer(description='Total views'),
    'shares': fields.Integer(description='Total shares'),
    'likes': fields.Integer(description='Total likes'),
    'comments': fields.Integer(description='Total comments'),
    'engagement_rate': fields.Float(description='Engagement rate percentage'),
    'click_through_rate': fields.Float(description='Click-through rate'),
    'conversion_rate': fields.Float(description='Conversion rate'),
    'bounce_rate': fields.Float(description='Bounce rate'),
    'time_on_page': fields.Integer(description='Average time on page in seconds'),
    'social_shares_breakdown': fields.Raw(description='Social shares by platform'),
    'traffic_sources': fields.Raw(description='Traffic sources breakdown'),
    'geographic_data': fields.Raw(description='Geographic performance data')
})

# Mock data storage
content_items = [
    {
        'id': 'content_001',
        'title': '10 Essential SEO Tips for Small Businesses',
        'type': 'blog_post',
        'status': 'published',
        'author': 'Sarah Johnson',
        'category': 'SEO',
        'tags': ['SEO', 'small business', 'digital marketing', 'tips'],
        'content_body': 'Search Engine Optimization (SEO) is crucial for small businesses looking to increase their online visibility...',
        'meta_description': 'Discover 10 essential SEO tips that can help small businesses improve their search rankings and drive more organic traffic.',
        'keywords': ['SEO tips', 'small business SEO', 'search engine optimization'],
        'scheduled_date': '2024-01-15T09:00:00Z',
        'published_date': '2024-01-15T09:00:00Z',
        'platforms': ['website', 'linkedin', 'twitter'],
        'performance': {
            'views': 2450,
            'shares': 89,
            'likes': 156,
            'comments': 23,
            'engagement_rate': 11.2
        },
        'seo_score': 85,
        'readability_score': 78,
        'word_count': 1250,
        'estimated_reading_time': 5
    },
    {
        'id': 'content_002',
        'title': 'The Future of Digital Marketing: AI and Automation',
        'type': 'blog_post',
        'status': 'scheduled',
        'author': 'Mike Chen',
        'category': 'Digital Marketing',
        'tags': ['AI', 'automation', 'digital marketing', 'future trends'],
        'content_body': 'Artificial Intelligence and automation are revolutionizing the digital marketing landscape...',
        'meta_description': 'Explore how AI and automation are shaping the future of digital marketing and what it means for businesses.',
        'keywords': ['AI marketing', 'marketing automation', 'digital marketing trends'],
        'scheduled_date': '2024-01-22T10:00:00Z',
        'published_date': None,
        'platforms': ['website', 'facebook', 'linkedin'],
        'performance': None,
        'seo_score': 92,
        'readability_score': 82,
        'word_count': 1800,
        'estimated_reading_time': 7
    },
    {
        'id': 'content_003',
        'title': 'Social Media Marketing Best Practices 2024',
        'type': 'infographic',
        'status': 'draft',
        'author': 'Lisa Rodriguez',
        'category': 'Social Media',
        'tags': ['social media', 'marketing', 'best practices', '2024'],
        'content_body': 'Visual guide showcasing the latest social media marketing best practices...',
        'meta_description': 'Learn the top social media marketing best practices for 2024 with this comprehensive infographic.',
        'keywords': ['social media marketing', 'best practices', 'social media strategy'],
        'scheduled_date': '2024-01-25T14:00:00Z',
        'published_date': None,
        'platforms': ['instagram', 'pinterest', 'linkedin'],
        'performance': None,
        'seo_score': 75,
        'readability_score': 85,
        'word_count': 500,
        'estimated_reading_time': 2
    },
    {
        'id': 'content_004',
        'title': 'Email Marketing ROI: Maximizing Your Returns',
        'type': 'video',
        'status': 'published',
        'author': 'David Kim',
        'category': 'Email Marketing',
        'tags': ['email marketing', 'ROI', 'conversion optimization'],
        'content_body': 'Video tutorial explaining strategies to maximize email marketing ROI...',
        'meta_description': 'Learn proven strategies to maximize your email marketing ROI and boost conversions.',
        'keywords': ['email marketing ROI', 'email conversion', 'marketing returns'],
        'scheduled_date': '2024-01-18T11:00:00Z',
        'published_date': '2024-01-18T11:00:00Z',
        'platforms': ['youtube', 'website', 'linkedin'],
        'performance': {
            'views': 1890,
            'shares': 67,
            'likes': 234,
            'comments': 45,
            'engagement_rate': 18.3
        },
        'seo_score': 88,
        'readability_score': 90,
        'word_count': 0,  # Video content
        'estimated_reading_time': 0
    }
]

content_templates = [
    {
        'id': 'template_001',
        'name': 'Blog Post Template',
        'type': 'blog_post',
        'category': 'Editorial',
        'structure': {
            'sections': ['introduction', 'main_points', 'conclusion', 'call_to_action'],
            'required_fields': ['title', 'meta_description', 'keywords', 'category'],
            'optional_fields': ['featured_image', 'author_bio', 'related_posts']
        },
        'sample_content': 'Introduction: Hook the reader with an engaging opening...',
        'usage_count': 45,
        'created_date': '2023-12-01T00:00:00Z',
        'last_used': '2024-01-20T15:30:00Z'
    },
    {
        'id': 'template_002',
        'name': 'Social Media Post Template',
        'type': 'social_post',
        'category': 'Social Media',
        'structure': {
            'sections': ['hook', 'main_message', 'hashtags', 'call_to_action'],
            'required_fields': ['message', 'platform', 'hashtags'],
            'optional_fields': ['image', 'link', 'mention']
        },
        'sample_content': 'Hook: Did you know that... Main message: Share valuable insight...',
        'usage_count': 128,
        'created_date': '2023-11-15T00:00:00Z',
        'last_used': '2024-01-21T09:45:00Z'
    },
    {
        'id': 'template_003',
        'name': 'Email Newsletter Template',
        'type': 'email',
        'category': 'Email Marketing',
        'structure': {
            'sections': ['header', 'featured_content', 'news_updates', 'footer'],
            'required_fields': ['subject_line', 'preview_text', 'main_content'],
            'optional_fields': ['personalization', 'images', 'cta_buttons']
        },
        'sample_content': 'Subject: Your weekly marketing insights are here...',
        'usage_count': 32,
        'created_date': '2023-12-10T00:00:00Z',
        'last_used': '2024-01-19T14:20:00Z'
    }
]

content_analytics = {
    'total_content': len(content_items),
    'published_content': len([c for c in content_items if c['status'] == 'published']),
    'scheduled_content': len([c for c in content_items if c['status'] == 'scheduled']),
    'draft_content': len([c for c in content_items if c['status'] == 'draft']),
    'avg_seo_score': sum(c['seo_score'] for c in content_items) / len(content_items),
    'avg_readability_score': sum(c['readability_score'] for c in content_items) / len(content_items),
    'total_views': sum(c['performance']['views'] for c in content_items if c['performance']),
    'total_engagement': sum(c['performance']['likes'] + c['performance']['shares'] + c['performance']['comments'] for c in content_items if c['performance']),
    'content_by_type': [
        {'type': 'blog_post', 'count': 2, 'percentage': 50.0},
        {'type': 'infographic', 'count': 1, 'percentage': 25.0},
        {'type': 'video', 'count': 1, 'percentage': 25.0}
    ],
    'content_by_category': [
        {'category': 'SEO', 'count': 1, 'avg_performance': 11.2},
        {'category': 'Digital Marketing', 'count': 1, 'avg_performance': 0},
        {'category': 'Social Media', 'count': 1, 'avg_performance': 0},
        {'category': 'Email Marketing', 'count': 1, 'avg_performance': 18.3}
    ],
    'performance_trend': [
        {'date': '2024-01-15', 'views': 450, 'engagement': 89, 'shares': 23},
        {'date': '2024-01-16', 'views': 520, 'engagement': 102, 'shares': 31},
        {'date': '2024-01-17', 'views': 680, 'engagement': 134, 'shares': 28},
        {'date': '2024-01-18', 'views': 890, 'engagement': 178, 'shares': 45},
        {'date': '2024-01-19', 'views': 720, 'engagement': 156, 'shares': 38},
        {'date': '2024-01-20', 'views': 590, 'engagement': 123, 'shares': 29}
    ]
}

@content_ns.route('/content')
class ContentItems(Resource):
    @content_ns.doc('get_content_items')
    @content_ns.marshal_list_with(content_item_model)
    def get(self):
        """Get all content items"""
        try:
            status = request.args.get('status')
            content_type = request.args.get('type')
            category = request.args.get('category')
            author = request.args.get('author')
            
            filtered_content = content_items
            
            if status:
                filtered_content = [c for c in filtered_content if c['status'] == status]
            
            if content_type:
                filtered_content = [c for c in filtered_content if c['type'] == content_type]
            
            if category:
                filtered_content = [c for c in filtered_content if c['category'] == category]
            
            if author:
                filtered_content = [c for c in filtered_content if c['author'] == author]
            
            return {
                'success': True,
                'content': filtered_content,
                'total_items': len(filtered_content),
                'filters_applied': {
                    'status': status,
                    'type': content_type,
                    'category': category,
                    'author': author
                }
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @content_ns.doc('create_content_item')
    @content_ns.expect(content_item_model)
    def post(self):
        """Create a new content item"""
        try:
            data = request.get_json()
            
            new_content = {
                'id': f"content_{uuid.uuid4().hex[:6]}",
                'title': data['title'],
                'type': data['type'],
                'status': data.get('status', 'draft'),
                'author': data.get('author', 'Unknown'),
                'category': data.get('category', 'General'),
                'tags': data.get('tags', []),
                'content_body': data.get('content_body', ''),
                'meta_description': data.get('meta_description', ''),
                'keywords': data.get('keywords', []),
                'scheduled_date': data.get('scheduled_date'),
                'published_date': None,
                'platforms': data.get('platforms', []),
                'performance': None,
                'seo_score': data.get('seo_score', 0),
                'readability_score': data.get('readability_score', 0),
                'word_count': data.get('word_count', 0),
                'estimated_reading_time': data.get('estimated_reading_time', 0)
            }
            
            content_items.append(new_content)
            
            return {
                'success': True,
                'message': 'Content item created successfully',
                'content': new_content
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@content_ns.route('/content/<string:content_id>')
class ContentItem(Resource):
    @content_ns.doc('get_content_item')
    def get(self, content_id):
        """Get a specific content item"""
        try:
            content = next((c for c in content_items if c['id'] == content_id), None)
            
            if not content:
                return {'success': False, 'error': 'Content not found'}, 404
            
            return {
                'success': True,
                'content': content
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @content_ns.doc('update_content_item')
    def put(self, content_id):
        """Update a content item"""
        try:
            data = request.get_json()
            content = next((c for c in content_items if c['id'] == content_id), None)
            
            if not content:
                return {'success': False, 'error': 'Content not found'}, 404
            
            # Update content fields
            for key, value in data.items():
                if key in content:
                    content[key] = value
            
            return {
                'success': True,
                'message': 'Content updated successfully',
                'content': content
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @content_ns.doc('delete_content_item')
    def delete(self, content_id):
        """Delete a content item"""
        try:
            global content_items
            content_items = [c for c in content_items if c['id'] != content_id]
            
            return {
                'success': True,
                'message': 'Content deleted successfully'
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@content_ns.route('/content/<string:content_id>/publish')
class PublishContent(Resource):
    @content_ns.doc('publish_content')
    def post(self, content_id):
        """Publish a content item"""
        try:
            data = request.get_json()
            content = next((c for c in content_items if c['id'] == content_id), None)
            
            if not content:
                return {'success': False, 'error': 'Content not found'}, 404
            
            content['status'] = 'published'
            content['published_date'] = datetime.now().isoformat() + 'Z'
            
            # Add platforms if specified
            if data and 'platforms' in data:
                content['platforms'] = data['platforms']
            
            return {
                'success': True,
                'message': 'Content published successfully',
                'content': content,
                'published_to': content['platforms']
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@content_ns.route('/content/<string:content_id>/schedule')
class ScheduleContent(Resource):
    @content_ns.doc('schedule_content')
    def post(self, content_id):
        """Schedule a content item for future publication"""
        try:
            data = request.get_json()
            content = next((c for c in content_items if c['id'] == content_id), None)
            
            if not content:
                return {'success': False, 'error': 'Content not found'}, 404
            
            content['status'] = 'scheduled'
            content['scheduled_date'] = data.get('scheduled_date')
            
            if 'platforms' in data:
                content['platforms'] = data['platforms']
            
            return {
                'success': True,
                'message': 'Content scheduled successfully',
                'content': content,
                'scheduled_for': content['scheduled_date']
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@content_ns.route('/calendar')
class ContentCalendar(Resource):
    @content_ns.doc('get_content_calendar')
    def get(self):
        """Get content calendar"""
        try:
            start_date = request.args.get('start_date')
            end_date = request.args.get('end_date')
            
            # Generate calendar data
            calendar_data = []
            
            # Group content by date
            from collections import defaultdict
            content_by_date = defaultdict(list)
            
            for content in content_items:
                if content['scheduled_date']:
                    date_key = content['scheduled_date'][:10]  # Extract date part
                    content_by_date[date_key].append(content)
            
            # Create calendar entries
            for date, items in content_by_date.items():
                calendar_entry = {
                    'date': date,
                    'content_items': items,
                    'total_items': len(items),
                    'published_count': len([c for c in items if c['status'] == 'published']),
                    'scheduled_count': len([c for c in items if c['status'] == 'scheduled']),
                    'draft_count': len([c for c in items if c['status'] == 'draft'])
                }
                calendar_data.append(calendar_entry)
            
            return {
                'success': True,
                'calendar': sorted(calendar_data, key=lambda x: x['date']),
                'total_dates': len(calendar_data)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@content_ns.route('/templates')
class ContentTemplates(Resource):
    @content_ns.doc('get_content_templates')
    @content_ns.marshal_list_with(content_template_model)
    def get(self):
        """Get all content templates"""
        try:
            template_type = request.args.get('type')
            category = request.args.get('category')
            
            filtered_templates = content_templates
            
            if template_type:
                filtered_templates = [t for t in filtered_templates if t['type'] == template_type]
            
            if category:
                filtered_templates = [t for t in filtered_templates if t['category'] == category]
            
            return {
                'success': True,
                'templates': filtered_templates,
                'total_templates': len(filtered_templates)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @content_ns.doc('create_content_template')
    @content_ns.expect(content_template_model)
    def post(self):
        """Create a new content template"""
        try:
            data = request.get_json()
            
            new_template = {
                'id': f"template_{uuid.uuid4().hex[:6]}",
                'name': data['name'],
                'type': data['type'],
                'category': data.get('category', 'General'),
                'structure': data.get('structure', {}),
                'sample_content': data.get('sample_content', ''),
                'usage_count': 0,
                'created_date': datetime.now().isoformat() + 'Z',
                'last_used': None
            }
            
            content_templates.append(new_template)
            
            return {
                'success': True,
                'message': 'Content template created successfully',
                'template': new_template
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@content_ns.route('/templates/<string:template_id>/use')
class UseTemplate(Resource):
    @content_ns.doc('use_content_template')
    def post(self, template_id):
        """Use a content template to create new content"""
        try:
            template = next((t for t in content_templates if t['id'] == template_id), None)
            
            if not template:
                return {'success': False, 'error': 'Template not found'}, 404
            
            # Update template usage
            template['usage_count'] += 1
            template['last_used'] = datetime.now().isoformat() + 'Z'
            
            # Create new content based on template
            new_content = {
                'id': f"content_{uuid.uuid4().hex[:6]}",
                'title': f"New {template['type']} from {template['name']}",
                'type': template['type'],
                'status': 'draft',
                'author': 'Current User',
                'category': template['category'],
                'tags': [],
                'content_body': template['sample_content'],
                'meta_description': '',
                'keywords': [],
                'scheduled_date': None,
                'published_date': None,
                'platforms': [],
                'performance': None,
                'seo_score': 0,
                'readability_score': 0,
                'word_count': 0,
                'estimated_reading_time': 0
            }
            
            content_items.append(new_content)
            
            return {
                'success': True,
                'message': 'Content created from template successfully',
                'content': new_content,
                'template_used': template['name']
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@content_ns.route('/performance')
class ContentPerformance(Resource):
    @content_ns.doc('get_content_performance')
    def get(self):
        """Get content performance analytics"""
        try:
            content_id = request.args.get('content_id')
            date_range = request.args.get('date_range', '30')
            
            if content_id:
                # Get performance for specific content
                content = next((c for c in content_items if c['id'] == content_id), None)
                if not content:
                    return {'success': False, 'error': 'Content not found'}, 404
                
                return {
                    'success': True,
                    'performance': content.get('performance', {}),
                    'content_title': content['title']
                }
            else:
                # Get overall performance analytics
                return {
                    'success': True,
                    'analytics': content_analytics
                }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@content_ns.route('/optimize')
class ContentOptimization(Resource):
    @content_ns.doc('optimize_content')
    def post(self):
        """Get content optimization suggestions"""
        try:
            data = request.get_json()
            content_id = data.get('content_id')
            
            content = next((c for c in content_items if c['id'] == content_id), None)
            if not content:
                return {'success': False, 'error': 'Content not found'}, 404
            
            # Generate optimization suggestions
            suggestions = []
            
            # SEO optimization
            if content['seo_score'] < 80:
                suggestions.append({
                    'type': 'seo',
                    'priority': 'high',
                    'suggestion': 'Improve SEO score by optimizing meta description and keywords',
                    'current_score': content['seo_score'],
                    'target_score': 85
                })
            
            # Readability optimization
            if content['readability_score'] < 75:
                suggestions.append({
                    'type': 'readability',
                    'priority': 'medium',
                    'suggestion': 'Improve readability by using shorter sentences and simpler words',
                    'current_score': content['readability_score'],
                    'target_score': 80
                })
            
            # Content length optimization
            if content['word_count'] < 300:
                suggestions.append({
                    'type': 'length',
                    'priority': 'medium',
                    'suggestion': 'Consider expanding content for better SEO performance',
                    'current_length': content['word_count'],
                    'recommended_length': '500-1500 words'
                })
            
            # Keyword optimization
            if len(content['keywords']) < 3:
                suggestions.append({
                    'type': 'keywords',
                    'priority': 'high',
                    'suggestion': 'Add more target keywords to improve search visibility',
                    'current_keywords': len(content['keywords']),
                    'recommended_keywords': '3-5 keywords'
                })
            
            return {
                'success': True,
                'content_id': content_id,
                'content_title': content['title'],
                'optimization_suggestions': suggestions,
                'overall_score': (content['seo_score'] + content['readability_score']) / 2
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@content_ns.route('/bulk-publish')
class BulkPublish(Resource):
    @content_ns.doc('bulk_publish_content')
    def post(self):
        """Publish multiple content items at once"""
        try:
            data = request.get_json()
            content_ids = data.get('content_ids', [])
            platforms = data.get('platforms', [])
            
            published_content = []
            failed_content = []
            
            for content_id in content_ids:
                content = next((c for c in content_items if c['id'] == content_id), None)
                
                if content:
                    content['status'] = 'published'
                    content['published_date'] = datetime.now().isoformat() + 'Z'
                    if platforms:
                        content['platforms'] = platforms
                    published_content.append(content)
                else:
                    failed_content.append(content_id)
            
            return {
                'success': True,
                'message': f'Published {len(published_content)} content items',
                'published_content': published_content,
                'failed_content': failed_content,
                'total_published': len(published_content),
                'total_failed': len(failed_content)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

# Register routes with Flask app
def register_content_marketing_routes(app):
    """Register content marketing routes with the Flask app"""
    from swagger_config import api
    # Add the namespace to the API instance
    api.add_namespace(content_ns)
    app.register_blueprint(content_marketing_bp, url_prefix='/api')