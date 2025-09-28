"""
Email Marketing API Module
Handles email campaigns, templates, subscriber lists, automation, and analytics
"""

from flask import Blueprint, request, jsonify
from flask_restx import Api, Resource, fields, Namespace
from datetime import datetime, timedelta
import json
from typing import Dict, List, Any
import uuid
from swagger_config import email_marketing_ns

# Create blueprint
email_marketing_bp = Blueprint('email_marketing', __name__)

# Use the namespace from swagger_config
email_ns = email_marketing_ns

# Data models for Swagger documentation
email_campaign_model = email_ns.model('EmailCampaign', {
    'id': fields.String(required=True, description='Campaign ID'),
    'name': fields.String(required=True, description='Campaign name'),
    'subject': fields.String(required=True, description='Email subject line'),
    'status': fields.String(required=True, description='Campaign status'),
    'type': fields.String(description='Campaign type'),
    'sender_name': fields.String(description='Sender name'),
    'sender_email': fields.String(description='Sender email'),
    'template_id': fields.String(description='Email template ID'),
    'list_ids': fields.List(fields.String, description='Target list IDs'),
    'content': fields.Raw(description='Email content'),
    'scheduled_date': fields.String(description='Scheduled send date'),
    'sent_date': fields.String(description='Actual send date'),
    'created_date': fields.String(description='Creation date'),
    'stats': fields.Raw(description='Campaign statistics'),
    'settings': fields.Raw(description='Campaign settings')
})

email_template_model = email_ns.model('EmailTemplate', {
    'id': fields.String(required=True, description='Template ID'),
    'name': fields.String(required=True, description='Template name'),
    'category': fields.String(description='Template category'),
    'subject': fields.String(description='Default subject line'),
    'html_content': fields.String(description='HTML content'),
    'text_content': fields.String(description='Plain text content'),
    'thumbnail': fields.String(description='Template thumbnail URL'),
    'variables': fields.List(fields.String, description='Template variables'),
    'created_date': fields.String(description='Creation date'),
    'last_modified': fields.String(description='Last modification date'),
    'usage_count': fields.Integer(description='Usage count'),
    'is_active': fields.Boolean(description='Template active status')
})

subscriber_list_model = email_ns.model('SubscriberList', {
    'id': fields.String(required=True, description='List ID'),
    'name': fields.String(required=True, description='List name'),
    'description': fields.String(description='List description'),
    'subscriber_count': fields.Integer(description='Number of subscribers'),
    'active_count': fields.Integer(description='Number of active subscribers'),
    'created_date': fields.String(description='Creation date'),
    'last_updated': fields.String(description='Last update date'),
    'tags': fields.List(fields.String, description='List tags'),
    'custom_fields': fields.List(fields.String, description='Custom fields'),
    'opt_in_type': fields.String(description='Opt-in type'),
    'growth_rate': fields.Float(description='Monthly growth rate')
})

subscriber_model = email_ns.model('Subscriber', {
    'id': fields.String(required=True, description='Subscriber ID'),
    'email': fields.String(required=True, description='Email address'),
    'first_name': fields.String(description='First name'),
    'last_name': fields.String(description='Last name'),
    'status': fields.String(description='Subscription status'),
    'subscribed_date': fields.String(description='Subscription date'),
    'last_activity': fields.String(description='Last activity date'),
    'tags': fields.List(fields.String, description='Subscriber tags'),
    'custom_fields': fields.Raw(description='Custom field values'),
    'engagement_score': fields.Integer(description='Engagement score'),
    'list_memberships': fields.List(fields.String, description='List memberships'),
    'preferences': fields.Raw(description='Email preferences')
})

automation_model = email_ns.model('EmailAutomation', {
    'id': fields.String(required=True, description='Automation ID'),
    'name': fields.String(required=True, description='Automation name'),
    'type': fields.String(required=True, description='Automation type'),
    'status': fields.String(required=True, description='Automation status'),
    'trigger': fields.Raw(description='Automation trigger'),
    'steps': fields.List(fields.Raw, description='Automation steps'),
    'created_date': fields.String(description='Creation date'),
    'last_modified': fields.String(description='Last modification date'),
    'active_subscribers': fields.Integer(description='Active subscribers in automation'),
    'completion_rate': fields.Float(description='Completion rate percentage'),
    'performance': fields.Raw(description='Automation performance metrics')
})

# Mock data storage
email_campaigns = [
    {
        'id': 'campaign_001',
        'name': 'Welcome Series - New Subscribers',
        'subject': 'Welcome to our community! 🎉',
        'status': 'sent',
        'type': 'welcome',
        'sender_name': 'Marketing Team',
        'sender_email': 'marketing@company.com',
        'template_id': 'template_001',
        'list_ids': ['list_001', 'list_002'],
        'content': {
            'html': '<h1>Welcome!</h1><p>Thank you for subscribing...</p>',
            'text': 'Welcome! Thank you for subscribing...'
        },
        'scheduled_date': '2024-01-15T09:00:00Z',
        'sent_date': '2024-01-15T09:00:00Z',
        'created_date': '2024-01-14T15:30:00Z',
        'stats': {
            'sent': 1250,
            'delivered': 1198,
            'opened': 456,
            'clicked': 89,
            'bounced': 52,
            'unsubscribed': 3,
            'open_rate': 38.1,
            'click_rate': 19.5,
            'bounce_rate': 4.2,
            'unsubscribe_rate': 0.7
        },
        'settings': {
            'track_opens': True,
            'track_clicks': True,
            'auto_tweet': False,
            'auto_fb_post': False
        }
    },
    {
        'id': 'campaign_002',
        'name': 'Monthly Newsletter - January 2024',
        'subject': 'Your January Marketing Insights 📊',
        'status': 'scheduled',
        'type': 'newsletter',
        'sender_name': 'Content Team',
        'sender_email': 'newsletter@company.com',
        'template_id': 'template_002',
        'list_ids': ['list_001'],
        'content': {
            'html': '<h1>Monthly Newsletter</h1><p>Here are this month\'s insights...</p>',
            'text': 'Monthly Newsletter - Here are this month\'s insights...'
        },
        'scheduled_date': '2024-01-31T10:00:00Z',
        'sent_date': None,
        'created_date': '2024-01-20T14:15:00Z',
        'stats': None,
        'settings': {
            'track_opens': True,
            'track_clicks': True,
            'auto_tweet': True,
            'auto_fb_post': False
        }
    },
    {
        'id': 'campaign_003',
        'name': 'Product Launch Announcement',
        'subject': '🚀 Introducing Our Latest Innovation',
        'status': 'draft',
        'type': 'promotional',
        'sender_name': 'Product Team',
        'sender_email': 'product@company.com',
        'template_id': 'template_003',
        'list_ids': ['list_002', 'list_003'],
        'content': {
            'html': '<h1>New Product Launch</h1><p>We\'re excited to announce...</p>',
            'text': 'New Product Launch - We\'re excited to announce...'
        },
        'scheduled_date': None,
        'sent_date': None,
        'created_date': '2024-01-22T11:45:00Z',
        'stats': None,
        'settings': {
            'track_opens': True,
            'track_clicks': True,
            'auto_tweet': False,
            'auto_fb_post': True
        }
    }
]

email_templates = [
    {
        'id': 'template_001',
        'name': 'Welcome Email Template',
        'category': 'Welcome',
        'subject': 'Welcome to {{company_name}}!',
        'html_content': '<html><body><h1>Welcome {{first_name}}!</h1><p>Thank you for joining us...</p></body></html>',
        'text_content': 'Welcome {{first_name}}! Thank you for joining us...',
        'thumbnail': '/templates/welcome-thumb.jpg',
        'variables': ['first_name', 'company_name', 'unsubscribe_link'],
        'created_date': '2023-12-01T00:00:00Z',
        'last_modified': '2024-01-10T14:30:00Z',
        'usage_count': 45,
        'is_active': True
    },
    {
        'id': 'template_002',
        'name': 'Newsletter Template',
        'category': 'Newsletter',
        'subject': '{{newsletter_title}} - {{month}} {{year}}',
        'html_content': '<html><body><h1>{{newsletter_title}}</h1><div>{{content_blocks}}</div></body></html>',
        'text_content': '{{newsletter_title}} - {{content_blocks}}',
        'thumbnail': '/templates/newsletter-thumb.jpg',
        'variables': ['newsletter_title', 'month', 'year', 'content_blocks', 'unsubscribe_link'],
        'created_date': '2023-11-15T00:00:00Z',
        'last_modified': '2024-01-05T09:20:00Z',
        'usage_count': 28,
        'is_active': True
    },
    {
        'id': 'template_003',
        'name': 'Product Announcement Template',
        'category': 'Promotional',
        'subject': '🚀 {{product_name}} is here!',
        'html_content': '<html><body><h1>{{product_name}}</h1><p>{{product_description}}</p><a href="{{cta_link}}">{{cta_text}}</a></body></html>',
        'text_content': '{{product_name}} - {{product_description}} - {{cta_link}}',
        'thumbnail': '/templates/product-thumb.jpg',
        'variables': ['product_name', 'product_description', 'cta_link', 'cta_text', 'unsubscribe_link'],
        'created_date': '2023-12-20T00:00:00Z',
        'last_modified': '2024-01-18T16:45:00Z',
        'usage_count': 12,
        'is_active': True
    }
]

subscriber_lists = [
    {
        'id': 'list_001',
        'name': 'Newsletter Subscribers',
        'description': 'Main newsletter subscriber list',
        'subscriber_count': 2450,
        'active_count': 2398,
        'created_date': '2023-06-01T00:00:00Z',
        'last_updated': '2024-01-21T10:30:00Z',
        'tags': ['newsletter', 'general'],
        'custom_fields': ['company', 'industry', 'job_title'],
        'opt_in_type': 'double_opt_in',
        'growth_rate': 8.5
    },
    {
        'id': 'list_002',
        'name': 'Product Updates',
        'description': 'Subscribers interested in product updates',
        'subscriber_count': 1890,
        'active_count': 1834,
        'created_date': '2023-08-15T00:00:00Z',
        'last_updated': '2024-01-20T15:45:00Z',
        'tags': ['product', 'updates'],
        'custom_fields': ['product_interest', 'usage_level'],
        'opt_in_type': 'single_opt_in',
        'growth_rate': 12.3
    },
    {
        'id': 'list_003',
        'name': 'VIP Customers',
        'description': 'High-value customers and premium subscribers',
        'subscriber_count': 567,
        'active_count': 562,
        'created_date': '2023-09-01T00:00:00Z',
        'last_updated': '2024-01-19T12:20:00Z',
        'tags': ['vip', 'premium', 'high-value'],
        'custom_fields': ['customer_tier', 'lifetime_value', 'purchase_history'],
        'opt_in_type': 'double_opt_in',
        'growth_rate': 5.2
    }
]

subscribers = [
    {
        'id': 'sub_001',
        'email': 'john.doe@example.com',
        'first_name': 'John',
        'last_name': 'Doe',
        'status': 'active',
        'subscribed_date': '2023-12-15T10:30:00Z',
        'last_activity': '2024-01-20T14:25:00Z',
        'tags': ['engaged', 'newsletter'],
        'custom_fields': {
            'company': 'Tech Corp',
            'industry': 'Technology',
            'job_title': 'Marketing Manager'
        },
        'engagement_score': 85,
        'list_memberships': ['list_001', 'list_002'],
        'preferences': {
            'frequency': 'weekly',
            'content_types': ['newsletter', 'product_updates']
        }
    },
    {
        'id': 'sub_002',
        'email': 'sarah.johnson@company.com',
        'first_name': 'Sarah',
        'last_name': 'Johnson',
        'status': 'active',
        'subscribed_date': '2024-01-05T09:15:00Z',
        'last_activity': '2024-01-21T11:40:00Z',
        'tags': ['new', 'vip'],
        'custom_fields': {
            'company': 'Business Solutions Inc',
            'industry': 'Consulting',
            'job_title': 'CEO'
        },
        'engagement_score': 92,
        'list_memberships': ['list_001', 'list_003'],
        'preferences': {
            'frequency': 'monthly',
            'content_types': ['newsletter', 'exclusive_content']
        }
    }
]

email_automations = [
    {
        'id': 'auto_001',
        'name': 'Welcome Series',
        'type': 'welcome',
        'status': 'active',
        'trigger': {
            'type': 'list_subscription',
            'list_id': 'list_001',
            'delay': 0
        },
        'steps': [
            {
                'step': 1,
                'type': 'email',
                'template_id': 'template_001',
                'delay_days': 0,
                'subject': 'Welcome to our community!'
            },
            {
                'step': 2,
                'type': 'email',
                'template_id': 'template_002',
                'delay_days': 3,
                'subject': 'Getting started guide'
            },
            {
                'step': 3,
                'type': 'email',
                'template_id': 'template_003',
                'delay_days': 7,
                'subject': 'Exclusive tips just for you'
            }
        ],
        'created_date': '2023-11-01T00:00:00Z',
        'last_modified': '2024-01-10T15:20:00Z',
        'active_subscribers': 234,
        'completion_rate': 78.5,
        'performance': {
            'total_entered': 1250,
            'completed': 981,
            'avg_open_rate': 42.3,
            'avg_click_rate': 18.7
        }
    },
    {
        'id': 'auto_002',
        'name': 'Abandoned Cart Recovery',
        'type': 'behavioral',
        'status': 'active',
        'trigger': {
            'type': 'cart_abandonment',
            'delay': 60  # minutes
        },
        'steps': [
            {
                'step': 1,
                'type': 'email',
                'template_id': 'template_004',
                'delay_hours': 1,
                'subject': 'You left something behind...'
            },
            {
                'step': 2,
                'type': 'email',
                'template_id': 'template_005',
                'delay_days': 1,
                'subject': 'Still interested? Here\'s 10% off'
            },
            {
                'step': 3,
                'type': 'email',
                'template_id': 'template_006',
                'delay_days': 3,
                'subject': 'Last chance - 15% off expires soon'
            }
        ],
        'created_date': '2023-12-01T00:00:00Z',
        'last_modified': '2024-01-15T11:30:00Z',
        'active_subscribers': 89,
        'completion_rate': 65.2,
        'performance': {
            'total_entered': 456,
            'completed': 297,
            'avg_open_rate': 35.8,
            'avg_click_rate': 22.1,
            'recovery_rate': 12.4
        }
    }
]

email_analytics = {
    'total_campaigns': len(email_campaigns),
    'active_automations': len([a for a in email_automations if a['status'] == 'active']),
    'total_subscribers': sum(lst['subscriber_count'] for lst in subscriber_lists),
    'active_subscribers': sum(lst['active_count'] for lst in subscriber_lists),
    'avg_open_rate': 38.7,
    'avg_click_rate': 18.2,
    'avg_unsubscribe_rate': 0.8,
    'monthly_growth_rate': 9.2,
    'campaign_performance': [
        {'month': '2023-12', 'sent': 15420, 'opened': 5963, 'clicked': 1087, 'open_rate': 38.7, 'click_rate': 18.2},
        {'month': '2024-01', 'sent': 18750, 'opened': 7312, 'clicked': 1425, 'open_rate': 39.0, 'click_rate': 19.5}
    ],
    'top_performing_campaigns': [
        {'name': 'Welcome Series - New Subscribers', 'open_rate': 38.1, 'click_rate': 19.5},
        {'name': 'Product Launch Announcement', 'open_rate': 42.3, 'click_rate': 21.8}
    ],
    'subscriber_growth': [
        {'date': '2024-01-15', 'new_subscribers': 45, 'unsubscribes': 8, 'net_growth': 37},
        {'date': '2024-01-16', 'new_subscribers': 52, 'unsubscribes': 6, 'net_growth': 46},
        {'date': '2024-01-17', 'new_subscribers': 38, 'unsubscribes': 12, 'net_growth': 26},
        {'date': '2024-01-18', 'new_subscribers': 61, 'unsubscribes': 9, 'net_growth': 52},
        {'date': '2024-01-19', 'new_subscribers': 43, 'unsubscribes': 7, 'net_growth': 36},
        {'date': '2024-01-20', 'new_subscribers': 55, 'unsubscribes': 11, 'net_growth': 44}
    ]
}

@email_ns.route('/campaigns')
class EmailCampaigns(Resource):
    @email_ns.doc('get_email_campaigns')
    @email_ns.marshal_list_with(email_campaign_model)
    def get(self):
        """Get all email campaigns"""
        try:
            status = request.args.get('status')
            campaign_type = request.args.get('type')
            
            filtered_campaigns = email_campaigns
            
            if status:
                filtered_campaigns = [c for c in filtered_campaigns if c['status'] == status]
            
            if campaign_type:
                filtered_campaigns = [c for c in filtered_campaigns if c['type'] == campaign_type]
            
            return {
                'success': True,
                'campaigns': filtered_campaigns,
                'total_campaigns': len(filtered_campaigns)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @email_ns.doc('create_email_campaign')
    @email_ns.expect(email_campaign_model)
    def post(self):
        """Create a new email campaign"""
        try:
            data = request.get_json()
            
            new_campaign = {
                'id': f"campaign_{uuid.uuid4().hex[:6]}",
                'name': data['name'],
                'subject': data['subject'],
                'status': data.get('status', 'draft'),
                'type': data.get('type', 'regular'),
                'sender_name': data.get('sender_name', 'Marketing Team'),
                'sender_email': data.get('sender_email', 'marketing@company.com'),
                'template_id': data.get('template_id'),
                'list_ids': data.get('list_ids', []),
                'content': data.get('content', {}),
                'scheduled_date': data.get('scheduled_date'),
                'sent_date': None,
                'created_date': datetime.now().isoformat() + 'Z',
                'stats': None,
                'settings': data.get('settings', {
                    'track_opens': True,
                    'track_clicks': True,
                    'auto_tweet': False,
                    'auto_fb_post': False
                })
            }
            
            email_campaigns.append(new_campaign)
            
            return {
                'success': True,
                'message': 'Email campaign created successfully',
                'campaign': new_campaign
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@email_ns.route('/campaigns/<string:campaign_id>')
class EmailCampaign(Resource):
    @email_ns.doc('get_email_campaign')
    def get(self, campaign_id):
        """Get a specific email campaign"""
        try:
            campaign = next((c for c in email_campaigns if c['id'] == campaign_id), None)
            
            if not campaign:
                return {'success': False, 'error': 'Campaign not found'}, 404
            
            return {
                'success': True,
                'campaign': campaign
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @email_ns.doc('update_email_campaign')
    def put(self, campaign_id):
        """Update an email campaign"""
        try:
            data = request.get_json()
            campaign = next((c for c in email_campaigns if c['id'] == campaign_id), None)
            
            if not campaign:
                return {'success': False, 'error': 'Campaign not found'}, 404
            
            # Update campaign fields
            for key, value in data.items():
                if key in campaign:
                    campaign[key] = value
            
            return {
                'success': True,
                'message': 'Campaign updated successfully',
                'campaign': campaign
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @email_ns.doc('delete_email_campaign')
    def delete(self, campaign_id):
        """Delete an email campaign"""
        try:
            global email_campaigns
            email_campaigns = [c for c in email_campaigns if c['id'] != campaign_id]
            
            return {
                'success': True,
                'message': 'Campaign deleted successfully'
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@email_ns.route('/campaigns/<string:campaign_id>/send')
class SendCampaign(Resource):
    @email_ns.doc('send_email_campaign')
    def post(self, campaign_id):
        """Send an email campaign"""
        try:
            campaign = next((c for c in email_campaigns if c['id'] == campaign_id), None)
            
            if not campaign:
                return {'success': False, 'error': 'Campaign not found'}, 404
            
            # Simulate sending
            campaign['status'] = 'sent'
            campaign['sent_date'] = datetime.now().isoformat() + 'Z'
            
            # Generate mock stats
            total_subscribers = sum(lst['active_count'] for lst in subscriber_lists if lst['id'] in campaign['list_ids'])
            campaign['stats'] = {
                'sent': total_subscribers,
                'delivered': int(total_subscribers * 0.96),
                'opened': int(total_subscribers * 0.38),
                'clicked': int(total_subscribers * 0.18),
                'bounced': int(total_subscribers * 0.04),
                'unsubscribed': int(total_subscribers * 0.008),
                'open_rate': 38.0,
                'click_rate': 18.0,
                'bounce_rate': 4.0,
                'unsubscribe_rate': 0.8
            }
            
            return {
                'success': True,
                'message': 'Campaign sent successfully',
                'campaign': campaign,
                'recipients': total_subscribers
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@email_ns.route('/templates')
class EmailTemplates(Resource):
    @email_ns.doc('get_email_templates')
    @email_ns.marshal_list_with(email_template_model)
    def get(self):
        """Get all email templates"""
        try:
            category = request.args.get('category')
            active_only = request.args.get('active_only', 'false').lower() == 'true'
            
            filtered_templates = email_templates
            
            if category:
                filtered_templates = [t for t in filtered_templates if t['category'] == category]
            
            if active_only:
                filtered_templates = [t for t in filtered_templates if t['is_active']]
            
            return {
                'success': True,
                'templates': filtered_templates,
                'total_templates': len(filtered_templates)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @email_ns.doc('create_email_template')
    @email_ns.expect(email_template_model)
    def post(self):
        """Create a new email template"""
        try:
            data = request.get_json()
            
            new_template = {
                'id': f"template_{uuid.uuid4().hex[:6]}",
                'name': data['name'],
                'category': data.get('category', 'General'),
                'subject': data.get('subject', ''),
                'html_content': data.get('html_content', ''),
                'text_content': data.get('text_content', ''),
                'thumbnail': data.get('thumbnail', ''),
                'variables': data.get('variables', []),
                'created_date': datetime.now().isoformat() + 'Z',
                'last_modified': datetime.now().isoformat() + 'Z',
                'usage_count': 0,
                'is_active': data.get('is_active', True)
            }
            
            email_templates.append(new_template)
            
            return {
                'success': True,
                'message': 'Email template created successfully',
                'template': new_template
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@email_ns.route('/lists')
class SubscriberLists(Resource):
    @email_ns.doc('get_subscriber_lists')
    @email_ns.marshal_list_with(subscriber_list_model)
    def get(self):
        """Get all subscriber lists"""
        try:
            return {
                'success': True,
                'lists': subscriber_lists,
                'total_lists': len(subscriber_lists),
                'total_subscribers': sum(lst['subscriber_count'] for lst in subscriber_lists)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @email_ns.doc('create_subscriber_list')
    @email_ns.expect(subscriber_list_model)
    def post(self):
        """Create a new subscriber list"""
        try:
            data = request.get_json()
            
            new_list = {
                'id': f"list_{uuid.uuid4().hex[:6]}",
                'name': data['name'],
                'description': data.get('description', ''),
                'subscriber_count': 0,
                'active_count': 0,
                'created_date': datetime.now().isoformat() + 'Z',
                'last_updated': datetime.now().isoformat() + 'Z',
                'tags': data.get('tags', []),
                'custom_fields': data.get('custom_fields', []),
                'opt_in_type': data.get('opt_in_type', 'double_opt_in'),
                'growth_rate': 0.0
            }
            
            subscriber_lists.append(new_list)
            
            return {
                'success': True,
                'message': 'Subscriber list created successfully',
                'list': new_list
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@email_ns.route('/subscribers')
class Subscribers(Resource):
    @email_ns.doc('get_subscribers')
    @email_ns.marshal_list_with(subscriber_model)
    def get(self):
        """Get all subscribers"""
        try:
            list_id = request.args.get('list_id')
            status = request.args.get('status')
            
            filtered_subscribers = subscribers
            
            if list_id:
                filtered_subscribers = [s for s in filtered_subscribers if list_id in s['list_memberships']]
            
            if status:
                filtered_subscribers = [s for s in filtered_subscribers if s['status'] == status]
            
            return {
                'success': True,
                'subscribers': filtered_subscribers,
                'total_subscribers': len(filtered_subscribers)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @email_ns.doc('add_subscriber')
    @email_ns.expect(subscriber_model)
    def post(self):
        """Add a new subscriber"""
        try:
            data = request.get_json()
            
            new_subscriber = {
                'id': f"sub_{uuid.uuid4().hex[:6]}",
                'email': data['email'],
                'first_name': data.get('first_name', ''),
                'last_name': data.get('last_name', ''),
                'status': data.get('status', 'active'),
                'subscribed_date': datetime.now().isoformat() + 'Z',
                'last_activity': datetime.now().isoformat() + 'Z',
                'tags': data.get('tags', []),
                'custom_fields': data.get('custom_fields', {}),
                'engagement_score': 50,  # Default score
                'list_memberships': data.get('list_memberships', []),
                'preferences': data.get('preferences', {})
            }
            
            subscribers.append(new_subscriber)
            
            # Update list counts
            for list_id in new_subscriber['list_memberships']:
                subscriber_list = next((lst for lst in subscriber_lists if lst['id'] == list_id), None)
                if subscriber_list:
                    subscriber_list['subscriber_count'] += 1
                    subscriber_list['active_count'] += 1
                    subscriber_list['last_updated'] = datetime.now().isoformat() + 'Z'
            
            return {
                'success': True,
                'message': 'Subscriber added successfully',
                'subscriber': new_subscriber
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@email_ns.route('/automations')
class EmailAutomations(Resource):
    @email_ns.doc('get_email_automations')
    @email_ns.marshal_list_with(automation_model)
    def get(self):
        """Get all email automations"""
        try:
            automation_type = request.args.get('type')
            status = request.args.get('status')
            
            filtered_automations = email_automations
            
            if automation_type:
                filtered_automations = [a for a in filtered_automations if a['type'] == automation_type]
            
            if status:
                filtered_automations = [a for a in filtered_automations if a['status'] == status]
            
            return {
                'success': True,
                'automations': filtered_automations,
                'total_automations': len(filtered_automations)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @email_ns.doc('create_email_automation')
    @email_ns.expect(automation_model)
    def post(self):
        """Create a new email automation"""
        try:
            data = request.get_json()
            
            new_automation = {
                'id': f"auto_{uuid.uuid4().hex[:6]}",
                'name': data['name'],
                'type': data['type'],
                'status': data.get('status', 'draft'),
                'trigger': data.get('trigger', {}),
                'steps': data.get('steps', []),
                'created_date': datetime.now().isoformat() + 'Z',
                'last_modified': datetime.now().isoformat() + 'Z',
                'active_subscribers': 0,
                'completion_rate': 0.0,
                'performance': {
                    'total_entered': 0,
                    'completed': 0,
                    'avg_open_rate': 0.0,
                    'avg_click_rate': 0.0
                }
            }
            
            email_automations.append(new_automation)
            
            return {
                'success': True,
                'message': 'Email automation created successfully',
                'automation': new_automation
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@email_ns.route('/analytics')
class EmailAnalytics(Resource):
    @email_ns.doc('get_email_analytics')
    def get(self):
        """Get email marketing analytics"""
        try:
            date_range = request.args.get('date_range', '30')
            
            return {
                'success': True,
                'analytics': email_analytics
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@email_ns.route('/test-send')
class TestSend(Resource):
    @email_ns.doc('send_test_email')
    def post(self):
        """Send a test email"""
        try:
            data = request.get_json()
            
            test_result = {
                'success': True,
                'message': 'Test email sent successfully',
                'sent_to': data.get('test_email', 'test@example.com'),
                'template_id': data.get('template_id'),
                'sent_at': datetime.now().isoformat() + 'Z'
            }
            
            return test_result
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

# Register routes with Flask app
def register_email_marketing_routes(app):
    """Register email marketing routes with the Flask app"""
    from swagger_config import api
    # Add the namespace to the API instance
    api.add_namespace(email_ns)
    app.register_blueprint(email_marketing_bp, url_prefix='/api')