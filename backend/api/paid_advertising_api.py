"""
Paid Advertising API Module
Handles paid advertising campaigns, analytics, account management, and performance tracking
"""

from flask import Blueprint, request, jsonify
from flask_restx import Api, Resource, fields, Namespace
from datetime import datetime, timedelta
import json
from typing import Dict, List, Any
import uuid
from swagger_config import paid_advertising_ns

# Create blueprint
paid_advertising_bp = Blueprint('paid_advertising', __name__)

# Use the namespace from swagger_config
ads_ns = paid_advertising_ns

# Data models for Swagger documentation
ad_account_model = ads_ns.model('AdAccount', {
    'id': fields.String(required=True, description='Account ID'),
    'platform': fields.String(required=True, description='Advertising platform'),
    'name': fields.String(required=True, description='Account name'),
    'status': fields.String(required=True, description='Connection status'),
    'currency': fields.String(description='Account currency'),
    'balance': fields.Float(description='Account balance'),
    'daily_budget': fields.Float(description='Daily budget limit'),
    'monthly_spend': fields.Float(description='Monthly spend'),
    'last_sync': fields.String(description='Last synchronization time')
})

campaign_model = ads_ns.model('Campaign', {
    'id': fields.String(required=True, description='Campaign ID'),
    'name': fields.String(required=True, description='Campaign name'),
    'platform': fields.String(required=True, description='Advertising platform'),
    'status': fields.String(required=True, description='Campaign status'),
    'objective': fields.String(description='Campaign objective'),
    'budget': fields.Float(description='Campaign budget'),
    'spent': fields.Float(description='Amount spent'),
    'impressions': fields.Integer(description='Total impressions'),
    'clicks': fields.Integer(description='Total clicks'),
    'conversions': fields.Integer(description='Total conversions'),
    'ctr': fields.Float(description='Click-through rate'),
    'cpc': fields.Float(description='Cost per click'),
    'roas': fields.Float(description='Return on ad spend'),
    'created_date': fields.String(description='Creation date'),
    'end_date': fields.String(description='End date'),
    'target_audience': fields.Raw(description='Target audience settings'),
    'ad_copy': fields.String(description='Ad copy content')
})

ad_group_model = ads_ns.model('AdGroup', {
    'id': fields.String(required=True, description='Ad Group ID'),
    'campaign_id': fields.String(required=True, description='Parent Campaign ID'),
    'name': fields.String(required=True, description='Ad Group name'),
    'status': fields.String(required=True, description='Ad Group status'),
    'bid_strategy': fields.String(description='Bidding strategy'),
    'max_cpc': fields.Float(description='Maximum cost per click'),
    'keywords': fields.List(fields.String, description='Target keywords'),
    'negative_keywords': fields.List(fields.String, description='Negative keywords'),
    'demographics': fields.Raw(description='Demographic targeting'),
    'locations': fields.List(fields.String, description='Location targeting')
})

keyword_model = ads_ns.model('Keyword', {
    'id': fields.String(required=True, description='Keyword ID'),
    'ad_group_id': fields.String(required=True, description='Parent Ad Group ID'),
    'keyword': fields.String(required=True, description='Keyword text'),
    'match_type': fields.String(required=True, description='Keyword match type'),
    'status': fields.String(required=True, description='Keyword status'),
    'bid': fields.Float(description='Keyword bid'),
    'quality_score': fields.Integer(description='Quality score'),
    'impressions': fields.Integer(description='Keyword impressions'),
    'clicks': fields.Integer(description='Keyword clicks'),
    'cost': fields.Float(description='Keyword cost'),
    'conversions': fields.Integer(description='Keyword conversions')
})

# Mock data storage
ad_accounts = [
    {
        'id': 'google_ads_001',
        'platform': 'google',
        'name': 'Main Google Ads Account',
        'status': 'connected',
        'currency': 'USD',
        'balance': 2500.75,
        'daily_budget': 150.00,
        'monthly_spend': 3420.50,
        'last_sync': '2024-01-20T10:30:00Z',
        'account_id': '123-456-7890',
        'time_zone': 'America/New_York'
    },
    {
        'id': 'facebook_ads_001',
        'platform': 'facebook',
        'name': 'Facebook Business Account',
        'status': 'connected',
        'currency': 'USD',
        'balance': 1850.25,
        'daily_budget': 100.00,
        'monthly_spend': 2890.75,
        'last_sync': '2024-01-20T09:15:00Z',
        'account_id': 'act_987654321',
        'time_zone': 'America/New_York'
    },
    {
        'id': 'microsoft_ads_001',
        'platform': 'microsoft',
        'name': 'Microsoft Advertising',
        'status': 'error',
        'currency': 'USD',
        'balance': 0.00,
        'daily_budget': 75.00,
        'monthly_spend': 1245.30,
        'last_sync': '2024-01-19T14:30:00Z',
        'account_id': '456789123',
        'time_zone': 'America/New_York'
    }
]

campaigns = [
    {
        'id': 'campaign_001',
        'name': 'Brand Awareness Q1 2024',
        'platform': 'google',
        'status': 'active',
        'objective': 'brand_awareness',
        'budget': 1500.00,
        'spent': 1234.56,
        'impressions': 45230,
        'clicks': 892,
        'conversions': 67,
        'ctr': 1.97,
        'cpc': 1.38,
        'roas': 4.2,
        'created_date': '2024-01-01T00:00:00Z',
        'end_date': '2024-03-31T23:59:59Z',
        'target_audience': {
            'age_range': '25-54',
            'interests': ['technology', 'business', 'marketing'],
            'locations': ['United States', 'Canada']
        },
        'ad_copy': 'Discover innovative solutions for your business needs. Get started today!'
    },
    {
        'id': 'campaign_002',
        'name': 'Lead Generation - Facebook',
        'platform': 'facebook',
        'status': 'active',
        'objective': 'lead_generation',
        'budget': 2000.00,
        'spent': 1567.89,
        'impressions': 67890,
        'clicks': 1234,
        'conversions': 156,
        'ctr': 1.82,
        'cpc': 1.27,
        'roas': 5.8,
        'created_date': '2024-01-15T00:00:00Z',
        'end_date': '2024-02-29T23:59:59Z',
        'target_audience': {
            'age_range': '30-65',
            'interests': ['small business', 'entrepreneurship', 'digital marketing'],
            'locations': ['United States']
        },
        'ad_copy': 'Transform your business with our proven marketing strategies. Download our free guide!'
    },
    {
        'id': 'campaign_003',
        'name': 'Product Launch Campaign',
        'platform': 'google',
        'status': 'paused',
        'objective': 'conversions',
        'budget': 3000.00,
        'spent': 2456.78,
        'impressions': 89450,
        'clicks': 1567,
        'conversions': 234,
        'ctr': 1.75,
        'cpc': 1.57,
        'roas': 6.2,
        'created_date': '2024-01-10T00:00:00Z',
        'end_date': '2024-02-10T23:59:59Z',
        'target_audience': {
            'age_range': '25-45',
            'interests': ['technology', 'innovation', 'software'],
            'locations': ['United States', 'United Kingdom', 'Australia']
        },
        'ad_copy': 'Revolutionary new product now available! Limited time offer - 30% off for early adopters.'
    }
]

ad_groups = [
    {
        'id': 'adgroup_001',
        'campaign_id': 'campaign_001',
        'name': 'Tech Keywords',
        'status': 'active',
        'bid_strategy': 'manual_cpc',
        'max_cpc': 2.50,
        'keywords': ['business software', 'productivity tools', 'enterprise solutions'],
        'negative_keywords': ['free', 'cheap', 'discount'],
        'demographics': {
            'age_range': '25-54',
            'gender': 'all'
        },
        'locations': ['United States', 'Canada']
    },
    {
        'id': 'adgroup_002',
        'campaign_id': 'campaign_002',
        'name': 'Marketing Services',
        'status': 'active',
        'bid_strategy': 'target_cpa',
        'max_cpc': 3.00,
        'keywords': ['digital marketing', 'marketing automation', 'lead generation'],
        'negative_keywords': ['jobs', 'career', 'hiring'],
        'demographics': {
            'age_range': '30-65',
            'gender': 'all'
        },
        'locations': ['United States']
    }
]

keywords = [
    {
        'id': 'keyword_001',
        'ad_group_id': 'adgroup_001',
        'keyword': 'business software',
        'match_type': 'broad_match',
        'status': 'active',
        'bid': 2.25,
        'quality_score': 8,
        'impressions': 12450,
        'clicks': 234,
        'cost': 526.50,
        'conversions': 18
    },
    {
        'id': 'keyword_002',
        'ad_group_id': 'adgroup_001',
        'keyword': 'productivity tools',
        'match_type': 'phrase_match',
        'status': 'active',
        'bid': 1.95,
        'quality_score': 7,
        'impressions': 8930,
        'clicks': 167,
        'cost': 325.65,
        'conversions': 12
    },
    {
        'id': 'keyword_003',
        'ad_group_id': 'adgroup_002',
        'keyword': 'digital marketing',
        'match_type': 'exact_match',
        'status': 'active',
        'bid': 2.80,
        'quality_score': 9,
        'impressions': 15670,
        'clicks': 345,
        'cost': 966.00,
        'conversions': 28
    }
]

advertising_analytics = {
    'total_campaigns': len(campaigns),
    'active_campaigns': len([c for c in campaigns if c['status'] == 'active']),
    'total_spend': sum(c['spent'] for c in campaigns),
    'total_impressions': sum(c['impressions'] for c in campaigns),
    'total_clicks': sum(c['clicks'] for c in campaigns),
    'total_conversions': sum(c['conversions'] for c in campaigns),
    'avg_ctr': sum(c['ctr'] for c in campaigns) / len(campaigns) if campaigns else 0,
    'avg_cpc': sum(c['cpc'] for c in campaigns) / len(campaigns) if campaigns else 0,
    'avg_roas': sum(c['roas'] for c in campaigns) / len(campaigns) if campaigns else 0,
    'spend_by_platform': [
        {
            'platform': 'google',
            'spend': sum(c['spent'] for c in campaigns if c['platform'] == 'google'),
            'percentage': 65.2
        },
        {
            'platform': 'facebook',
            'spend': sum(c['spent'] for c in campaigns if c['platform'] == 'facebook'),
            'percentage': 34.8
        }
    ],
    'performance_trend': [
        {'date': '2024-01-15', 'spend': 245.67, 'conversions': 18, 'roas': 4.2},
        {'date': '2024-01-16', 'spend': 289.34, 'conversions': 22, 'roas': 4.8},
        {'date': '2024-01-17', 'spend': 312.45, 'conversions': 25, 'roas': 5.1},
        {'date': '2024-01-18', 'spend': 298.76, 'conversions': 21, 'roas': 4.6},
        {'date': '2024-01-19', 'spend': 334.89, 'conversions': 28, 'roas': 5.4},
        {'date': '2024-01-20', 'spend': 356.12, 'conversions': 31, 'roas': 5.8}
    ]
}

@ads_ns.route('/accounts')
class AdAccounts(Resource):
    @ads_ns.doc('get_ad_accounts')
    @ads_ns.marshal_list_with(ad_account_model)
    def get(self):
        """Get all advertising accounts"""
        try:
            platform = request.args.get('platform')
            
            filtered_accounts = ad_accounts
            if platform:
                filtered_accounts = [acc for acc in filtered_accounts if acc['platform'] == platform]
            
            return {
                'success': True,
                'accounts': filtered_accounts,
                'total_accounts': len(filtered_accounts),
                'connected_count': len([acc for acc in filtered_accounts if acc['status'] == 'connected'])
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @ads_ns.doc('connect_ad_account')
    @ads_ns.expect(ad_account_model)
    def post(self):
        """Connect a new advertising account"""
        try:
            data = request.get_json()
            
            new_account = {
                'id': f"{data['platform']}_ads_{uuid.uuid4().hex[:6]}",
                'platform': data['platform'],
                'name': data['name'],
                'status': 'connected',
                'currency': data.get('currency', 'USD'),
                'balance': data.get('balance', 0.0),
                'daily_budget': data.get('daily_budget', 0.0),
                'monthly_spend': 0.0,
                'last_sync': datetime.now().isoformat() + 'Z',
                'account_id': data.get('account_id', ''),
                'time_zone': data.get('time_zone', 'UTC')
            }
            
            ad_accounts.append(new_account)
            
            return {
                'success': True,
                'message': f'{data["platform"]} advertising account connected successfully',
                'account': new_account
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@ads_ns.route('/campaigns')
class Campaigns(Resource):
    @ads_ns.doc('get_campaigns')
    @ads_ns.marshal_list_with(campaign_model)
    def get(self):
        """Get all advertising campaigns"""
        try:
            platform = request.args.get('platform')
            status = request.args.get('status')
            
            filtered_campaigns = campaigns
            
            if platform:
                filtered_campaigns = [c for c in filtered_campaigns if c['platform'] == platform]
            
            if status:
                filtered_campaigns = [c for c in filtered_campaigns if c['status'] == status]
            
            return {
                'success': True,
                'campaigns': filtered_campaigns,
                'total_campaigns': len(filtered_campaigns)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @ads_ns.doc('create_campaign')
    @ads_ns.expect(campaign_model)
    def post(self):
        """Create a new advertising campaign"""
        try:
            data = request.get_json()
            
            new_campaign = {
                'id': f"campaign_{uuid.uuid4().hex[:6]}",
                'name': data['name'],
                'platform': data['platform'],
                'status': data.get('status', 'draft'),
                'objective': data.get('objective', 'conversions'),
                'budget': data.get('budget', 0.0),
                'spent': 0.0,
                'impressions': 0,
                'clicks': 0,
                'conversions': 0,
                'ctr': 0.0,
                'cpc': 0.0,
                'roas': 0.0,
                'created_date': datetime.now().isoformat() + 'Z',
                'end_date': data.get('end_date'),
                'target_audience': data.get('target_audience', {}),
                'ad_copy': data.get('ad_copy', '')
            }
            
            campaigns.append(new_campaign)
            
            return {
                'success': True,
                'message': 'Campaign created successfully',
                'campaign': new_campaign
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@ads_ns.route('/campaigns/<string:campaign_id>')
class Campaign(Resource):
    @ads_ns.doc('get_campaign')
    def get(self, campaign_id):
        """Get a specific campaign"""
        try:
            campaign = next((c for c in campaigns if c['id'] == campaign_id), None)
            
            if not campaign:
                return {'success': False, 'error': 'Campaign not found'}, 404
            
            return {
                'success': True,
                'campaign': campaign
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @ads_ns.doc('update_campaign')
    def put(self, campaign_id):
        """Update a campaign"""
        try:
            data = request.get_json()
            campaign = next((c for c in campaigns if c['id'] == campaign_id), None)
            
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

    @ads_ns.doc('delete_campaign')
    def delete(self, campaign_id):
        """Delete a campaign"""
        try:
            global campaigns
            campaigns = [c for c in campaigns if c['id'] != campaign_id]
            
            return {
                'success': True,
                'message': 'Campaign deleted successfully'
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@ads_ns.route('/campaigns/<string:campaign_id>/pause')
class CampaignPause(Resource):
    @ads_ns.doc('pause_campaign')
    def post(self, campaign_id):
        """Pause a campaign"""
        try:
            campaign = next((c for c in campaigns if c['id'] == campaign_id), None)
            
            if not campaign:
                return {'success': False, 'error': 'Campaign not found'}, 404
            
            campaign['status'] = 'paused'
            
            return {
                'success': True,
                'message': 'Campaign paused successfully',
                'campaign': campaign
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@ads_ns.route('/campaigns/<string:campaign_id>/resume')
class CampaignResume(Resource):
    @ads_ns.doc('resume_campaign')
    def post(self, campaign_id):
        """Resume a paused campaign"""
        try:
            campaign = next((c for c in campaigns if c['id'] == campaign_id), None)
            
            if not campaign:
                return {'success': False, 'error': 'Campaign not found'}, 404
            
            campaign['status'] = 'active'
            
            return {
                'success': True,
                'message': 'Campaign resumed successfully',
                'campaign': campaign
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@ads_ns.route('/ad-groups')
class AdGroups(Resource):
    @ads_ns.doc('get_ad_groups')
    @ads_ns.marshal_list_with(ad_group_model)
    def get(self):
        """Get all ad groups"""
        try:
            campaign_id = request.args.get('campaign_id')
            
            filtered_ad_groups = ad_groups
            if campaign_id:
                filtered_ad_groups = [ag for ag in filtered_ad_groups if ag['campaign_id'] == campaign_id]
            
            return {
                'success': True,
                'ad_groups': filtered_ad_groups,
                'total_ad_groups': len(filtered_ad_groups)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @ads_ns.doc('create_ad_group')
    @ads_ns.expect(ad_group_model)
    def post(self):
        """Create a new ad group"""
        try:
            data = request.get_json()
            
            new_ad_group = {
                'id': f"adgroup_{uuid.uuid4().hex[:6]}",
                'campaign_id': data['campaign_id'],
                'name': data['name'],
                'status': data.get('status', 'active'),
                'bid_strategy': data.get('bid_strategy', 'manual_cpc'),
                'max_cpc': data.get('max_cpc', 1.0),
                'keywords': data.get('keywords', []),
                'negative_keywords': data.get('negative_keywords', []),
                'demographics': data.get('demographics', {}),
                'locations': data.get('locations', [])
            }
            
            ad_groups.append(new_ad_group)
            
            return {
                'success': True,
                'message': 'Ad group created successfully',
                'ad_group': new_ad_group
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@ads_ns.route('/keywords')
class Keywords(Resource):
    @ads_ns.doc('get_keywords')
    @ads_ns.marshal_list_with(keyword_model)
    def get(self):
        """Get all keywords"""
        try:
            ad_group_id = request.args.get('ad_group_id')
            
            filtered_keywords = keywords
            if ad_group_id:
                filtered_keywords = [k for k in filtered_keywords if k['ad_group_id'] == ad_group_id]
            
            return {
                'success': True,
                'keywords': filtered_keywords,
                'total_keywords': len(filtered_keywords)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @ads_ns.doc('add_keyword')
    @ads_ns.expect(keyword_model)
    def post(self):
        """Add a new keyword"""
        try:
            data = request.get_json()
            
            new_keyword = {
                'id': f"keyword_{uuid.uuid4().hex[:6]}",
                'ad_group_id': data['ad_group_id'],
                'keyword': data['keyword'],
                'match_type': data.get('match_type', 'broad_match'),
                'status': data.get('status', 'active'),
                'bid': data.get('bid', 1.0),
                'quality_score': 0,
                'impressions': 0,
                'clicks': 0,
                'cost': 0.0,
                'conversions': 0
            }
            
            keywords.append(new_keyword)
            
            return {
                'success': True,
                'message': 'Keyword added successfully',
                'keyword': new_keyword
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@ads_ns.route('/analytics')
class AdvertisingAnalytics(Resource):
    @ads_ns.doc('get_advertising_analytics')
    def get(self):
        """Get advertising analytics"""
        try:
            platform = request.args.get('platform')
            date_range = request.args.get('date_range', '30')
            
            analytics_data = advertising_analytics.copy()
            
            if platform:
                # Filter analytics by platform
                platform_campaigns = [c for c in campaigns if c['platform'] == platform]
                analytics_data.update({
                    'total_campaigns': len(platform_campaigns),
                    'active_campaigns': len([c for c in platform_campaigns if c['status'] == 'active']),
                    'total_spend': sum(c['spent'] for c in platform_campaigns),
                    'total_impressions': sum(c['impressions'] for c in platform_campaigns),
                    'total_clicks': sum(c['clicks'] for c in platform_campaigns),
                    'total_conversions': sum(c['conversions'] for c in platform_campaigns)
                })
            
            return {
                'success': True,
                'analytics': analytics_data
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@ads_ns.route('/performance-report')
class PerformanceReport(Resource):
    @ads_ns.doc('get_performance_report')
    def get(self):
        """Get detailed performance report"""
        try:
            start_date = request.args.get('start_date')
            end_date = request.args.get('end_date')
            platform = request.args.get('platform')
            
            # Generate performance report
            report_data = {
                'report_period': {
                    'start_date': start_date or '2024-01-01',
                    'end_date': end_date or '2024-01-31'
                },
                'summary': {
                    'total_spend': 5259.23,
                    'total_impressions': 202570,
                    'total_clicks': 3693,
                    'total_conversions': 457,
                    'avg_ctr': 1.82,
                    'avg_cpc': 1.42,
                    'avg_roas': 5.1
                },
                'top_performing_campaigns': [
                    {
                        'name': 'Lead Generation - Facebook',
                        'platform': 'facebook',
                        'roas': 5.8,
                        'conversions': 156,
                        'spend': 1567.89
                    },
                    {
                        'name': 'Product Launch Campaign',
                        'platform': 'google',
                        'roas': 6.2,
                        'conversions': 234,
                        'spend': 2456.78
                    }
                ],
                'recommendations': [
                    {
                        'type': 'budget_optimization',
                        'message': 'Increase budget for high-performing campaigns',
                        'priority': 'high'
                    },
                    {
                        'type': 'keyword_expansion',
                        'message': 'Add more keywords to successful ad groups',
                        'priority': 'medium'
                    },
                    {
                        'type': 'negative_keywords',
                        'message': 'Add negative keywords to reduce irrelevant clicks',
                        'priority': 'medium'
                    }
                ]
            }
            
            return {
                'success': True,
                'report': report_data
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@ads_ns.route('/bid-optimization')
class BidOptimization(Resource):
    @ads_ns.doc('optimize_bids')
    def post(self):
        """Optimize keyword bids based on performance"""
        try:
            data = request.get_json()
            campaign_id = data.get('campaign_id')
            optimization_goal = data.get('goal', 'maximize_conversions')
            
            # Simulate bid optimization
            optimized_keywords = []
            for keyword in keywords:
                if not campaign_id or any(ag['campaign_id'] == campaign_id for ag in ad_groups if ag['id'] == keyword['ad_group_id']):
                    # Simple optimization logic
                    if keyword['quality_score'] >= 8 and keyword['conversions'] > 10:
                        new_bid = min(keyword['bid'] * 1.2, 5.0)  # Increase bid by 20%, max $5
                    elif keyword['quality_score'] < 5 or keyword['conversions'] == 0:
                        new_bid = max(keyword['bid'] * 0.8, 0.5)  # Decrease bid by 20%, min $0.5
                    else:
                        new_bid = keyword['bid']  # Keep current bid
                    
                    optimized_keywords.append({
                        'keyword_id': keyword['id'],
                        'keyword': keyword['keyword'],
                        'current_bid': keyword['bid'],
                        'recommended_bid': round(new_bid, 2),
                        'change_percentage': round(((new_bid - keyword['bid']) / keyword['bid']) * 100, 1)
                    })
            
            return {
                'success': True,
                'message': 'Bid optimization completed',
                'optimized_keywords': optimized_keywords,
                'optimization_goal': optimization_goal
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

# Register routes with Flask app
def register_paid_advertising_routes(app):
    """Register paid advertising routes with the Flask app"""
    from swagger_config import api
    # Add the namespace to the API instance
    api.add_namespace(ads_ns)
    app.register_blueprint(paid_advertising_bp, url_prefix='/api')