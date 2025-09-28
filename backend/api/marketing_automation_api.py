"""
Marketing Automation API Module
Handles marketing workflows, campaigns, triggers, lead scoring, and automation analytics
"""

from flask import Blueprint, request, jsonify
from flask_restx import Api, Resource, fields, Namespace
from datetime import datetime, timedelta
import json
from typing import Dict, List, Any
import uuid
from swagger_config import marketing_automation_ns

# Create blueprint
marketing_automation_bp = Blueprint('marketing_automation', __name__)

# Use the namespace from swagger_config
automation_ns = marketing_automation_ns

# Data models for Swagger documentation
workflow_model = automation_ns.model('Workflow', {
    'id': fields.String(required=True, description='Workflow ID'),
    'name': fields.String(required=True, description='Workflow name'),
    'description': fields.String(description='Workflow description'),
    'status': fields.String(required=True, description='Workflow status'),
    'trigger_type': fields.String(required=True, description='Trigger type'),
    'trigger_conditions': fields.Raw(description='Trigger conditions'),
    'actions': fields.List(fields.Raw, description='Workflow actions'),
    'created_at': fields.String(description='Creation timestamp'),
    'last_run': fields.String(description='Last execution timestamp'),
    'total_runs': fields.Integer(description='Total execution count'),
    'success_rate': fields.Float(description='Success rate percentage')
})

campaign_model = automation_ns.model('Campaign', {
    'id': fields.String(required=True, description='Campaign ID'),
    'name': fields.String(required=True, description='Campaign name'),
    'type': fields.String(required=True, description='Campaign type'),
    'status': fields.String(required=True, description='Campaign status'),
    'target_audience': fields.Raw(description='Target audience criteria'),
    'content': fields.Raw(description='Campaign content'),
    'schedule': fields.Raw(description='Campaign schedule'),
    'metrics': fields.Raw(description='Campaign metrics'),
    'created_at': fields.String(description='Creation timestamp'),
    'start_date': fields.String(description='Campaign start date'),
    'end_date': fields.String(description='Campaign end date')
})

lead_model = automation_ns.model('Lead', {
    'id': fields.String(required=True, description='Lead ID'),
    'email': fields.String(required=True, description='Lead email'),
    'name': fields.String(description='Lead name'),
    'company': fields.String(description='Lead company'),
    'score': fields.Integer(description='Lead score'),
    'status': fields.String(required=True, description='Lead status'),
    'source': fields.String(description='Lead source'),
    'tags': fields.List(fields.String, description='Lead tags'),
    'created_at': fields.String(description='Creation timestamp'),
    'last_activity': fields.String(description='Last activity timestamp'),
    'activities': fields.List(fields.Raw, description='Lead activities')
})

# Mock data storage
workflows = [
    {
        'id': 'workflow_001',
        'name': 'Welcome Email Series',
        'description': 'Automated welcome email sequence for new subscribers',
        'status': 'active',
        'trigger_type': 'form_submission',
        'trigger_conditions': {
            'form_id': 'newsletter_signup',
            'delay': 0
        },
        'actions': [
            {
                'type': 'send_email',
                'template_id': 'welcome_email_1',
                'delay': 0
            },
            {
                'type': 'send_email',
                'template_id': 'welcome_email_2',
                'delay': 86400  # 1 day
            },
            {
                'type': 'add_tag',
                'tag': 'welcomed',
                'delay': 86400
            }
        ],
        'created_at': '2024-01-15T10:00:00Z',
        'last_run': '2024-01-20T14:30:00Z',
        'total_runs': 245,
        'success_rate': 94.5
    },
    {
        'id': 'workflow_002',
        'name': 'Lead Nurturing Campaign',
        'description': 'Nurture leads based on their behavior and engagement',
        'status': 'active',
        'trigger_type': 'lead_score_change',
        'trigger_conditions': {
            'score_threshold': 50,
            'operator': 'greater_than'
        },
        'actions': [
            {
                'type': 'send_email',
                'template_id': 'nurture_email_1',
                'delay': 0
            },
            {
                'type': 'assign_to_sales',
                'sales_rep': 'auto_assign',
                'delay': 3600  # 1 hour
            }
        ],
        'created_at': '2024-01-10T09:00:00Z',
        'last_run': '2024-01-20T16:15:00Z',
        'total_runs': 89,
        'success_rate': 87.2
    },
    {
        'id': 'workflow_003',
        'name': 'Abandoned Cart Recovery',
        'description': 'Re-engage customers who abandoned their shopping cart',
        'status': 'paused',
        'trigger_type': 'cart_abandonment',
        'trigger_conditions': {
            'time_threshold': 3600,  # 1 hour
            'cart_value_min': 50
        },
        'actions': [
            {
                'type': 'send_email',
                'template_id': 'cart_reminder_1',
                'delay': 3600
            },
            {
                'type': 'send_email',
                'template_id': 'cart_reminder_2',
                'delay': 86400  # 1 day
            },
            {
                'type': 'send_discount_code',
                'discount_percentage': 10,
                'delay': 259200  # 3 days
            }
        ],
        'created_at': '2024-01-12T11:30:00Z',
        'last_run': '2024-01-19T10:45:00Z',
        'total_runs': 156,
        'success_rate': 76.3
    }
]

campaigns = [
    {
        'id': 'campaign_001',
        'name': 'Q1 Product Launch',
        'type': 'email',
        'status': 'active',
        'target_audience': {
            'segments': ['existing_customers', 'high_value_leads'],
            'criteria': {
                'lead_score': {'min': 40},
                'last_activity': {'days': 30}
            }
        },
        'content': {
            'subject': 'Introducing Our Revolutionary New Product!',
            'template_id': 'product_launch_template',
            'personalization': True
        },
        'schedule': {
            'type': 'immediate',
            'send_time': '2024-01-20T10:00:00Z'
        },
        'metrics': {
            'sent': 5420,
            'delivered': 5234,
            'opened': 1876,
            'clicked': 234,
            'converted': 45,
            'open_rate': 35.8,
            'click_rate': 12.5,
            'conversion_rate': 19.2
        },
        'created_at': '2024-01-18T14:00:00Z',
        'start_date': '2024-01-20T10:00:00Z',
        'end_date': '2024-02-20T10:00:00Z'
    },
    {
        'id': 'campaign_002',
        'name': 'Customer Feedback Survey',
        'type': 'survey',
        'status': 'completed',
        'target_audience': {
            'segments': ['recent_customers'],
            'criteria': {
                'purchase_date': {'days': 7}
            }
        },
        'content': {
            'survey_id': 'customer_satisfaction_2024',
            'incentive': '10% discount code'
        },
        'schedule': {
            'type': 'scheduled',
            'send_time': '2024-01-15T09:00:00Z'
        },
        'metrics': {
            'sent': 892,
            'delivered': 876,
            'opened': 456,
            'clicked': 234,
            'completed': 189,
            'open_rate': 52.1,
            'click_rate': 51.3,
            'completion_rate': 80.8
        },
        'created_at': '2024-01-12T16:30:00Z',
        'start_date': '2024-01-15T09:00:00Z',
        'end_date': '2024-01-22T09:00:00Z'
    }
]

leads = [
    {
        'id': 'lead_001',
        'email': 'john.doe@example.com',
        'name': 'John Doe',
        'company': 'Tech Solutions Inc.',
        'score': 75,
        'status': 'qualified',
        'source': 'website_form',
        'tags': ['enterprise', 'high_value', 'demo_requested'],
        'created_at': '2024-01-18T10:30:00Z',
        'last_activity': '2024-01-20T14:15:00Z',
        'activities': [
            {
                'type': 'form_submission',
                'description': 'Submitted contact form',
                'timestamp': '2024-01-18T10:30:00Z'
            },
            {
                'type': 'email_opened',
                'description': 'Opened welcome email',
                'timestamp': '2024-01-18T11:00:00Z'
            },
            {
                'type': 'page_visit',
                'description': 'Visited pricing page',
                'timestamp': '2024-01-20T14:15:00Z'
            }
        ]
    },
    {
        'id': 'lead_002',
        'email': 'sarah.smith@company.com',
        'name': 'Sarah Smith',
        'company': 'Marketing Pro LLC',
        'score': 45,
        'status': 'nurturing',
        'source': 'social_media',
        'tags': ['small_business', 'content_marketing'],
        'created_at': '2024-01-19T15:45:00Z',
        'last_activity': '2024-01-20T09:30:00Z',
        'activities': [
            {
                'type': 'social_signup',
                'description': 'Signed up via LinkedIn ad',
                'timestamp': '2024-01-19T15:45:00Z'
            },
            {
                'type': 'email_clicked',
                'description': 'Clicked link in nurture email',
                'timestamp': '2024-01-20T09:30:00Z'
            }
        ]
    }
]

automation_analytics = {
    'total_workflows': len(workflows),
    'active_workflows': len([w for w in workflows if w['status'] == 'active']),
    'total_campaigns': len(campaigns),
    'active_campaigns': len([c for c in campaigns if c['status'] == 'active']),
    'total_leads': len(leads),
    'qualified_leads': len([l for l in leads if l['status'] == 'qualified']),
    'avg_lead_score': sum(l['score'] for l in leads) / len(leads) if leads else 0,
    'workflow_success_rate': sum(w['success_rate'] for w in workflows) / len(workflows) if workflows else 0,
    'email_performance': {
        'total_sent': 6312,
        'total_delivered': 6110,
        'total_opened': 2332,
        'total_clicked': 468,
        'avg_open_rate': 38.2,
        'avg_click_rate': 20.1
    }
}

@automation_ns.route('/workflows')
class Workflows(Resource):
    @automation_ns.doc('get_workflows')
    @automation_ns.marshal_list_with(workflow_model)
    def get(self):
        """Get all marketing automation workflows"""
        try:
            status = request.args.get('status')
            trigger_type = request.args.get('trigger_type')
            
            filtered_workflows = workflows
            
            if status:
                filtered_workflows = [w for w in filtered_workflows if w['status'] == status]
            
            if trigger_type:
                filtered_workflows = [w for w in filtered_workflows if w['trigger_type'] == trigger_type]
            
            return {
                'success': True,
                'workflows': filtered_workflows,
                'total_workflows': len(filtered_workflows)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @automation_ns.doc('create_workflow')
    @automation_ns.expect(workflow_model)
    def post(self):
        """Create a new marketing automation workflow"""
        try:
            data = request.get_json()
            
            new_workflow = {
                'id': f"workflow_{uuid.uuid4().hex[:6]}",
                'name': data['name'],
                'description': data.get('description', ''),
                'status': data.get('status', 'draft'),
                'trigger_type': data['trigger_type'],
                'trigger_conditions': data.get('trigger_conditions', {}),
                'actions': data.get('actions', []),
                'created_at': datetime.now().isoformat() + 'Z',
                'last_run': None,
                'total_runs': 0,
                'success_rate': 0.0
            }
            
            workflows.append(new_workflow)
            
            return {
                'success': True,
                'message': 'Workflow created successfully',
                'workflow': new_workflow
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@automation_ns.route('/workflows/<string:workflow_id>')
class Workflow(Resource):
    @automation_ns.doc('get_workflow')
    def get(self, workflow_id):
        """Get a specific workflow"""
        try:
            workflow = next((w for w in workflows if w['id'] == workflow_id), None)
            
            if not workflow:
                return {'success': False, 'error': 'Workflow not found'}, 404
            
            return {
                'success': True,
                'workflow': workflow
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @automation_ns.doc('update_workflow')
    def put(self, workflow_id):
        """Update a workflow"""
        try:
            data = request.get_json()
            workflow = next((w for w in workflows if w['id'] == workflow_id), None)
            
            if not workflow:
                return {'success': False, 'error': 'Workflow not found'}, 404
            
            # Update workflow fields
            for key, value in data.items():
                if key in workflow:
                    workflow[key] = value
            
            return {
                'success': True,
                'message': 'Workflow updated successfully',
                'workflow': workflow
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @automation_ns.doc('delete_workflow')
    def delete(self, workflow_id):
        """Delete a workflow"""
        try:
            global workflows
            workflows = [w for w in workflows if w['id'] != workflow_id]
            
            return {
                'success': True,
                'message': 'Workflow deleted successfully'
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@automation_ns.route('/workflows/<string:workflow_id>/execute')
class WorkflowExecution(Resource):
    @automation_ns.doc('execute_workflow')
    def post(self, workflow_id):
        """Execute a workflow manually"""
        try:
            workflow = next((w for w in workflows if w['id'] == workflow_id), None)
            
            if not workflow:
                return {'success': False, 'error': 'Workflow not found'}, 404
            
            # Simulate workflow execution
            workflow['last_run'] = datetime.now().isoformat() + 'Z'
            workflow['total_runs'] += 1
            
            return {
                'success': True,
                'message': 'Workflow executed successfully',
                'execution_id': f"exec_{uuid.uuid4().hex[:8]}",
                'timestamp': workflow['last_run']
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@automation_ns.route('/campaigns')
class Campaigns(Resource):
    @automation_ns.doc('get_campaigns')
    @automation_ns.marshal_list_with(campaign_model)
    def get(self):
        """Get all marketing campaigns"""
        try:
            campaign_type = request.args.get('type')
            status = request.args.get('status')
            
            filtered_campaigns = campaigns
            
            if campaign_type:
                filtered_campaigns = [c for c in filtered_campaigns if c['type'] == campaign_type]
            
            if status:
                filtered_campaigns = [c for c in filtered_campaigns if c['status'] == status]
            
            return {
                'success': True,
                'campaigns': filtered_campaigns,
                'total_campaigns': len(filtered_campaigns)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @automation_ns.doc('create_campaign')
    @automation_ns.expect(campaign_model)
    def post(self):
        """Create a new marketing campaign"""
        try:
            data = request.get_json()
            
            new_campaign = {
                'id': f"campaign_{uuid.uuid4().hex[:6]}",
                'name': data['name'],
                'type': data['type'],
                'status': data.get('status', 'draft'),
                'target_audience': data.get('target_audience', {}),
                'content': data.get('content', {}),
                'schedule': data.get('schedule', {}),
                'metrics': {
                    'sent': 0,
                    'delivered': 0,
                    'opened': 0,
                    'clicked': 0,
                    'converted': 0,
                    'open_rate': 0,
                    'click_rate': 0,
                    'conversion_rate': 0
                },
                'created_at': datetime.now().isoformat() + 'Z',
                'start_date': data.get('start_date'),
                'end_date': data.get('end_date')
            }
            
            campaigns.append(new_campaign)
            
            return {
                'success': True,
                'message': 'Campaign created successfully',
                'campaign': new_campaign
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@automation_ns.route('/leads')
class Leads(Resource):
    @automation_ns.doc('get_leads')
    @automation_ns.marshal_list_with(lead_model)
    def get(self):
        """Get all leads"""
        try:
            status = request.args.get('status')
            source = request.args.get('source')
            min_score = request.args.get('min_score', type=int)
            
            filtered_leads = leads
            
            if status:
                filtered_leads = [l for l in filtered_leads if l['status'] == status]
            
            if source:
                filtered_leads = [l for l in filtered_leads if l['source'] == source]
            
            if min_score:
                filtered_leads = [l for l in filtered_leads if l['score'] >= min_score]
            
            return {
                'success': True,
                'leads': filtered_leads,
                'total_leads': len(filtered_leads)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @automation_ns.doc('create_lead')
    @automation_ns.expect(lead_model)
    def post(self):
        """Create a new lead"""
        try:
            data = request.get_json()
            
            new_lead = {
                'id': f"lead_{uuid.uuid4().hex[:6]}",
                'email': data['email'],
                'name': data.get('name', ''),
                'company': data.get('company', ''),
                'score': data.get('score', 0),
                'status': data.get('status', 'new'),
                'source': data.get('source', 'manual'),
                'tags': data.get('tags', []),
                'created_at': datetime.now().isoformat() + 'Z',
                'last_activity': datetime.now().isoformat() + 'Z',
                'activities': [
                    {
                        'type': 'lead_created',
                        'description': 'Lead created manually',
                        'timestamp': datetime.now().isoformat() + 'Z'
                    }
                ]
            }
            
            leads.append(new_lead)
            
            return {
                'success': True,
                'message': 'Lead created successfully',
                'lead': new_lead
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@automation_ns.route('/leads/<string:lead_id>/score')
class LeadScoring(Resource):
    @automation_ns.doc('update_lead_score')
    def put(self, lead_id):
        """Update lead score"""
        try:
            data = request.get_json()
            lead = next((l for l in leads if l['id'] == lead_id), None)
            
            if not lead:
                return {'success': False, 'error': 'Lead not found'}, 404
            
            old_score = lead['score']
            lead['score'] = data.get('score', lead['score'])
            lead['last_activity'] = datetime.now().isoformat() + 'Z'
            
            # Add activity
            lead['activities'].append({
                'type': 'score_updated',
                'description': f'Score updated from {old_score} to {lead["score"]}',
                'timestamp': lead['last_activity']
            })
            
            return {
                'success': True,
                'message': 'Lead score updated successfully',
                'lead': lead
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@automation_ns.route('/analytics')
class AutomationAnalytics(Resource):
    @automation_ns.doc('get_automation_analytics')
    def get(self):
        """Get marketing automation analytics"""
        try:
            return {
                'success': True,
                'analytics': automation_analytics
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@automation_ns.route('/triggers')
class Triggers(Resource):
    @automation_ns.doc('get_available_triggers')
    def get(self):
        """Get available trigger types"""
        try:
            trigger_types = [
                {
                    'type': 'form_submission',
                    'name': 'Form Submission',
                    'description': 'Triggered when a form is submitted',
                    'parameters': ['form_id', 'delay']
                },
                {
                    'type': 'lead_score_change',
                    'name': 'Lead Score Change',
                    'description': 'Triggered when lead score changes',
                    'parameters': ['score_threshold', 'operator']
                },
                {
                    'type': 'email_opened',
                    'name': 'Email Opened',
                    'description': 'Triggered when an email is opened',
                    'parameters': ['email_id', 'delay']
                },
                {
                    'type': 'page_visit',
                    'name': 'Page Visit',
                    'description': 'Triggered when a specific page is visited',
                    'parameters': ['page_url', 'visit_count']
                },
                {
                    'type': 'cart_abandonment',
                    'name': 'Cart Abandonment',
                    'description': 'Triggered when a cart is abandoned',
                    'parameters': ['time_threshold', 'cart_value_min']
                }
            ]
            
            return {
                'success': True,
                'trigger_types': trigger_types
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

# Register routes with Flask app
def register_marketing_automation_routes(app):
    """Register marketing automation routes with the Flask app"""
    from swagger_config import api
    # Add the namespace to the API instance
    api.add_namespace(automation_ns)
    app.register_blueprint(marketing_automation_bp, url_prefix='/api')