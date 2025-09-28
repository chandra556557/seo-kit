"""
Integration Management API Module
Handles third-party integrations, platform connections, and data synchronization
"""

from flask import Blueprint, request, jsonify
from flask_restx import Resource, fields
from datetime import datetime, timedelta
import json
from typing import Dict, List, Any
import uuid
import random
from swagger_config import integration_management_ns

# Create blueprint
integration_management_bp = Blueprint('integration_management', __name__)

# Use namespace from swagger_config
integration_ns = integration_management_ns

# Data models for Swagger documentation
integration_model = integration_ns.model('Integration', {
    'id': fields.String(required=True, description='Integration ID'),
    'name': fields.String(required=True, description='Integration name'),
    'platform': fields.String(required=True, description='Platform name'),
    'category': fields.String(description='Integration category'),
    'description': fields.String(description='Integration description'),
    'status': fields.String(description='Integration status'),
    'connection_status': fields.String(description='Connection status'),
    'api_version': fields.String(description='API version'),
    'authentication_type': fields.String(description='Authentication method'),
    'configuration': fields.Raw(description='Integration configuration'),
    'capabilities': fields.List(fields.String, description='Integration capabilities'),
    'data_sync_settings': fields.Raw(description='Data synchronization settings'),
    'webhook_url': fields.String(description='Webhook URL'),
    'rate_limits': fields.Raw(description='API rate limits'),
    'last_sync': fields.String(description='Last synchronization time'),
    'created_date': fields.String(description='Creation date'),
    'updated_date': fields.String(description='Last update date'),
    'is_active': fields.Boolean(description='Integration active status')
})

platform_model = integration_ns.model('Platform', {
    'id': fields.String(required=True, description='Platform ID'),
    'name': fields.String(required=True, description='Platform name'),
    'category': fields.String(description='Platform category'),
    'description': fields.String(description='Platform description'),
    'logo_url': fields.String(description='Platform logo URL'),
    'website_url': fields.String(description='Platform website'),
    'documentation_url': fields.String(description='API documentation URL'),
    'supported_features': fields.List(fields.String, description='Supported features'),
    'authentication_methods': fields.List(fields.String, description='Supported auth methods'),
    'data_types': fields.List(fields.String, description='Supported data types'),
    'pricing_model': fields.String(description='Pricing model'),
    'is_available': fields.Boolean(description='Platform availability'),
    'setup_complexity': fields.String(description='Setup complexity level'),
    'popularity_score': fields.Float(description='Popularity score')
})

sync_job_model = integration_ns.model('SyncJob', {
    'id': fields.String(required=True, description='Sync job ID'),
    'integration_id': fields.String(required=True, description='Integration ID'),
    'job_type': fields.String(description='Type of sync job'),
    'status': fields.String(description='Job status'),
    'direction': fields.String(description='Sync direction'),
    'data_type': fields.String(description='Type of data being synced'),
    'records_processed': fields.Integer(description='Number of records processed'),
    'records_total': fields.Integer(description='Total number of records'),
    'errors_count': fields.Integer(description='Number of errors'),
    'warnings_count': fields.Integer(description='Number of warnings'),
    'started_at': fields.String(description='Job start time'),
    'completed_at': fields.String(description='Job completion time'),
    'duration': fields.Integer(description='Job duration in seconds'),
    'error_details': fields.List(fields.Raw, description='Error details'),
    'summary': fields.Raw(description='Job summary')
})

# Mock data storage
integrations = [
    {
        'id': 'int_001',
        'name': 'Google Analytics Integration',
        'platform': 'google_analytics',
        'category': 'analytics',
        'description': 'Sync website analytics data from Google Analytics',
        'status': 'active',
        'connection_status': 'connected',
        'api_version': 'v4',
        'authentication_type': 'oauth2',
        'configuration': {
            'property_id': 'GA_PROPERTY_123456',
            'view_id': 'VIEW_789012',
            'metrics': ['sessions', 'users', 'pageviews', 'bounceRate'],
            'dimensions': ['date', 'source', 'medium', 'deviceCategory'],
            'auto_sync': True,
            'sync_frequency': 'daily'
        },
        'capabilities': ['data_import', 'real_time_data', 'custom_reports'],
        'data_sync_settings': {
            'sync_frequency': 'daily',
            'sync_time': None,
            'timezone': 'UTC',
            'historical_data_days': 90,
            'incremental_sync': True
        },
        'webhook_url': 'https://api.company.com/webhooks/google-analytics',
        'rate_limits': {
            'requests_per_day': 50000,
            'requests_per_100_seconds': 100
        },
        'last_sync': '2024-01-21T02:00:00Z',
        'created_date': '2023-10-15T00:00:00Z',
        'updated_date': '2024-01-20T14:30:00Z',
        'is_active': True
    },
    {
        'id': 'int_002',
        'name': 'Facebook Ads Integration',
        'platform': 'facebook_ads',
        'category': 'advertising',
        'description': 'Manage Facebook advertising campaigns and sync performance data',
        'status': 'active',
        'connection_status': 'connected',
        'api_version': 'v18.0',
        'authentication_type': 'oauth2',
        'configuration': {
            'ad_account_id': 'act_123456789',
            'access_token': 'encrypted_token_here',
            'app_id': 'FB_APP_987654321',
            'sync_campaigns': True,
            'sync_ad_sets': True,
            'sync_ads': True,
            'sync_insights': True
        },
        'capabilities': ['campaign_management', 'performance_tracking', 'audience_insights'],
        'data_sync_settings': {
            'sync_frequency': 'hourly',
            'sync_time': None,
            'timezone': 'UTC',
            'historical_data_days': 30,
            'incremental_sync': True
        },
        'webhook_url': 'https://api.company.com/webhooks/facebook-ads',
        'rate_limits': {
            'requests_per_hour': 200,
            'requests_per_day': 4800
        },
        'last_sync': '2024-01-21T11:00:00Z',
        'created_date': '2023-11-01T00:00:00Z',
        'updated_date': '2024-01-21T09:15:00Z',
        'is_active': True
    },
    {
        'id': 'int_003',
        'name': 'Salesforce CRM Integration',
        'platform': 'salesforce',
        'category': 'crm',
        'description': 'Sync leads, contacts, and opportunities with Salesforce CRM',
        'status': 'active',
        'connection_status': 'connected',
        'api_version': 'v58.0',
        'authentication_type': 'oauth2',
        'configuration': {
            'instance_url': 'https://company.my.salesforce.com',
            'client_id': 'SF_CLIENT_ID_123',
            'sync_objects': ['Lead', 'Contact', 'Opportunity', 'Account'],
            'field_mappings': {
                'email': 'Email',
                'first_name': 'FirstName',
                'last_name': 'LastName',
                'company': 'Company'
            },
            'auto_create_leads': True
        },
        'capabilities': ['lead_management', 'contact_sync', 'opportunity_tracking'],
        'data_sync_settings': {
            'sync_frequency': 'weekly',
            'sync_time': None,
            'timezone': 'UTC',
            'historical_data_days': 365,
            'incremental_sync': False
        },
        'webhook_url': 'https://api.company.com/webhooks/salesforce',
        'rate_limits': {
            'requests_per_day': 100000,
            'concurrent_requests': 25
        },
        'last_sync': '2024-01-21T11:45:00Z',
        'created_date': '2023-09-20T00:00:00Z',
        'updated_date': '2024-01-19T16:20:00Z',
        'is_active': True
    },
    {
        'id': 'int_004',
        'name': 'Mailchimp Email Integration',
        'platform': 'mailchimp',
        'category': 'email_marketing',
        'description': 'Sync email campaigns and subscriber data with Mailchimp',
        'status': 'active',
        'connection_status': 'connected',
        'api_version': 'v3',
        'authentication_type': 'api_key',
        'configuration': {
            'api_key': 'encrypted_api_key_here',
            'server_prefix': 'us19',
            'default_list_id': 'LIST_123456',
            'sync_campaigns': True,
            'sync_subscribers': True,
            'sync_automation': True,
            'tag_new_subscribers': True
        },
        'capabilities': ['email_campaigns', 'subscriber_management', 'automation'],
        'data_sync_settings': {
            'sync_frequency': 'daily',
            'sync_time': '03:00',
            'timezone': 'UTC',
            'historical_data_days': 60,
            'incremental_sync': True
        },
        'webhook_url': 'https://api.company.com/webhooks/mailchimp',
        'rate_limits': {
            'requests_per_second': 10,
            'requests_per_day': 86400
        },
        'last_sync': '2024-01-21T03:00:00Z',
        'created_date': '2023-12-01T00:00:00Z',
        'updated_date': '2024-01-18T10:45:00Z',
        'is_active': True
    },
    {
        'id': 'int_005',
        'name': 'Shopify E-commerce Integration',
        'platform': 'shopify',
        'category': 'ecommerce',
        'description': 'Sync product catalog, orders, and customer data from Shopify',
        'status': 'active',
        'connection_status': 'connected',
        'api_version': '2023-10',
        'authentication_type': 'private_app',
        'configuration': {
            'shop_domain': 'company-store.myshopify.com',
            'access_token': 'encrypted_token_here',
            'sync_products': True,
            'sync_orders': True,
            'sync_customers': True,
            'sync_inventory': True,
            'webhook_endpoints': ['orders/create', 'orders/updated', 'products/create']
        },
        'capabilities': ['product_sync', 'order_management', 'customer_data', 'inventory_tracking'],
        'data_sync_settings': {
            'sync_frequency': 'real_time',
            'sync_time': None,
            'timezone': 'UTC',
            'historical_data_days': 180,
            'incremental_sync': True
        },
        'webhook_url': 'https://api.company.com/webhooks/shopify',
        'rate_limits': {
            'requests_per_second': 2,
            'bucket_size': 40
        },
        'last_sync': '2024-01-21T11:50:00Z',
        'created_date': '2023-11-15T00:00:00Z',
        'updated_date': '2024-01-20T08:30:00Z',
        'is_active': True
    }
]

available_platforms = [
    {
        'id': 'google_analytics',
        'name': 'Google Analytics',
        'category': 'analytics',
        'description': 'Web analytics service that tracks and reports website traffic',
        'logo_url': 'https://cdn.company.com/logos/google-analytics.png',
        'website_url': 'https://analytics.google.com',
        'documentation_url': 'https://developers.google.com/analytics',
        'supported_features': ['web_analytics', 'conversion_tracking', 'audience_insights', 'custom_reports'],
        'authentication_methods': ['oauth2', 'service_account'],
        'data_types': ['sessions', 'users', 'pageviews', 'events', 'conversions'],
        'pricing_model': 'freemium',
        'is_available': True,
        'setup_complexity': 'medium',
        'popularity_score': 9.2
    },
    {
        'id': 'facebook_ads',
        'name': 'Facebook Ads',
        'category': 'advertising',
        'description': 'Social media advertising platform for Facebook and Instagram',
        'logo_url': 'https://cdn.company.com/logos/facebook-ads.png',
        'website_url': 'https://www.facebook.com/business/ads',
        'documentation_url': 'https://developers.facebook.com/docs/marketing-apis',
        'supported_features': ['campaign_management', 'audience_targeting', 'performance_tracking', 'creative_management'],
        'authentication_methods': ['oauth2', 'system_user'],
        'data_types': ['campaigns', 'ad_sets', 'ads', 'insights', 'audiences'],
        'pricing_model': 'pay_per_use',
        'is_available': True,
        'setup_complexity': 'medium',
        'popularity_score': 8.7
    },
    {
        'id': 'google_ads',
        'name': 'Google Ads',
        'category': 'advertising',
        'description': 'Online advertising platform for search and display advertising',
        'logo_url': 'https://cdn.company.com/logos/google-ads.png',
        'website_url': 'https://ads.google.com',
        'documentation_url': 'https://developers.google.com/google-ads/api',
        'supported_features': ['search_ads', 'display_ads', 'shopping_ads', 'video_ads', 'performance_tracking'],
        'authentication_methods': ['oauth2', 'developer_token'],
        'data_types': ['campaigns', 'ad_groups', 'keywords', 'ads', 'reports'],
        'pricing_model': 'pay_per_click',
        'is_available': True,
        'setup_complexity': 'high',
        'popularity_score': 9.0
    },
    {
        'id': 'salesforce',
        'name': 'Salesforce',
        'category': 'crm',
        'description': 'Customer relationship management platform',
        'logo_url': 'https://cdn.company.com/logos/salesforce.png',
        'website_url': 'https://www.salesforce.com',
        'documentation_url': 'https://developer.salesforce.com/docs',
        'supported_features': ['lead_management', 'contact_management', 'opportunity_tracking', 'custom_objects'],
        'authentication_methods': ['oauth2', 'username_password', 'jwt'],
        'data_types': ['leads', 'contacts', 'accounts', 'opportunities', 'cases'],
        'pricing_model': 'subscription',
        'is_available': True,
        'setup_complexity': 'high',
        'popularity_score': 8.9
    },
    {
        'id': 'hubspot',
        'name': 'HubSpot',
        'category': 'crm',
        'description': 'Inbound marketing, sales, and service platform',
        'logo_url': 'https://cdn.company.com/logos/hubspot.png',
        'website_url': 'https://www.hubspot.com',
        'documentation_url': 'https://developers.hubspot.com/docs/api/overview',
        'supported_features': ['contact_management', 'deal_tracking', 'email_marketing', 'marketing_automation'],
        'authentication_methods': ['oauth2', 'api_key'],
        'data_types': ['contacts', 'companies', 'deals', 'tickets', 'emails'],
        'pricing_model': 'freemium',
        'is_available': True,
        'setup_complexity': 'medium',
        'popularity_score': 8.5
    },
    {
        'id': 'mailchimp',
        'name': 'Mailchimp',
        'category': 'email_marketing',
        'description': 'Email marketing and automation platform',
        'logo_url': 'https://cdn.company.com/logos/mailchimp.png',
        'website_url': 'https://mailchimp.com',
        'documentation_url': 'https://mailchimp.com/developer/',
        'supported_features': ['email_campaigns', 'automation', 'audience_management', 'analytics'],
        'authentication_methods': ['oauth2', 'api_key'],
        'data_types': ['campaigns', 'lists', 'subscribers', 'automation', 'reports'],
        'pricing_model': 'freemium',
        'is_available': True,
        'setup_complexity': 'low',
        'popularity_score': 8.3
    },
    {
        'id': 'shopify',
        'name': 'Shopify',
        'category': 'ecommerce',
        'description': 'E-commerce platform for online stores and retail point-of-sale systems',
        'logo_url': 'https://cdn.company.com/logos/shopify.png',
        'website_url': 'https://www.shopify.com',
        'documentation_url': 'https://shopify.dev/docs',
        'supported_features': ['product_management', 'order_processing', 'customer_management', 'inventory_tracking'],
        'authentication_methods': ['oauth2', 'private_app', 'custom_app'],
        'data_types': ['products', 'orders', 'customers', 'inventory', 'transactions'],
        'pricing_model': 'subscription',
        'is_available': True,
        'setup_complexity': 'medium',
        'popularity_score': 8.6
    },
    {
        'id': 'stripe',
        'name': 'Stripe',
        'category': 'payments',
        'description': 'Online payment processing platform',
        'logo_url': 'https://cdn.company.com/logos/stripe.png',
        'website_url': 'https://stripe.com',
        'documentation_url': 'https://stripe.com/docs/api',
        'supported_features': ['payment_processing', 'subscription_billing', 'marketplace_payments', 'fraud_detection'],
        'authentication_methods': ['api_key', 'oauth2'],
        'data_types': ['charges', 'customers', 'subscriptions', 'invoices', 'payouts'],
        'pricing_model': 'transaction_fee',
        'is_available': True,
        'setup_complexity': 'medium',
        'popularity_score': 9.1
    }
]

sync_jobs = [
    {
        'id': 'job_001',
        'integration_id': 'int_001',
        'job_type': 'scheduled_sync',
        'status': 'completed',
        'direction': 'inbound',
        'data_type': 'analytics_data',
        'records_processed': 1250,
        'records_total': 1250,
        'errors_count': 0,
        'warnings_count': 3,
        'started_at': '2024-01-21T02:00:00Z',
        'completed_at': '2024-01-21T02:05:23Z',
        'duration': 323,
        'error_details': [],
        'summary': {
            'sessions_synced': 450,
            'users_synced': 320,
            'pageviews_synced': 480,
            'data_freshness': '5 minutes'
        }
    },
    {
        'id': 'job_002',
        'integration_id': 'int_002',
        'job_type': 'real_time_sync',
        'status': 'running',
        'direction': 'bidirectional',
        'data_type': 'campaign_data',
        'records_processed': 89,
        'records_total': 150,
        'errors_count': 2,
        'warnings_count': 0,
        'started_at': '2024-01-21T11:00:00Z',
        'completed_at': None,
        'duration': None,
        'error_details': [
            {
                'error_code': 'RATE_LIMIT_EXCEEDED',
                'message': 'API rate limit exceeded, retrying in 60 seconds',
                'timestamp': '2024-01-21T11:15:30Z'
            }
        ],
        'summary': {
            'campaigns_synced': 25,
            'ad_sets_synced': 34,
            'ads_synced': 30,
            'remaining_records': 61
        }
    },
    {
        'id': 'job_003',
        'integration_id': 'int_003',
        'job_type': 'manual_sync',
        'status': 'failed',
        'direction': 'outbound',
        'data_type': 'lead_data',
        'records_processed': 45,
        'records_total': 200,
        'errors_count': 15,
        'warnings_count': 5,
        'started_at': '2024-01-21T10:30:00Z',
        'completed_at': '2024-01-21T10:45:12Z',
        'duration': 912,
        'error_details': [
            {
                'error_code': 'AUTHENTICATION_FAILED',
                'message': 'OAuth token expired, please re-authenticate',
                'timestamp': '2024-01-21T10:35:00Z'
            },
            {
                'error_code': 'VALIDATION_ERROR',
                'message': 'Required field "Email" is missing for 14 records',
                'timestamp': '2024-01-21T10:40:15Z'
            }
        ],
        'summary': {
            'leads_processed': 45,
            'leads_failed': 155,
            'authentication_issues': True,
            'data_validation_errors': 14
        }
    }
]

@integration_ns.route('/integrations')
class Integrations(Resource):
    @integration_ns.doc('get_integrations')
    @integration_ns.marshal_list_with(integration_model)
    def get(self):
        """Get all integrations"""
        try:
            category = request.args.get('category')
            status = request.args.get('status')
            platform = request.args.get('platform')
            active_only = request.args.get('active_only', 'false').lower() == 'true'
            
            filtered_integrations = integrations
            
            if category:
                filtered_integrations = [i for i in filtered_integrations if i['category'] == category]
            
            if status:
                filtered_integrations = [i for i in filtered_integrations if i['status'] == status]
            
            if platform:
                filtered_integrations = [i for i in filtered_integrations if i['platform'] == platform]
            
            if active_only:
                filtered_integrations = [i for i in filtered_integrations if i['is_active']]
            
            return {
                'success': True,
                'integrations': filtered_integrations,
                'total_integrations': len(filtered_integrations)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @integration_ns.doc('create_integration')
    @integration_ns.expect(integration_model)
    def post(self):
        """Create a new integration"""
        try:
            data = request.get_json()
            
            new_integration = {
                'id': f"int_{uuid.uuid4().hex[:6]}",
                'name': data['name'],
                'platform': data['platform'],
                'category': data.get('category', 'other'),
                'description': data.get('description', ''),
                'status': 'pending',
                'connection_status': 'disconnected',
                'api_version': data.get('api_version', 'v1'),
                'authentication_type': data.get('authentication_type', 'api_key'),
                'configuration': data.get('configuration', {}),
                'capabilities': data.get('capabilities', []),
                'data_sync_settings': data.get('data_sync_settings', {}),
                'webhook_url': data.get('webhook_url', ''),
                'rate_limits': data.get('rate_limits', {}),
                'last_sync': None,
                'created_date': datetime.now().isoformat() + 'Z',
                'updated_date': datetime.now().isoformat() + 'Z',
                'is_active': data.get('is_active', True)
            }
            
            integrations.append(new_integration)
            
            return {
                'success': True,
                'message': 'Integration created successfully',
                'integration': new_integration
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@integration_ns.route('/integrations/<string:integration_id>')
class Integration(Resource):
    @integration_ns.doc('get_integration')
    def get(self, integration_id):
        """Get a specific integration"""
        try:
            integration = next((i for i in integrations if i['id'] == integration_id), None)
            
            if not integration:
                return {'success': False, 'error': 'Integration not found'}, 404
            
            return {
                'success': True,
                'integration': integration
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @integration_ns.doc('update_integration')
    def put(self, integration_id):
        """Update an integration"""
        try:
            data = request.get_json()
            integration = next((i for i in integrations if i['id'] == integration_id), None)
            
            if not integration:
                return {'success': False, 'error': 'Integration not found'}, 404
            
            # Update integration fields
            for key, value in data.items():
                if key in integration and key != 'id':
                    integration[key] = value
            
            integration['updated_date'] = datetime.now().isoformat() + 'Z'
            
            return {
                'success': True,
                'message': 'Integration updated successfully',
                'integration': integration
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @integration_ns.doc('delete_integration')
    def delete(self, integration_id):
        """Delete an integration"""
        try:
            global integrations
            integrations = [i for i in integrations if i['id'] != integration_id]
            
            return {
                'success': True,
                'message': 'Integration deleted successfully'
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@integration_ns.route('/integrations/<string:integration_id>/connect')
class ConnectIntegration(Resource):
    @integration_ns.doc('connect_integration')
    def post(self, integration_id):
        """Connect an integration"""
        try:
            data = request.get_json()
            integration = next((i for i in integrations if i['id'] == integration_id), None)
            
            if not integration:
                return {'success': False, 'error': 'Integration not found'}, 404
            
            # Simulate connection process
            auth_data = data.get('auth_data', {})
            
            # Update integration status
            integration['connection_status'] = 'connected'
            integration['status'] = 'active'
            integration['updated_date'] = datetime.now().isoformat() + 'Z'
            
            # Store authentication data (in real implementation, encrypt this)
            if 'configuration' not in integration:
                integration['configuration'] = {}
            
            integration['configuration'].update(auth_data)
            
            return {
                'success': True,
                'message': 'Integration connected successfully',
                'connection_status': 'connected'
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@integration_ns.route('/integrations/<string:integration_id>/disconnect')
class DisconnectIntegration(Resource):
    @integration_ns.doc('disconnect_integration')
    def post(self, integration_id):
        """Disconnect an integration"""
        try:
            integration = next((i for i in integrations if i['id'] == integration_id), None)
            
            if not integration:
                return {'success': False, 'error': 'Integration not found'}, 404
            
            # Update integration status
            integration['connection_status'] = 'disconnected'
            integration['status'] = 'inactive'
            integration['updated_date'] = datetime.now().isoformat() + 'Z'
            
            return {
                'success': True,
                'message': 'Integration disconnected successfully',
                'connection_status': 'disconnected'
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@integration_ns.route('/integrations/<string:integration_id>/test')
class TestIntegration(Resource):
    @integration_ns.doc('test_integration')
    def post(self, integration_id):
        """Test an integration connection"""
        try:
            integration = next((i for i in integrations if i['id'] == integration_id), None)
            
            if not integration:
                return {'success': False, 'error': 'Integration not found'}, 404
            
            # Simulate connection test
            test_results = {
                'connection_test': 'passed',
                'authentication_test': 'passed',
                'api_access_test': 'passed',
                'data_retrieval_test': 'passed',
                'response_time': random.randint(100, 500),
                'test_timestamp': datetime.now().isoformat() + 'Z'
            }
            
            # Randomly simulate some failures for demo
            if random.random() < 0.1:  # 10% chance of failure
                test_results['authentication_test'] = 'failed'
                test_results['error'] = 'Authentication credentials are invalid'
            
            return {
                'success': True,
                'integration_id': integration_id,
                'test_results': test_results
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@integration_ns.route('/platforms')
class Platforms(Resource):
    @integration_ns.doc('get_available_platforms')
    @integration_ns.marshal_list_with(platform_model)
    def get(self):
        """Get all available platforms for integration"""
        try:
            category = request.args.get('category')
            available_only = request.args.get('available_only', 'true').lower() == 'true'
            
            filtered_platforms = available_platforms
            
            if category:
                filtered_platforms = [p for p in filtered_platforms if p['category'] == category]
            
            if available_only:
                filtered_platforms = [p for p in filtered_platforms if p['is_available']]
            
            # Sort by popularity score
            filtered_platforms.sort(key=lambda x: x['popularity_score'], reverse=True)
            
            return {
                'success': True,
                'platforms': filtered_platforms,
                'total_platforms': len(filtered_platforms)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@integration_ns.route('/platforms/<string:platform_id>')
class Platform(Resource):
    @integration_ns.doc('get_platform_details')
    def get(self, platform_id):
        """Get details for a specific platform"""
        try:
            platform = next((p for p in available_platforms if p['id'] == platform_id), None)
            
            if not platform:
                return {'success': False, 'error': 'Platform not found'}, 404
            
            return {
                'success': True,
                'platform': platform
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@integration_ns.route('/sync-jobs')
class SyncJobs(Resource):
    @integration_ns.doc('get_sync_jobs')
    @integration_ns.marshal_list_with(sync_job_model)
    def get(self):
        """Get all synchronization jobs"""
        try:
            integration_id = request.args.get('integration_id')
            status = request.args.get('status')
            job_type = request.args.get('job_type')
            
            filtered_jobs = sync_jobs
            
            if integration_id:
                filtered_jobs = [j for j in filtered_jobs if j['integration_id'] == integration_id]
            
            if status:
                filtered_jobs = [j for j in filtered_jobs if j['status'] == status]
            
            if job_type:
                filtered_jobs = [j for j in filtered_jobs if j['job_type'] == job_type]
            
            # Sort by start time (most recent first)
            filtered_jobs.sort(key=lambda x: x['started_at'], reverse=True)
            
            return {
                'success': True,
                'sync_jobs': filtered_jobs,
                'total_jobs': len(filtered_jobs)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @integration_ns.doc('create_sync_job')
    def post(self):
        """Create a new synchronization job"""
        try:
            data = request.get_json()
            
            new_job = {
                'id': f"job_{uuid.uuid4().hex[:6]}",
                'integration_id': data['integration_id'],
                'job_type': data.get('job_type', 'manual_sync'),
                'status': 'pending',
                'direction': data.get('direction', 'inbound'),
                'data_type': data.get('data_type', 'all'),
                'records_processed': 0,
                'records_total': 0,
                'errors_count': 0,
                'warnings_count': 0,
                'started_at': datetime.now().isoformat() + 'Z',
                'completed_at': None,
                'duration': None,
                'error_details': [],
                'summary': {}
            }
            
            sync_jobs.append(new_job)
            
            # Simulate job processing
            new_job['status'] = 'running'
            
            return {
                'success': True,
                'message': 'Sync job created and started successfully',
                'job': new_job
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@integration_ns.route('/sync-jobs/<string:job_id>')
class SyncJob(Resource):
    @integration_ns.doc('get_sync_job')
    def get(self, job_id):
        """Get a specific synchronization job"""
        try:
            job = next((j for j in sync_jobs if j['id'] == job_id), None)
            
            if not job:
                return {'success': False, 'error': 'Sync job not found'}, 404
            
            return {
                'success': True,
                'job': job
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@integration_ns.route('/sync-jobs/<string:job_id>/cancel')
class CancelSyncJob(Resource):
    @integration_ns.doc('cancel_sync_job')
    def post(self, job_id):
        """Cancel a running synchronization job"""
        try:
            job = next((j for j in sync_jobs if j['id'] == job_id), None)
            
            if not job:
                return {'success': False, 'error': 'Sync job not found'}, 404
            
            if job['status'] not in ['running', 'pending']:
                return {'success': False, 'error': 'Job cannot be cancelled'}, 400
            
            job['status'] = 'cancelled'
            job['completed_at'] = datetime.now().isoformat() + 'Z'
            
            return {
                'success': True,
                'message': 'Sync job cancelled successfully',
                'job_status': 'cancelled'
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@integration_ns.route('/integrations/<string:integration_id>/sync')
class TriggerSync(Resource):
    @integration_ns.doc('trigger_integration_sync')
    def post(self, integration_id):
        """Trigger manual synchronization for an integration"""
        try:
            integration = next((i for i in integrations if i['id'] == integration_id), None)
            
            if not integration:
                return {'success': False, 'error': 'Integration not found'}, 404
            
            if integration['connection_status'] != 'connected':
                return {'success': False, 'error': 'Integration is not connected'}, 400
            
            data = request.get_json() or {}
            
            # Create a new sync job
            new_job = {
                'id': f"job_{uuid.uuid4().hex[:6]}",
                'integration_id': integration_id,
                'job_type': 'manual_sync',
                'status': 'running',
                'direction': data.get('direction', 'inbound'),
                'data_type': data.get('data_type', 'all'),
                'records_processed': 0,
                'records_total': random.randint(100, 1000),
                'errors_count': 0,
                'warnings_count': 0,
                'started_at': datetime.now().isoformat() + 'Z',
                'completed_at': None,
                'duration': None,
                'error_details': [],
                'summary': {}
            }
            
            sync_jobs.append(new_job)
            
            # Update integration last sync
            integration['last_sync'] = datetime.now().isoformat() + 'Z'
            
            return {
                'success': True,
                'message': 'Synchronization started successfully',
                'job_id': new_job['id'],
                'estimated_duration': f"{random.randint(2, 10)} minutes"
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@integration_ns.route('/overview')
class IntegrationOverview(Resource):
    @integration_ns.doc('get_integration_overview')
    def get(self):
        """Get integration overview and statistics"""
        try:
            overview_data = {
                'total_integrations': len(integrations),
                'active_integrations': len([i for i in integrations if i['status'] == 'active']),
                'connected_integrations': len([i for i in integrations if i['connection_status'] == 'connected']),
                'failed_integrations': len([i for i in integrations if i['status'] == 'failed']),
                'categories': {
                    category: len([i for i in integrations if i['category'] == category])
                    for category in set(i['category'] for i in integrations)
                },
                'recent_sync_jobs': [
                    {
                        'job_id': job['id'],
                        'integration_id': job['integration_id'],
                        'status': job['status'],
                        'started_at': job['started_at'],
                        'records_processed': job['records_processed']
                    }
                    for job in sorted(sync_jobs, key=lambda x: x['started_at'], reverse=True)[:5]
                ],
                'sync_statistics': {
                    'total_jobs': len(sync_jobs),
                    'completed_jobs': len([j for j in sync_jobs if j['status'] == 'completed']),
                    'failed_jobs': len([j for j in sync_jobs if j['status'] == 'failed']),
                    'running_jobs': len([j for j in sync_jobs if j['status'] == 'running']),
                    'total_records_synced': sum(j['records_processed'] for j in sync_jobs if j['status'] == 'completed')
                },
                'platform_usage': {
                    platform: len([i for i in integrations if i['platform'] == platform])
                    for platform in set(i['platform'] for i in integrations)
                }
            }
            
            return {
                'success': True,
                'overview': overview_data,
                'last_updated': datetime.now().isoformat() + 'Z'
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

# Register routes with Flask app
def register_integration_management_routes(app):
    """Register integration management routes with the Flask app"""
    from swagger_config import api
    # Add the namespace to the API instance
    api.add_namespace(integration_ns)
    app.register_blueprint(integration_management_bp, url_prefix='/api')