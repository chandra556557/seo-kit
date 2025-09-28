"""
Lead Generation API Module
Handles lead forms, tracking, scoring, nurturing campaigns, and analytics
"""

from flask import Blueprint, request, jsonify
from flask_restx import Resource, fields
from datetime import datetime, timedelta
import json
from typing import Dict, List, Any
import uuid
from swagger_config import lead_generation_ns

# Create blueprint
lead_generation_bp = Blueprint('lead_generation', __name__)

# Use namespace from swagger_config
lead_ns = lead_generation_ns

# Data models for Swagger documentation
lead_form_model = lead_ns.model('LeadForm', {
    'id': fields.String(required=True, description='Form ID'),
    'name': fields.String(required=True, description='Form name'),
    'title': fields.String(description='Form title'),
    'description': fields.String(description='Form description'),
    'status': fields.String(description='Form status'),
    'form_type': fields.String(description='Type of form'),
    'fields': fields.List(fields.Raw, description='Form fields configuration'),
    'settings': fields.Raw(description='Form settings'),
    'styling': fields.Raw(description='Form styling options'),
    'integrations': fields.List(fields.String, description='Connected integrations'),
    'created_date': fields.String(description='Creation date'),
    'last_modified': fields.String(description='Last modification date'),
    'submissions_count': fields.Integer(description='Total submissions'),
    'conversion_rate': fields.Float(description='Form conversion rate'),
    'embed_code': fields.String(description='Form embed code')
})

lead_model = lead_ns.model('Lead', {
    'id': fields.String(required=True, description='Lead ID'),
    'email': fields.String(required=True, description='Lead email'),
    'first_name': fields.String(description='First name'),
    'last_name': fields.String(description='Last name'),
    'company': fields.String(description='Company name'),
    'job_title': fields.String(description='Job title'),
    'phone': fields.String(description='Phone number'),
    'status': fields.String(description='Lead status'),
    'source': fields.String(description='Lead source'),
    'form_id': fields.String(description='Source form ID'),
    'score': fields.Integer(description='Lead score'),
    'tags': fields.List(fields.String, description='Lead tags'),
    'custom_fields': fields.Raw(description='Custom field values'),
    'created_date': fields.String(description='Creation date'),
    'last_activity': fields.String(description='Last activity date'),
    'activities': fields.List(fields.Raw, description='Lead activities'),
    'nurture_campaigns': fields.List(fields.String, description='Active nurture campaigns'),
    'conversion_probability': fields.Float(description='Conversion probability percentage')
})

nurture_campaign_model = lead_ns.model('NurtureCampaign', {
    'id': fields.String(required=True, description='Campaign ID'),
    'name': fields.String(required=True, description='Campaign name'),
    'description': fields.String(description='Campaign description'),
    'status': fields.String(description='Campaign status'),
    'campaign_type': fields.String(description='Type of nurture campaign'),
    'trigger_conditions': fields.Raw(description='Campaign trigger conditions'),
    'steps': fields.List(fields.Raw, description='Campaign steps'),
    'target_audience': fields.Raw(description='Target audience criteria'),
    'created_date': fields.String(description='Creation date'),
    'last_modified': fields.String(description='Last modification date'),
    'active_leads': fields.Integer(description='Number of active leads'),
    'completed_leads': fields.Integer(description='Number of completed leads'),
    'conversion_rate': fields.Float(description='Campaign conversion rate'),
    'performance_metrics': fields.Raw(description='Performance metrics')
})

lead_scoring_rule_model = lead_ns.model('LeadScoringRule', {
    'id': fields.String(required=True, description='Rule ID'),
    'name': fields.String(required=True, description='Rule name'),
    'description': fields.String(description='Rule description'),
    'condition': fields.Raw(description='Scoring condition'),
    'points': fields.Integer(description='Points awarded'),
    'rule_type': fields.String(description='Type of scoring rule'),
    'is_active': fields.Boolean(description='Rule active status'),
    'created_date': fields.String(description='Creation date'),
    'last_modified': fields.String(description='Last modification date'),
    'usage_count': fields.Integer(description='Number of times rule was applied')
})

# Mock data storage
lead_forms = [
    {
        'id': 'form_001',
        'name': 'Newsletter Signup',
        'title': 'Stay Updated with Our Latest News',
        'description': 'Subscribe to our newsletter for industry insights and updates',
        'status': 'active',
        'form_type': 'newsletter',
        'fields': [
            {'name': 'email', 'type': 'email', 'label': 'Email Address', 'required': True, 'placeholder': 'Enter your email'},
            {'name': 'first_name', 'type': 'text', 'label': 'First Name', 'required': True, 'placeholder': 'Your first name'},
            {'name': 'company', 'type': 'text', 'label': 'Company', 'required': False, 'placeholder': 'Company name'}
        ],
        'settings': {
            'redirect_url': '/thank-you',
            'send_confirmation': True,
            'double_opt_in': True,
            'notification_email': 'leads@company.com'
        },
        'styling': {
            'theme': 'modern',
            'primary_color': '#007bff',
            'button_text': 'Subscribe Now',
            'font_family': 'Arial, sans-serif'
        },
        'integrations': ['mailchimp', 'hubspot'],
        'created_date': '2023-11-01T00:00:00Z',
        'last_modified': '2024-01-15T10:30:00Z',
        'submissions_count': 1247,
        'conversion_rate': 12.5,
        'embed_code': '<iframe src="/forms/embed/form_001" width="400" height="300"></iframe>'
    },
    {
        'id': 'form_002',
        'name': 'Free Trial Request',
        'title': 'Start Your Free 14-Day Trial',
        'description': 'Get full access to all features with no commitment',
        'status': 'active',
        'form_type': 'trial',
        'fields': [
            {'name': 'email', 'type': 'email', 'label': 'Business Email', 'required': True, 'placeholder': 'your@company.com'},
            {'name': 'first_name', 'type': 'text', 'label': 'First Name', 'required': True, 'placeholder': 'First name'},
            {'name': 'last_name', 'type': 'text', 'label': 'Last Name', 'required': True, 'placeholder': 'Last name'},
            {'name': 'company', 'type': 'text', 'label': 'Company Name', 'required': True, 'placeholder': 'Company name'},
            {'name': 'job_title', 'type': 'text', 'label': 'Job Title', 'required': False, 'placeholder': 'Your role'},
            {'name': 'phone', 'type': 'tel', 'label': 'Phone Number', 'required': False, 'placeholder': '+1 (555) 123-4567'},
            {'name': 'company_size', 'type': 'select', 'label': 'Company Size', 'required': True, 'options': ['1-10', '11-50', '51-200', '201-1000', '1000+']}
        ],
        'settings': {
            'redirect_url': '/trial-setup',
            'send_confirmation': True,
            'double_opt_in': False,
            'notification_email': 'sales@company.com',
            'auto_assign_sales_rep': True
        },
        'styling': {
            'theme': 'professional',
            'primary_color': '#28a745',
            'button_text': 'Start Free Trial',
            'font_family': 'Roboto, sans-serif'
        },
        'integrations': ['salesforce', 'hubspot', 'slack'],
        'created_date': '2023-12-01T00:00:00Z',
        'last_modified': '2024-01-20T14:45:00Z',
        'submissions_count': 892,
        'conversion_rate': 8.7,
        'embed_code': '<iframe src="/forms/embed/form_002" width="500" height="600"></iframe>'
    },
    {
        'id': 'form_003',
        'name': 'Contact Us',
        'title': 'Get in Touch',
        'description': 'Have questions? We\'d love to hear from you',
        'status': 'active',
        'form_type': 'contact',
        'fields': [
            {'name': 'first_name', 'type': 'text', 'label': 'First Name', 'required': True, 'placeholder': 'First name'},
            {'name': 'last_name', 'type': 'text', 'label': 'Last Name', 'required': True, 'placeholder': 'Last name'},
            {'name': 'email', 'type': 'email', 'label': 'Email', 'required': True, 'placeholder': 'your@email.com'},
            {'name': 'phone', 'type': 'tel', 'label': 'Phone', 'required': False, 'placeholder': 'Phone number'},
            {'name': 'subject', 'type': 'select', 'label': 'Subject', 'required': True, 'options': ['General Inquiry', 'Sales', 'Support', 'Partnership']},
            {'name': 'message', 'type': 'textarea', 'label': 'Message', 'required': True, 'placeholder': 'Tell us how we can help...'}
        ],
        'settings': {
            'redirect_url': '/contact-thank-you',
            'send_confirmation': True,
            'double_opt_in': False,
            'notification_email': 'contact@company.com',
            'auto_response': True
        },
        'styling': {
            'theme': 'minimal',
            'primary_color': '#6c757d',
            'button_text': 'Send Message',
            'font_family': 'Open Sans, sans-serif'
        },
        'integrations': ['zendesk', 'slack'],
        'created_date': '2023-10-15T00:00:00Z',
        'last_modified': '2024-01-10T09:20:00Z',
        'submissions_count': 2156,
        'conversion_rate': 15.3,
        'embed_code': '<iframe src="/forms/embed/form_003" width="450" height="500"></iframe>'
    }
]

leads = [
    {
        'id': 'lead_001',
        'email': 'john.smith@techcorp.com',
        'first_name': 'John',
        'last_name': 'Smith',
        'company': 'TechCorp Solutions',
        'job_title': 'Marketing Director',
        'phone': '+1-555-0123',
        'status': 'qualified',
        'source': 'website_form',
        'form_id': 'form_002',
        'score': 85,
        'tags': ['hot_lead', 'enterprise', 'marketing'],
        'custom_fields': {
            'company_size': '201-1000',
            'budget': '$10,000-$50,000',
            'timeline': '1-3 months',
            'pain_points': ['lead generation', 'analytics']
        },
        'created_date': '2024-01-18T14:30:00Z',
        'last_activity': '2024-01-21T16:45:00Z',
        'activities': [
            {'type': 'form_submission', 'date': '2024-01-18T14:30:00Z', 'details': 'Submitted free trial form'},
            {'type': 'email_opened', 'date': '2024-01-19T09:15:00Z', 'details': 'Opened welcome email'},
            {'type': 'page_visit', 'date': '2024-01-20T11:20:00Z', 'details': 'Visited pricing page'},
            {'type': 'email_clicked', 'date': '2024-01-21T16:45:00Z', 'details': 'Clicked demo request link'}
        ],
        'nurture_campaigns': ['trial_nurture', 'enterprise_sequence'],
        'conversion_probability': 78.5
    },
    {
        'id': 'lead_002',
        'email': 'sarah.johnson@startup.io',
        'first_name': 'Sarah',
        'last_name': 'Johnson',
        'company': 'Startup.io',
        'job_title': 'Founder',
        'phone': '+1-555-0456',
        'status': 'new',
        'source': 'social_media',
        'form_id': 'form_001',
        'score': 45,
        'tags': ['startup', 'founder', 'newsletter'],
        'custom_fields': {
            'company_size': '1-10',
            'budget': '$1,000-$5,000',
            'timeline': '6+ months',
            'industry': 'Technology'
        },
        'created_date': '2024-01-20T10:15:00Z',
        'last_activity': '2024-01-20T10:15:00Z',
        'activities': [
            {'type': 'form_submission', 'date': '2024-01-20T10:15:00Z', 'details': 'Subscribed to newsletter'}
        ],
        'nurture_campaigns': ['newsletter_welcome'],
        'conversion_probability': 32.1
    },
    {
        'id': 'lead_003',
        'email': 'mike.chen@enterprise.com',
        'first_name': 'Mike',
        'last_name': 'Chen',
        'company': 'Enterprise Corp',
        'job_title': 'VP of Sales',
        'phone': '+1-555-0789',
        'status': 'contacted',
        'source': 'referral',
        'form_id': 'form_003',
        'score': 92,
        'tags': ['enterprise', 'high_value', 'sales'],
        'custom_fields': {
            'company_size': '1000+',
            'budget': '$100,000+',
            'timeline': 'Immediate',
            'referral_source': 'Existing customer'
        },
        'created_date': '2024-01-16T13:45:00Z',
        'last_activity': '2024-01-21T14:30:00Z',
        'activities': [
            {'type': 'form_submission', 'date': '2024-01-16T13:45:00Z', 'details': 'Submitted contact form'},
            {'type': 'phone_call', 'date': '2024-01-17T15:00:00Z', 'details': 'Initial discovery call'},
            {'type': 'email_opened', 'date': '2024-01-18T08:30:00Z', 'details': 'Opened follow-up email'},
            {'type': 'meeting_scheduled', 'date': '2024-01-19T11:00:00Z', 'details': 'Scheduled demo meeting'},
            {'type': 'demo_attended', 'date': '2024-01-21T14:30:00Z', 'details': 'Attended product demo'}
        ],
        'nurture_campaigns': ['enterprise_vip'],
        'conversion_probability': 89.3
    }
]

nurture_campaigns = [
    {
        'id': 'nurture_001',
        'name': 'Trial Nurture Sequence',
        'description': 'Nurture sequence for free trial users',
        'status': 'active',
        'campaign_type': 'trial_nurture',
        'trigger_conditions': {
            'form_id': 'form_002',
            'lead_status': 'new',
            'delay_hours': 1
        },
        'steps': [
            {
                'step': 1,
                'type': 'email',
                'delay_hours': 1,
                'subject': 'Welcome to your free trial!',
                'template': 'trial_welcome',
                'conditions': None
            },
            {
                'step': 2,
                'type': 'email',
                'delay_days': 3,
                'subject': 'Getting the most from your trial',
                'template': 'trial_tips',
                'conditions': {'activity': 'trial_started'}
            },
            {
                'step': 3,
                'type': 'email',
                'delay_days': 7,
                'subject': 'Your trial is halfway through',
                'template': 'trial_midpoint',
                'conditions': {'activity': 'trial_active'}
            },
            {
                'step': 4,
                'type': 'email',
                'delay_days': 12,
                'subject': 'Don\'t lose your progress - upgrade now',
                'template': 'trial_ending',
                'conditions': {'activity': 'trial_active'}
            },
            {
                'step': 5,
                'type': 'task',
                'delay_days': 14,
                'action': 'sales_follow_up',
                'conditions': {'status': 'trial_expired', 'engagement': 'high'}
            }
        ],
        'target_audience': {
            'form_ids': ['form_002'],
            'lead_score_min': 30,
            'company_size': ['11-50', '51-200', '201-1000', '1000+']
        },
        'created_date': '2023-12-01T00:00:00Z',
        'last_modified': '2024-01-15T11:20:00Z',
        'active_leads': 156,
        'completed_leads': 89,
        'conversion_rate': 23.5,
        'performance_metrics': {
            'total_entered': 245,
            'step_completion_rates': [98.0, 87.5, 72.3, 58.9, 34.2],
            'avg_engagement_score': 67.8,
            'conversion_to_paid': 23.5
        }
    },
    {
        'id': 'nurture_002',
        'name': 'Newsletter Welcome Series',
        'description': 'Welcome series for newsletter subscribers',
        'status': 'active',
        'campaign_type': 'welcome',
        'trigger_conditions': {
            'form_id': 'form_001',
            'lead_status': 'new',
            'delay_hours': 2
        },
        'steps': [
            {
                'step': 1,
                'type': 'email',
                'delay_hours': 2,
                'subject': 'Welcome to our community!',
                'template': 'newsletter_welcome',
                'conditions': None
            },
            {
                'step': 2,
                'type': 'email',
                'delay_days': 3,
                'subject': 'Your first industry insights',
                'template': 'newsletter_insights',
                'conditions': {'activity': 'email_opened'}
            },
            {
                'step': 3,
                'type': 'email',
                'delay_days': 7,
                'subject': 'Exclusive resources for subscribers',
                'template': 'newsletter_resources',
                'conditions': {'engagement': 'medium'}
            }
        ],
        'target_audience': {
            'form_ids': ['form_001'],
            'lead_score_min': 10,
            'tags': ['newsletter']
        },
        'created_date': '2023-11-01T00:00:00Z',
        'last_modified': '2024-01-10T09:45:00Z',
        'active_leads': 423,
        'completed_leads': 1247,
        'conversion_rate': 8.7,
        'performance_metrics': {
            'total_entered': 1670,
            'step_completion_rates': [95.2, 78.9, 65.4],
            'avg_engagement_score': 45.3,
            'conversion_to_trial': 8.7
        }
    },
    {
        'id': 'nurture_003',
        'name': 'Enterprise VIP Sequence',
        'description': 'High-touch nurture for enterprise prospects',
        'status': 'active',
        'campaign_type': 'enterprise',
        'trigger_conditions': {
            'lead_score_min': 80,
            'company_size': ['1000+'],
            'delay_hours': 0.5
        },
        'steps': [
            {
                'step': 1,
                'type': 'task',
                'delay_minutes': 30,
                'action': 'sales_notification',
                'conditions': None
            },
            {
                'step': 2,
                'type': 'email',
                'delay_hours': 2,
                'subject': 'Thank you for your interest - let\'s connect',
                'template': 'enterprise_welcome',
                'conditions': None
            },
            {
                'step': 3,
                'type': 'task',
                'delay_days': 1,
                'action': 'schedule_call',
                'conditions': {'activity': 'email_opened'}
            },
            {
                'step': 4,
                'type': 'email',
                'delay_days': 3,
                'subject': 'Custom solution for {{company}}',
                'template': 'enterprise_proposal',
                'conditions': {'activity': 'call_completed'}
            }
        ],
        'target_audience': {
            'lead_score_min': 80,
            'company_size': ['1000+'],
            'tags': ['enterprise', 'high_value']
        },
        'created_date': '2024-01-01T00:00:00Z',
        'last_modified': '2024-01-18T16:30:00Z',
        'active_leads': 23,
        'completed_leads': 12,
        'conversion_rate': 58.3,
        'performance_metrics': {
            'total_entered': 35,
            'step_completion_rates': [100.0, 94.3, 85.7, 71.4],
            'avg_engagement_score': 89.2,
            'conversion_to_customer': 58.3
        }
    }
]

lead_scoring_rules = [
    {
        'id': 'rule_001',
        'name': 'Form Submission - Free Trial',
        'description': 'Points for submitting free trial form',
        'condition': {
            'type': 'form_submission',
            'form_id': 'form_002'
        },
        'points': 25,
        'rule_type': 'behavioral',
        'is_active': True,
        'created_date': '2023-11-01T00:00:00Z',
        'last_modified': '2024-01-10T14:20:00Z',
        'usage_count': 892
    },
    {
        'id': 'rule_002',
        'name': 'Email Engagement - High',
        'description': 'Points for high email engagement (opens + clicks)',
        'condition': {
            'type': 'email_engagement',
            'opens_min': 3,
            'clicks_min': 1,
            'timeframe_days': 7
        },
        'points': 15,
        'rule_type': 'engagement',
        'is_active': True,
        'created_date': '2023-11-01T00:00:00Z',
        'last_modified': '2024-01-05T10:15:00Z',
        'usage_count': 1456
    },
    {
        'id': 'rule_003',
        'name': 'Company Size - Enterprise',
        'description': 'Points for enterprise company size',
        'condition': {
            'type': 'demographic',
            'field': 'company_size',
            'values': ['1000+']
        },
        'points': 30,
        'rule_type': 'demographic',
        'is_active': True,
        'created_date': '2023-11-01T00:00:00Z',
        'last_modified': '2023-12-15T16:45:00Z',
        'usage_count': 234
    },
    {
        'id': 'rule_004',
        'name': 'Job Title - Decision Maker',
        'description': 'Points for decision maker job titles',
        'condition': {
            'type': 'demographic',
            'field': 'job_title',
            'contains': ['CEO', 'CTO', 'VP', 'Director', 'Manager', 'Founder']
        },
        'points': 20,
        'rule_type': 'demographic',
        'is_active': True,
        'created_date': '2023-11-01T00:00:00Z',
        'last_modified': '2024-01-08T12:30:00Z',
        'usage_count': 567
    },
    {
        'id': 'rule_005',
        'name': 'Website Activity - Pricing Page',
        'description': 'Points for visiting pricing page',
        'condition': {
            'type': 'page_visit',
            'page_url': '/pricing',
            'visits_min': 1
        },
        'points': 10,
        'rule_type': 'behavioral',
        'is_active': True,
        'created_date': '2023-11-15T00:00:00Z',
        'last_modified': '2024-01-12T09:20:00Z',
        'usage_count': 789
    }
]

lead_analytics = {
    'total_leads': len(leads),
    'new_leads_this_month': 156,
    'qualified_leads': len([l for l in leads if l['status'] == 'qualified']),
    'conversion_rate': 12.8,
    'avg_lead_score': 67.3,
    'top_lead_sources': [
        {'source': 'website_form', 'count': 892, 'percentage': 45.2},
        {'source': 'social_media', 'count': 567, 'percentage': 28.7},
        {'source': 'referral', 'count': 234, 'percentage': 11.9},
        {'source': 'paid_ads', 'count': 189, 'percentage': 9.6},
        {'source': 'organic_search', 'count': 89, 'percentage': 4.5}
    ],
    'lead_score_distribution': [
        {'range': '0-20', 'count': 234, 'percentage': 11.9},
        {'range': '21-40', 'count': 456, 'percentage': 23.1},
        {'range': '41-60', 'count': 567, 'percentage': 28.7},
        {'range': '61-80', 'count': 445, 'percentage': 22.5},
        {'range': '81-100', 'count': 271, 'percentage': 13.7}
    ],
    'monthly_lead_trend': [
        {'month': '2023-09', 'leads': 145, 'qualified': 18, 'converted': 3},
        {'month': '2023-10', 'leads': 189, 'qualified': 24, 'converted': 5},
        {'month': '2023-11', 'leads': 234, 'qualified': 31, 'converted': 7},
        {'month': '2023-12', 'leads': 267, 'qualified': 38, 'converted': 9},
        {'month': '2024-01', 'leads': 298, 'qualified': 45, 'converted': 12}
    ],
    'form_performance': [
        {'form_name': 'Free Trial Request', 'submissions': 892, 'conversion_rate': 8.7, 'avg_score': 72.3},
        {'form_name': 'Contact Us', 'submissions': 2156, 'conversion_rate': 15.3, 'avg_score': 58.9},
        {'form_name': 'Newsletter Signup', 'submissions': 1247, 'conversion_rate': 12.5, 'avg_score': 41.2}
    ],
    'nurture_campaign_performance': [
        {'campaign': 'Trial Nurture Sequence', 'active_leads': 156, 'conversion_rate': 23.5, 'avg_engagement': 67.8},
        {'campaign': 'Newsletter Welcome Series', 'active_leads': 423, 'conversion_rate': 8.7, 'avg_engagement': 45.3},
        {'campaign': 'Enterprise VIP Sequence', 'active_leads': 23, 'conversion_rate': 58.3, 'avg_engagement': 89.2}
    ]
}

@lead_ns.route('/forms')
class LeadForms(Resource):
    @lead_ns.doc('get_lead_forms')
    @lead_ns.marshal_list_with(lead_form_model)
    def get(self):
        """Get all lead forms"""
        try:
            status = request.args.get('status')
            form_type = request.args.get('type')
            
            filtered_forms = lead_forms
            
            if status:
                filtered_forms = [f for f in filtered_forms if f['status'] == status]
            
            if form_type:
                filtered_forms = [f for f in filtered_forms if f['form_type'] == form_type]
            
            return {
                'success': True,
                'forms': filtered_forms,
                'total_forms': len(filtered_forms)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @lead_ns.doc('create_lead_form')
    @lead_ns.expect(lead_form_model)
    def post(self):
        """Create a new lead form"""
        try:
            data = request.get_json()
            
            new_form = {
                'id': f"form_{uuid.uuid4().hex[:6]}",
                'name': data['name'],
                'title': data.get('title', ''),
                'description': data.get('description', ''),
                'status': data.get('status', 'draft'),
                'form_type': data.get('form_type', 'general'),
                'fields': data.get('fields', []),
                'settings': data.get('settings', {}),
                'styling': data.get('styling', {}),
                'integrations': data.get('integrations', []),
                'created_date': datetime.now().isoformat() + 'Z',
                'last_modified': datetime.now().isoformat() + 'Z',
                'submissions_count': 0,
                'conversion_rate': 0.0,
                'embed_code': f'<iframe src="/forms/embed/{new_form["id"]}" width="400" height="300"></iframe>'
            }
            
            lead_forms.append(new_form)
            
            return {
                'success': True,
                'message': 'Lead form created successfully',
                'form': new_form
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@lead_ns.route('/forms/<string:form_id>')
class LeadForm(Resource):
    @lead_ns.doc('get_lead_form')
    def get(self, form_id):
        """Get a specific lead form"""
        try:
            form = next((f for f in lead_forms if f['id'] == form_id), None)
            
            if not form:
                return {'success': False, 'error': 'Form not found'}, 404
            
            return {
                'success': True,
                'form': form
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @lead_ns.doc('update_lead_form')
    def put(self, form_id):
        """Update a lead form"""
        try:
            data = request.get_json()
            form = next((f for f in lead_forms if f['id'] == form_id), None)
            
            if not form:
                return {'success': False, 'error': 'Form not found'}, 404
            
            # Update form fields
            for key, value in data.items():
                if key in form:
                    form[key] = value
            
            form['last_modified'] = datetime.now().isoformat() + 'Z'
            
            return {
                'success': True,
                'message': 'Form updated successfully',
                'form': form
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @lead_ns.doc('delete_lead_form')
    def delete(self, form_id):
        """Delete a lead form"""
        try:
            global lead_forms
            lead_forms = [f for f in lead_forms if f['id'] != form_id]
            
            return {
                'success': True,
                'message': 'Form deleted successfully'
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@lead_ns.route('/forms/<string:form_id>/submit')
class FormSubmission(Resource):
    @lead_ns.doc('submit_lead_form')
    def post(self, form_id):
        """Submit a lead form"""
        try:
            data = request.get_json()
            form = next((f for f in lead_forms if f['id'] == form_id), None)
            
            if not form:
                return {'success': False, 'error': 'Form not found'}, 404
            
            # Create new lead from form submission
            new_lead = {
                'id': f"lead_{uuid.uuid4().hex[:6]}",
                'email': data.get('email', ''),
                'first_name': data.get('first_name', ''),
                'last_name': data.get('last_name', ''),
                'company': data.get('company', ''),
                'job_title': data.get('job_title', ''),
                'phone': data.get('phone', ''),
                'status': 'new',
                'source': 'website_form',
                'form_id': form_id,
                'score': 10,  # Base score for form submission
                'tags': [form['form_type']],
                'custom_fields': {k: v for k, v in data.items() if k not in ['email', 'first_name', 'last_name', 'company', 'job_title', 'phone']},
                'created_date': datetime.now().isoformat() + 'Z',
                'last_activity': datetime.now().isoformat() + 'Z',
                'activities': [
                    {
                        'type': 'form_submission',
                        'date': datetime.now().isoformat() + 'Z',
                        'details': f'Submitted {form["name"]} form'
                    }
                ],
                'nurture_campaigns': [],
                'conversion_probability': 25.0
            }
            
            leads.append(new_lead)
            
            # Update form submission count
            form['submissions_count'] += 1
            
            return {
                'success': True,
                'message': 'Form submitted successfully',
                'lead_id': new_lead['id'],
                'redirect_url': form['settings'].get('redirect_url', '/thank-you')
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@lead_ns.route('/leads')
class Leads(Resource):
    @lead_ns.doc('get_leads')
    @lead_ns.marshal_list_with(lead_model)
    def get(self):
        """Get all leads"""
        try:
            status = request.args.get('status')
            source = request.args.get('source')
            min_score = request.args.get('min_score', type=int)
            tag = request.args.get('tag')
            
            filtered_leads = leads
            
            if status:
                filtered_leads = [l for l in filtered_leads if l['status'] == status]
            
            if source:
                filtered_leads = [l for l in filtered_leads if l['source'] == source]
            
            if min_score:
                filtered_leads = [l for l in filtered_leads if l['score'] >= min_score]
            
            if tag:
                filtered_leads = [l for l in filtered_leads if tag in l['tags']]
            
            return {
                'success': True,
                'leads': filtered_leads,
                'total_leads': len(filtered_leads)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @lead_ns.doc('create_lead')
    @lead_ns.expect(lead_model)
    def post(self):
        """Create a new lead"""
        try:
            data = request.get_json()
            
            new_lead = {
                'id': f"lead_{uuid.uuid4().hex[:6]}",
                'email': data['email'],
                'first_name': data.get('first_name', ''),
                'last_name': data.get('last_name', ''),
                'company': data.get('company', ''),
                'job_title': data.get('job_title', ''),
                'phone': data.get('phone', ''),
                'status': data.get('status', 'new'),
                'source': data.get('source', 'manual'),
                'form_id': data.get('form_id'),
                'score': data.get('score', 10),
                'tags': data.get('tags', []),
                'custom_fields': data.get('custom_fields', {}),
                'created_date': datetime.now().isoformat() + 'Z',
                'last_activity': datetime.now().isoformat() + 'Z',
                'activities': [
                    {
                        'type': 'lead_created',
                        'date': datetime.now().isoformat() + 'Z',
                        'details': 'Lead created manually'
                    }
                ],
                'nurture_campaigns': data.get('nurture_campaigns', []),
                'conversion_probability': data.get('conversion_probability', 25.0)
            }
            
            leads.append(new_lead)
            
            return {
                'success': True,
                'message': 'Lead created successfully',
                'lead': new_lead
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@lead_ns.route('/leads/<string:lead_id>')
class Lead(Resource):
    @lead_ns.doc('get_lead')
    def get(self, lead_id):
        """Get a specific lead"""
        try:
            lead = next((l for l in leads if l['id'] == lead_id), None)
            
            if not lead:
                return {'success': False, 'error': 'Lead not found'}, 404
            
            return {
                'success': True,
                'lead': lead
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @lead_ns.doc('update_lead')
    def put(self, lead_id):
        """Update a lead"""
        try:
            data = request.get_json()
            lead = next((l for l in leads if l['id'] == lead_id), None)
            
            if not lead:
                return {'success': False, 'error': 'Lead not found'}, 404
            
            # Update lead fields
            for key, value in data.items():
                if key in lead:
                    lead[key] = value
            
            lead['last_activity'] = datetime.now().isoformat() + 'Z'
            
            # Add activity record
            lead['activities'].append({
                'type': 'lead_updated',
                'date': datetime.now().isoformat() + 'Z',
                'details': 'Lead information updated'
            })
            
            return {
                'success': True,
                'message': 'Lead updated successfully',
                'lead': lead
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@lead_ns.route('/leads/<string:lead_id>/score')
class LeadScoring(Resource):
    @lead_ns.doc('update_lead_score')
    def put(self, lead_id):
        """Update lead score"""
        try:
            data = request.get_json()
            lead = next((l for l in leads if l['id'] == lead_id), None)
            
            if not lead:
                return {'success': False, 'error': 'Lead not found'}, 404
            
            old_score = lead['score']
            new_score = data.get('score', old_score)
            reason = data.get('reason', 'Manual score update')
            
            lead['score'] = new_score
            lead['last_activity'] = datetime.now().isoformat() + 'Z'
            
            # Add activity record
            lead['activities'].append({
                'type': 'score_updated',
                'date': datetime.now().isoformat() + 'Z',
                'details': f'Score changed from {old_score} to {new_score}: {reason}'
            })
            
            return {
                'success': True,
                'message': 'Lead score updated successfully',
                'lead': lead,
                'score_change': new_score - old_score
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@lead_ns.route('/nurture-campaigns')
class NurtureCampaigns(Resource):
    @lead_ns.doc('get_nurture_campaigns')
    @lead_ns.marshal_list_with(nurture_campaign_model)
    def get(self):
        """Get all nurture campaigns"""
        try:
            status = request.args.get('status')
            campaign_type = request.args.get('type')
            
            filtered_campaigns = nurture_campaigns
            
            if status:
                filtered_campaigns = [c for c in filtered_campaigns if c['status'] == status]
            
            if campaign_type:
                filtered_campaigns = [c for c in filtered_campaigns if c['campaign_type'] == campaign_type]
            
            return {
                'success': True,
                'campaigns': filtered_campaigns,
                'total_campaigns': len(filtered_campaigns)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @lead_ns.doc('create_nurture_campaign')
    @lead_ns.expect(nurture_campaign_model)
    def post(self):
        """Create a new nurture campaign"""
        try:
            data = request.get_json()
            
            new_campaign = {
                'id': f"nurture_{uuid.uuid4().hex[:6]}",
                'name': data['name'],
                'description': data.get('description', ''),
                'status': data.get('status', 'draft'),
                'campaign_type': data['campaign_type'],
                'trigger_conditions': data.get('trigger_conditions', {}),
                'steps': data.get('steps', []),
                'target_audience': data.get('target_audience', {}),
                'created_date': datetime.now().isoformat() + 'Z',
                'last_modified': datetime.now().isoformat() + 'Z',
                'active_leads': 0,
                'completed_leads': 0,
                'conversion_rate': 0.0,
                'performance_metrics': {
                    'total_entered': 0,
                    'step_completion_rates': [],
                    'avg_engagement_score': 0.0,
                    'conversion_to_customer': 0.0
                }
            }
            
            nurture_campaigns.append(new_campaign)
            
            return {
                'success': True,
                'message': 'Nurture campaign created successfully',
                'campaign': new_campaign
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@lead_ns.route('/scoring-rules')
class LeadScoringRules(Resource):
    @lead_ns.doc('get_scoring_rules')
    @lead_ns.marshal_list_with(lead_scoring_rule_model)
    def get(self):
        """Get all lead scoring rules"""
        try:
            rule_type = request.args.get('type')
            active_only = request.args.get('active_only', 'false').lower() == 'true'
            
            filtered_rules = lead_scoring_rules
            
            if rule_type:
                filtered_rules = [r for r in filtered_rules if r['rule_type'] == rule_type]
            
            if active_only:
                filtered_rules = [r for r in filtered_rules if r['is_active']]
            
            return {
                'success': True,
                'rules': filtered_rules,
                'total_rules': len(filtered_rules)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @lead_ns.doc('create_scoring_rule')
    @lead_ns.expect(lead_scoring_rule_model)
    def post(self):
        """Create a new lead scoring rule"""
        try:
            data = request.get_json()
            
            new_rule = {
                'id': f"rule_{uuid.uuid4().hex[:6]}",
                'name': data['name'],
                'description': data.get('description', ''),
                'condition': data['condition'],
                'points': data['points'],
                'rule_type': data['rule_type'],
                'is_active': data.get('is_active', True),
                'created_date': datetime.now().isoformat() + 'Z',
                'last_modified': datetime.now().isoformat() + 'Z',
                'usage_count': 0
            }
            
            lead_scoring_rules.append(new_rule)
            
            return {
                'success': True,
                'message': 'Lead scoring rule created successfully',
                'rule': new_rule
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@lead_ns.route('/analytics')
class LeadAnalytics(Resource):
    @lead_ns.doc('get_lead_analytics')
    def get(self):
        """Get lead generation analytics"""
        try:
            date_range = request.args.get('date_range', '30')
            
            return {
                'success': True,
                'analytics': lead_analytics
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@lead_ns.route('/bulk-import')
class BulkLeadImport(Resource):
    @lead_ns.doc('bulk_import_leads')
    def post(self):
        """Bulk import leads"""
        try:
            data = request.get_json()
            imported_leads = []
            
            for lead_data in data.get('leads', []):
                new_lead = {
                    'id': f"lead_{uuid.uuid4().hex[:6]}",
                    'email': lead_data.get('email', ''),
                    'first_name': lead_data.get('first_name', ''),
                    'last_name': lead_data.get('last_name', ''),
                    'company': lead_data.get('company', ''),
                    'job_title': lead_data.get('job_title', ''),
                    'phone': lead_data.get('phone', ''),
                    'status': 'new',
                    'source': 'bulk_import',
                    'form_id': None,
                    'score': 10,
                    'tags': lead_data.get('tags', ['imported']),
                    'custom_fields': lead_data.get('custom_fields', {}),
                    'created_date': datetime.now().isoformat() + 'Z',
                    'last_activity': datetime.now().isoformat() + 'Z',
                    'activities': [
                        {
                            'type': 'bulk_import',
                            'date': datetime.now().isoformat() + 'Z',
                            'details': 'Lead imported via bulk import'
                        }
                    ],
                    'nurture_campaigns': [],
                    'conversion_probability': 20.0
                }
                
                leads.append(new_lead)
                imported_leads.append(new_lead)
            
            return {
                'success': True,
                'message': f'Successfully imported {len(imported_leads)} leads',
                'imported_count': len(imported_leads),
                'leads': imported_leads
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

# Register routes with Flask app
def register_lead_generation_routes(app):
    """Register lead generation routes with the Flask app"""
    from swagger_config import api
    # Add the namespace to the API instance
    api.add_namespace(lead_ns)
    app.register_blueprint(lead_generation_bp, url_prefix='/api')