"""
Analytics and Reporting API Module
Handles comprehensive analytics, reporting, data visualization, and insights
"""

from flask import Blueprint, request, jsonify
from flask_restx import Resource, fields
from datetime import datetime, timedelta
import json
from typing import Dict, List, Any
import uuid
import random
from swagger_config import analytics_reporting_ns

# Create blueprint
analytics_reporting_bp = Blueprint('analytics_reporting', __name__)

# Use namespace from swagger_config
analytics_ns = analytics_reporting_ns

# Data models for Swagger documentation
dashboard_widget_model = analytics_ns.model('DashboardWidget', {
    'id': fields.String(required=True, description='Widget ID'),
    'name': fields.String(required=True, description='Widget name'),
    'type': fields.String(required=True, description='Widget type'),
    'title': fields.String(description='Widget title'),
    'description': fields.String(description='Widget description'),
    'data_source': fields.String(description='Data source'),
    'configuration': fields.Raw(description='Widget configuration'),
    'position': fields.Raw(description='Widget position and size'),
    'filters': fields.Raw(description='Applied filters'),
    'refresh_interval': fields.Integer(description='Refresh interval in seconds'),
    'created_date': fields.String(description='Creation date'),
    'last_updated': fields.String(description='Last update date'),
    'is_active': fields.Boolean(description='Widget active status')
})

custom_report_model = analytics_ns.model('CustomReport', {
    'id': fields.String(required=True, description='Report ID'),
    'name': fields.String(required=True, description='Report name'),
    'description': fields.String(description='Report description'),
    'report_type': fields.String(description='Type of report'),
    'data_sources': fields.List(fields.String, description='Data sources'),
    'metrics': fields.List(fields.String, description='Selected metrics'),
    'dimensions': fields.List(fields.String, description='Selected dimensions'),
    'filters': fields.Raw(description='Report filters'),
    'date_range': fields.Raw(description='Date range configuration'),
    'visualization': fields.Raw(description='Visualization settings'),
    'schedule': fields.Raw(description='Report schedule'),
    'recipients': fields.List(fields.String, description='Report recipients'),
    'created_by': fields.String(description='Report creator'),
    'created_date': fields.String(description='Creation date'),
    'last_generated': fields.String(description='Last generation date'),
    'is_active': fields.Boolean(description='Report active status')
})

analytics_insight_model = analytics_ns.model('AnalyticsInsight', {
    'id': fields.String(required=True, description='Insight ID'),
    'title': fields.String(required=True, description='Insight title'),
    'description': fields.String(description='Insight description'),
    'insight_type': fields.String(description='Type of insight'),
    'category': fields.String(description='Insight category'),
    'priority': fields.String(description='Insight priority'),
    'data': fields.Raw(description='Insight data'),
    'recommendations': fields.List(fields.String, description='Recommendations'),
    'impact_score': fields.Float(description='Impact score'),
    'confidence_level': fields.Float(description='Confidence level'),
    'date_generated': fields.String(description='Generation date'),
    'is_actionable': fields.Boolean(description='Whether insight is actionable'),
    'status': fields.String(description='Insight status')
})

# Mock data storage
dashboard_widgets = [
    {
        'id': 'widget_001',
        'name': 'Total Revenue',
        'type': 'metric_card',
        'title': 'Total Revenue',
        'description': 'Total revenue across all channels',
        'data_source': 'sales_data',
        'configuration': {
            'metric': 'total_revenue',
            'format': 'currency',
            'comparison': 'previous_period',
            'show_trend': True
        },
        'position': {'x': 0, 'y': 0, 'width': 3, 'height': 2},
        'filters': {'date_range': 'last_30_days'},
        'refresh_interval': 300,
        'created_date': '2023-11-01T00:00:00Z',
        'last_updated': '2024-01-21T10:30:00Z',
        'is_active': True
    },
    {
        'id': 'widget_002',
        'name': 'Lead Conversion Funnel',
        'type': 'funnel_chart',
        'title': 'Lead Conversion Funnel',
        'description': 'Conversion rates through the sales funnel',
        'data_source': 'lead_data',
        'configuration': {
            'stages': ['Visitor', 'Lead', 'Qualified', 'Opportunity', 'Customer'],
            'show_percentages': True,
            'color_scheme': 'blue'
        },
        'position': {'x': 3, 'y': 0, 'width': 6, 'height': 4},
        'filters': {'date_range': 'last_90_days'},
        'refresh_interval': 600,
        'created_date': '2023-11-15T00:00:00Z',
        'last_updated': '2024-01-20T14:15:00Z',
        'is_active': True
    },
    {
        'id': 'widget_003',
        'name': 'Traffic Sources',
        'type': 'pie_chart',
        'title': 'Traffic Sources',
        'description': 'Website traffic breakdown by source',
        'data_source': 'web_analytics',
        'configuration': {
            'metric': 'sessions',
            'dimension': 'source',
            'show_labels': True,
            'show_legend': True
        },
        'position': {'x': 9, 'y': 0, 'width': 3, 'height': 4},
        'filters': {'date_range': 'last_30_days'},
        'refresh_interval': 900,
        'created_date': '2023-12-01T00:00:00Z',
        'last_updated': '2024-01-19T16:45:00Z',
        'is_active': True
    },
    {
        'id': 'widget_004',
        'name': 'Campaign Performance',
        'type': 'line_chart',
        'title': 'Campaign Performance Over Time',
        'description': 'Marketing campaign performance trends',
        'data_source': 'campaign_data',
        'configuration': {
            'metrics': ['impressions', 'clicks', 'conversions'],
            'time_granularity': 'daily',
            'show_data_points': True
        },
        'position': {'x': 0, 'y': 4, 'width': 8, 'height': 3},
        'filters': {'date_range': 'last_60_days', 'campaign_status': 'active'},
        'refresh_interval': 1800,
        'created_date': '2023-12-15T00:00:00Z',
        'last_updated': '2024-01-18T11:20:00Z',
        'is_active': True
    },
    {
        'id': 'widget_005',
        'name': 'Top Performing Content',
        'type': 'table',
        'title': 'Top Performing Content',
        'description': 'Best performing content pieces by engagement',
        'data_source': 'content_analytics',
        'configuration': {
            'columns': ['title', 'views', 'engagement_rate', 'conversions'],
            'sort_by': 'engagement_rate',
            'limit': 10
        },
        'position': {'x': 8, 'y': 4, 'width': 4, 'height': 3},
        'filters': {'date_range': 'last_30_days', 'content_type': 'all'},
        'refresh_interval': 3600,
        'created_date': '2024-01-01T00:00:00Z',
        'last_updated': '2024-01-17T13:30:00Z',
        'is_active': True
    }
]

custom_reports = [
    {
        'id': 'report_001',
        'name': 'Monthly Marketing Performance',
        'description': 'Comprehensive monthly marketing performance report',
        'report_type': 'marketing_performance',
        'data_sources': ['campaign_data', 'lead_data', 'web_analytics', 'social_media'],
        'metrics': [
            'total_impressions', 'total_clicks', 'click_through_rate',
            'cost_per_click', 'conversion_rate', 'cost_per_acquisition',
            'return_on_ad_spend', 'lead_generation', 'qualified_leads'
        ],
        'dimensions': ['campaign_name', 'channel', 'audience_segment', 'geographic_location'],
        'filters': {
            'campaign_status': 'active',
            'min_spend': 100,
            'exclude_test_campaigns': True
        },
        'date_range': {
            'type': 'relative',
            'period': 'last_month',
            'comparison': 'previous_month'
        },
        'visualization': {
            'charts': ['line_chart', 'bar_chart', 'pie_chart'],
            'tables': ['campaign_summary', 'top_performers'],
            'format': 'pdf'
        },
        'schedule': {
            'frequency': 'monthly',
            'day_of_month': 1,
            'time': '09:00',
            'timezone': 'UTC'
        },
        'recipients': ['marketing@company.com', 'cmo@company.com'],
        'created_by': 'marketing_manager',
        'created_date': '2023-11-01T00:00:00Z',
        'last_generated': '2024-01-01T09:00:00Z',
        'is_active': True
    },
    {
        'id': 'report_002',
        'name': 'Sales Pipeline Analysis',
        'description': 'Detailed analysis of sales pipeline and conversion rates',
        'report_type': 'sales_analysis',
        'data_sources': ['lead_data', 'sales_data', 'crm_data'],
        'metrics': [
            'total_leads', 'qualified_leads', 'opportunities_created',
            'deals_closed', 'average_deal_size', 'sales_cycle_length',
            'win_rate', 'pipeline_velocity'
        ],
        'dimensions': ['lead_source', 'sales_rep', 'industry', 'company_size'],
        'filters': {
            'lead_status': ['qualified', 'opportunity', 'closed_won', 'closed_lost'],
            'min_deal_value': 1000
        },
        'date_range': {
            'type': 'relative',
            'period': 'last_quarter',
            'comparison': 'previous_quarter'
        },
        'visualization': {
            'charts': ['funnel_chart', 'bar_chart', 'scatter_plot'],
            'tables': ['pipeline_summary', 'rep_performance'],
            'format': 'excel'
        },
        'schedule': {
            'frequency': 'weekly',
            'day_of_week': 'monday',
            'time': '08:00',
            'timezone': 'UTC'
        },
        'recipients': ['sales@company.com', 'cso@company.com'],
        'created_by': 'sales_manager',
        'created_date': '2023-12-01T00:00:00Z',
        'last_generated': '2024-01-15T08:00:00Z',
        'is_active': True
    },
    {
        'id': 'report_003',
        'name': 'Website Analytics Summary',
        'description': 'Weekly website performance and user behavior analysis',
        'report_type': 'web_analytics',
        'data_sources': ['web_analytics', 'conversion_data'],
        'metrics': [
            'unique_visitors', 'page_views', 'session_duration',
            'bounce_rate', 'conversion_rate', 'goal_completions',
            'organic_traffic', 'paid_traffic'
        ],
        'dimensions': ['traffic_source', 'device_type', 'geographic_location', 'page_path'],
        'filters': {
            'exclude_internal_traffic': True,
            'min_session_duration': 10
        },
        'date_range': {
            'type': 'relative',
            'period': 'last_week',
            'comparison': 'previous_week'
        },
        'visualization': {
            'charts': ['area_chart', 'heatmap', 'geo_map'],
            'tables': ['top_pages', 'traffic_sources'],
            'format': 'html'
        },
        'schedule': {
            'frequency': 'weekly',
            'day_of_week': 'monday',
            'time': '07:00',
            'timezone': 'UTC'
        },
        'recipients': ['digital@company.com', 'cmo@company.com'],
        'created_by': 'digital_analyst',
        'created_date': '2023-10-15T00:00:00Z',
        'last_generated': '2024-01-22T07:00:00Z',
        'is_active': True
    }
]

analytics_insights = [
    {
        'id': 'insight_001',
        'title': 'Email Campaign Performance Surge',
        'description': 'Email campaigns are showing 35% higher open rates compared to last month',
        'insight_type': 'performance_improvement',
        'category': 'email_marketing',
        'priority': 'high',
        'data': {
            'current_open_rate': 42.3,
            'previous_open_rate': 31.4,
            'improvement': 34.7,
            'campaigns_analyzed': 15,
            'time_period': 'last_30_days'
        },
        'recommendations': [
            'Continue using the subject line patterns that are working well',
            'Apply successful email templates to other campaigns',
            'Increase email frequency for highly engaged segments'
        ],
        'impact_score': 8.5,
        'confidence_level': 92.3,
        'date_generated': '2024-01-21T10:15:00Z',
        'is_actionable': True,
        'status': 'new'
    },
    {
        'id': 'insight_002',
        'title': 'Mobile Traffic Conversion Gap',
        'description': 'Mobile traffic accounts for 65% of visits but only 32% of conversions',
        'insight_type': 'conversion_optimization',
        'category': 'web_analytics',
        'priority': 'high',
        'data': {
            'mobile_traffic_percentage': 65.2,
            'mobile_conversion_percentage': 32.1,
            'desktop_conversion_rate': 4.8,
            'mobile_conversion_rate': 1.9,
            'potential_revenue_impact': 45000
        },
        'recommendations': [
            'Optimize mobile checkout process',
            'Implement mobile-specific landing pages',
            'Reduce form fields on mobile devices',
            'Improve mobile page load speeds'
        ],
        'impact_score': 9.2,
        'confidence_level': 88.7,
        'date_generated': '2024-01-20T14:30:00Z',
        'is_actionable': True,
        'status': 'in_progress'
    },
    {
        'id': 'insight_003',
        'title': 'Social Media Engagement Peak Times',
        'description': 'Social media posts published between 2-4 PM show 78% higher engagement',
        'insight_type': 'timing_optimization',
        'category': 'social_media',
        'priority': 'medium',
        'data': {
            'peak_hours': [14, 15, 16],
            'peak_engagement_rate': 6.8,
            'average_engagement_rate': 3.8,
            'improvement_potential': 78.9,
            'posts_analyzed': 245
        },
        'recommendations': [
            'Schedule more posts during 2-4 PM window',
            'Test content variations during peak hours',
            'Adjust posting schedule for different time zones'
        ],
        'impact_score': 6.7,
        'confidence_level': 85.4,
        'date_generated': '2024-01-19T16:45:00Z',
        'is_actionable': True,
        'status': 'implemented'
    },
    {
        'id': 'insight_004',
        'title': 'Lead Scoring Model Accuracy',
        'description': 'Current lead scoring model has 73% accuracy in predicting conversions',
        'insight_type': 'model_performance',
        'category': 'lead_generation',
        'priority': 'medium',
        'data': {
            'model_accuracy': 73.2,
            'true_positives': 156,
            'false_positives': 42,
            'true_negatives': 298,
            'false_negatives': 67,
            'leads_analyzed': 563
        },
        'recommendations': [
            'Add website behavior data to scoring model',
            'Include email engagement metrics',
            'Adjust scoring weights based on recent conversions',
            'Implement machine learning for dynamic scoring'
        ],
        'impact_score': 7.8,
        'confidence_level': 79.6,
        'date_generated': '2024-01-18T11:20:00Z',
        'is_actionable': True,
        'status': 'new'
    },
    {
        'id': 'insight_005',
        'title': 'Content Performance by Topic',
        'description': 'How-to content generates 2.3x more leads than product-focused content',
        'insight_type': 'content_optimization',
        'category': 'content_marketing',
        'priority': 'high',
        'data': {
            'how_to_lead_rate': 8.7,
            'product_lead_rate': 3.8,
            'multiplier': 2.29,
            'how_to_content_pieces': 23,
            'product_content_pieces': 45,
            'total_leads_generated': 267
        },
        'recommendations': [
            'Increase production of how-to content',
            'Repurpose existing product content into educational formats',
            'Create content series around common customer questions',
            'Optimize how-to content for search engines'
        ],
        'impact_score': 8.9,
        'confidence_level': 91.2,
        'date_generated': '2024-01-17T13:30:00Z',
        'is_actionable': True,
        'status': 'new'
    }
]

# Generate mock analytics data
def generate_time_series_data(days=30, base_value=1000, variance=0.2):
    """Generate mock time series data"""
    data = []
    current_date = datetime.now() - timedelta(days=days)
    
    for i in range(days):
        # Add some randomness and trend
        trend_factor = 1 + (i / days) * 0.1  # Slight upward trend
        random_factor = 1 + random.uniform(-variance, variance)
        value = int(base_value * trend_factor * random_factor)
        
        data.append({
            'date': current_date.strftime('%Y-%m-%d'),
            'value': value
        })
        current_date += timedelta(days=1)
    
    return data

def generate_channel_data():
    """Generate mock channel performance data"""
    channels = ['Organic Search', 'Paid Search', 'Social Media', 'Email', 'Direct', 'Referral']
    data = []
    
    for channel in channels:
        data.append({
            'channel': channel,
            'sessions': random.randint(500, 5000),
            'conversions': random.randint(10, 200),
            'revenue': random.randint(1000, 50000),
            'cost': random.randint(100, 10000) if 'Paid' in channel else 0
        })
    
    return data

@analytics_ns.route('/dashboard/widgets')
class DashboardWidgets(Resource):
    @analytics_ns.doc('get_dashboard_widgets')
    @analytics_ns.marshal_list_with(dashboard_widget_model)
    def get(self):
        """Get all dashboard widgets"""
        try:
            widget_type = request.args.get('type')
            active_only = request.args.get('active_only', 'false').lower() == 'true'
            
            filtered_widgets = dashboard_widgets
            
            if widget_type:
                filtered_widgets = [w for w in filtered_widgets if w['type'] == widget_type]
            
            if active_only:
                filtered_widgets = [w for w in filtered_widgets if w['is_active']]
            
            return {
                'success': True,
                'widgets': filtered_widgets,
                'total_widgets': len(filtered_widgets)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @analytics_ns.doc('create_dashboard_widget')
    @analytics_ns.expect(dashboard_widget_model)
    def post(self):
        """Create a new dashboard widget"""
        try:
            data = request.get_json()
            
            new_widget = {
                'id': f"widget_{uuid.uuid4().hex[:6]}",
                'name': data['name'],
                'type': data['type'],
                'title': data.get('title', data['name']),
                'description': data.get('description', ''),
                'data_source': data['data_source'],
                'configuration': data.get('configuration', {}),
                'position': data.get('position', {'x': 0, 'y': 0, 'width': 4, 'height': 3}),
                'filters': data.get('filters', {}),
                'refresh_interval': data.get('refresh_interval', 300),
                'created_date': datetime.now().isoformat() + 'Z',
                'last_updated': datetime.now().isoformat() + 'Z',
                'is_active': data.get('is_active', True)
            }
            
            dashboard_widgets.append(new_widget)
            
            return {
                'success': True,
                'message': 'Dashboard widget created successfully',
                'widget': new_widget
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@analytics_ns.route('/dashboard/widgets/<string:widget_id>')
class DashboardWidget(Resource):
    @analytics_ns.doc('get_dashboard_widget')
    def get(self, widget_id):
        """Get a specific dashboard widget"""
        try:
            widget = next((w for w in dashboard_widgets if w['id'] == widget_id), None)
            
            if not widget:
                return {'success': False, 'error': 'Widget not found'}, 404
            
            return {
                'success': True,
                'widget': widget
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @analytics_ns.doc('update_dashboard_widget')
    def put(self, widget_id):
        """Update a dashboard widget"""
        try:
            data = request.get_json()
            widget = next((w for w in dashboard_widgets if w['id'] == widget_id), None)
            
            if not widget:
                return {'success': False, 'error': 'Widget not found'}, 404
            
            # Update widget fields
            for key, value in data.items():
                if key in widget:
                    widget[key] = value
            
            widget['last_updated'] = datetime.now().isoformat() + 'Z'
            
            return {
                'success': True,
                'message': 'Widget updated successfully',
                'widget': widget
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @analytics_ns.doc('delete_dashboard_widget')
    def delete(self, widget_id):
        """Delete a dashboard widget"""
        try:
            global dashboard_widgets
            dashboard_widgets = [w for w in dashboard_widgets if w['id'] != widget_id]
            
            return {
                'success': True,
                'message': 'Widget deleted successfully'
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@analytics_ns.route('/dashboard/widgets/<string:widget_id>/data')
class WidgetData(Resource):
    @analytics_ns.doc('get_widget_data')
    def get(self, widget_id):
        """Get data for a specific widget"""
        try:
            widget = next((w for w in dashboard_widgets if w['id'] == widget_id), None)
            
            if not widget:
                return {'success': False, 'error': 'Widget not found'}, 404
            
            # Generate mock data based on widget type
            if widget['type'] == 'metric_card':
                data = {
                    'current_value': random.randint(10000, 100000),
                    'previous_value': random.randint(8000, 90000),
                    'change_percentage': random.uniform(-10, 25),
                    'trend': 'up' if random.random() > 0.3 else 'down'
                }
            elif widget['type'] == 'line_chart':
                data = {
                    'series': [
                        {
                            'name': 'Current Period',
                            'data': generate_time_series_data(30, 1000, 0.2)
                        },
                        {
                            'name': 'Previous Period',
                            'data': generate_time_series_data(30, 900, 0.15)
                        }
                    ]
                }
            elif widget['type'] == 'pie_chart':
                data = {
                    'series': [
                        {'name': 'Organic Search', 'value': 35.2},
                        {'name': 'Paid Search', 'value': 28.7},
                        {'name': 'Social Media', 'value': 18.9},
                        {'name': 'Email', 'value': 10.4},
                        {'name': 'Direct', 'value': 6.8}
                    ]
                }
            elif widget['type'] == 'funnel_chart':
                data = {
                    'stages': [
                        {'name': 'Visitors', 'value': 10000, 'conversion_rate': 100},
                        {'name': 'Leads', 'value': 1200, 'conversion_rate': 12},
                        {'name': 'Qualified', 'value': 480, 'conversion_rate': 40},
                        {'name': 'Opportunities', 'value': 144, 'conversion_rate': 30},
                        {'name': 'Customers', 'value': 36, 'conversion_rate': 25}
                    ]
                }
            elif widget['type'] == 'table':
                data = {
                    'headers': ['Content Title', 'Views', 'Engagement Rate', 'Conversions'],
                    'rows': [
                        ['How to Optimize Your Marketing Strategy', 2456, '8.7%', 23],
                        ['10 Tips for Better Lead Generation', 1892, '7.2%', 18],
                        ['The Ultimate Guide to SEO', 3421, '6.9%', 31],
                        ['Social Media Best Practices', 1567, '5.8%', 12],
                        ['Email Marketing Automation', 2134, '5.4%', 19]
                    ]
                }
            else:
                data = {'message': 'Widget type not supported'}
            
            return {
                'success': True,
                'widget_id': widget_id,
                'data': data,
                'last_updated': datetime.now().isoformat() + 'Z'
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@analytics_ns.route('/reports')
class CustomReports(Resource):
    @analytics_ns.doc('get_custom_reports')
    @analytics_ns.marshal_list_with(custom_report_model)
    def get(self):
        """Get all custom reports"""
        try:
            report_type = request.args.get('type')
            active_only = request.args.get('active_only', 'false').lower() == 'true'
            
            filtered_reports = custom_reports
            
            if report_type:
                filtered_reports = [r for r in filtered_reports if r['report_type'] == report_type]
            
            if active_only:
                filtered_reports = [r for r in filtered_reports if r['is_active']]
            
            return {
                'success': True,
                'reports': filtered_reports,
                'total_reports': len(filtered_reports)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @analytics_ns.doc('create_custom_report')
    @analytics_ns.expect(custom_report_model)
    def post(self):
        """Create a new custom report"""
        try:
            data = request.get_json()
            
            new_report = {
                'id': f"report_{uuid.uuid4().hex[:6]}",
                'name': data['name'],
                'description': data.get('description', ''),
                'report_type': data['report_type'],
                'data_sources': data.get('data_sources', []),
                'metrics': data.get('metrics', []),
                'dimensions': data.get('dimensions', []),
                'filters': data.get('filters', {}),
                'date_range': data.get('date_range', {}),
                'visualization': data.get('visualization', {}),
                'schedule': data.get('schedule', {}),
                'recipients': data.get('recipients', []),
                'created_by': data.get('created_by', 'system'),
                'created_date': datetime.now().isoformat() + 'Z',
                'last_generated': None,
                'is_active': data.get('is_active', True)
            }
            
            custom_reports.append(new_report)
            
            return {
                'success': True,
                'message': 'Custom report created successfully',
                'report': new_report
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@analytics_ns.route('/reports/<string:report_id>')
class CustomReport(Resource):
    @analytics_ns.doc('get_custom_report')
    def get(self, report_id):
        """Get a specific custom report"""
        try:
            report = next((r for r in custom_reports if r['id'] == report_id), None)
            
            if not report:
                return {'success': False, 'error': 'Report not found'}, 404
            
            return {
                'success': True,
                'report': report
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @analytics_ns.doc('update_custom_report')
    def put(self, report_id):
        """Update a custom report"""
        try:
            data = request.get_json()
            report = next((r for r in custom_reports if r['id'] == report_id), None)
            
            if not report:
                return {'success': False, 'error': 'Report not found'}, 404
            
            # Update report fields
            for key, value in data.items():
                if key in report:
                    report[key] = value
            
            return {
                'success': True,
                'message': 'Report updated successfully',
                'report': report
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@analytics_ns.route('/reports/<string:report_id>/generate')
class GenerateReport(Resource):
    @analytics_ns.doc('generate_custom_report')
    def post(self, report_id):
        """Generate a custom report"""
        try:
            report = next((r for r in custom_reports if r['id'] == report_id), None)
            
            if not report:
                return {'success': False, 'error': 'Report not found'}, 404
            
            # Simulate report generation
            report_data = {
                'report_id': report_id,
                'report_name': report['name'],
                'generated_at': datetime.now().isoformat() + 'Z',
                'data': {
                    'summary': {
                        'total_records': random.randint(1000, 10000),
                        'date_range': '2024-01-01 to 2024-01-31',
                        'metrics_count': len(report['metrics']),
                        'dimensions_count': len(report['dimensions'])
                    },
                    'metrics': {
                        metric: random.randint(100, 10000) for metric in report['metrics']
                    },
                    'charts': generate_channel_data(),
                    'trends': generate_time_series_data(30, 1000, 0.15)
                },
                'download_url': f'/api/reports/{report_id}/download',
                'expires_at': (datetime.now() + timedelta(days=7)).isoformat() + 'Z'
            }
            
            # Update last generated timestamp
            report['last_generated'] = datetime.now().isoformat() + 'Z'
            
            return {
                'success': True,
                'message': 'Report generated successfully',
                'report_data': report_data
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@analytics_ns.route('/insights')
class AnalyticsInsights(Resource):
    @analytics_ns.doc('get_analytics_insights')
    @analytics_ns.marshal_list_with(analytics_insight_model)
    def get(self):
        """Get all analytics insights"""
        try:
            category = request.args.get('category')
            priority = request.args.get('priority')
            status = request.args.get('status')
            actionable_only = request.args.get('actionable_only', 'false').lower() == 'true'
            
            filtered_insights = analytics_insights
            
            if category:
                filtered_insights = [i for i in filtered_insights if i['category'] == category]
            
            if priority:
                filtered_insights = [i for i in filtered_insights if i['priority'] == priority]
            
            if status:
                filtered_insights = [i for i in filtered_insights if i['status'] == status]
            
            if actionable_only:
                filtered_insights = [i for i in filtered_insights if i['is_actionable']]
            
            return {
                'success': True,
                'insights': filtered_insights,
                'total_insights': len(filtered_insights)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@analytics_ns.route('/insights/<string:insight_id>')
class AnalyticsInsight(Resource):
    @analytics_ns.doc('get_analytics_insight')
    def get(self, insight_id):
        """Get a specific analytics insight"""
        try:
            insight = next((i for i in analytics_insights if i['id'] == insight_id), None)
            
            if not insight:
                return {'success': False, 'error': 'Insight not found'}, 404
            
            return {
                'success': True,
                'insight': insight
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @analytics_ns.doc('update_insight_status')
    def put(self, insight_id):
        """Update insight status"""
        try:
            data = request.get_json()
            insight = next((i for i in analytics_insights if i['id'] == insight_id), None)
            
            if not insight:
                return {'success': False, 'error': 'Insight not found'}, 404
            
            if 'status' in data:
                insight['status'] = data['status']
            
            return {
                'success': True,
                'message': 'Insight status updated successfully',
                'insight': insight
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@analytics_ns.route('/overview')
class AnalyticsOverview(Resource):
    @analytics_ns.doc('get_analytics_overview')
    def get(self):
        """Get analytics overview and key metrics"""
        try:
            date_range = request.args.get('date_range', '30')
            
            overview_data = {
                'key_metrics': {
                    'total_revenue': random.randint(50000, 200000),
                    'total_leads': random.randint(500, 2000),
                    'conversion_rate': round(random.uniform(2.5, 8.5), 2),
                    'customer_acquisition_cost': random.randint(50, 300),
                    'lifetime_value': random.randint(500, 3000),
                    'return_on_investment': round(random.uniform(150, 450), 1)
                },
                'traffic_overview': {
                    'total_sessions': random.randint(10000, 50000),
                    'unique_visitors': random.randint(8000, 40000),
                    'page_views': random.randint(25000, 120000),
                    'bounce_rate': round(random.uniform(35, 65), 1),
                    'avg_session_duration': f"{random.randint(2, 8)}:{random.randint(10, 59):02d}"
                },
                'channel_performance': generate_channel_data(),
                'trends': {
                    'revenue_trend': generate_time_series_data(int(date_range), 5000, 0.15),
                    'traffic_trend': generate_time_series_data(int(date_range), 1500, 0.2),
                    'conversion_trend': generate_time_series_data(int(date_range), 50, 0.25)
                },
                'top_insights': [
                    insight for insight in analytics_insights 
                    if insight['priority'] == 'high' and insight['status'] == 'new'
                ][:3],
                'recent_reports': [
                    {
                        'name': report['name'],
                        'last_generated': report['last_generated'],
                        'report_type': report['report_type']
                    }
                    for report in custom_reports 
                    if report['last_generated']
                ][:5]
            }
            
            return {
                'success': True,
                'overview': overview_data,
                'date_range': date_range,
                'last_updated': datetime.now().isoformat() + 'Z'
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@analytics_ns.route('/export')
class DataExport(Resource):
    @analytics_ns.doc('export_analytics_data')
    def post(self):
        """Export analytics data"""
        try:
            data = request.get_json()
            
            export_config = {
                'export_id': f"export_{uuid.uuid4().hex[:8]}",
                'data_sources': data.get('data_sources', []),
                'date_range': data.get('date_range', {}),
                'format': data.get('format', 'csv'),
                'filters': data.get('filters', {}),
                'created_at': datetime.now().isoformat() + 'Z',
                'status': 'processing',
                'download_url': None,
                'expires_at': (datetime.now() + timedelta(days=3)).isoformat() + 'Z'
            }
            
            # Simulate export processing
            export_config['status'] = 'completed'
            export_config['download_url'] = f'/api/analytics/exports/{export_config["export_id"]}/download'
            export_config['file_size'] = f"{random.randint(100, 5000)} KB"
            
            return {
                'success': True,
                'message': 'Data export completed successfully',
                'export': export_config
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

# Register routes with Flask app
def register_analytics_reporting_routes(app):
    """Register analytics and reporting routes with the Flask app"""
    from swagger_config import api
    # Add the namespace to the API instance
    api.add_namespace(analytics_ns)
    app.register_blueprint(analytics_reporting_bp, url_prefix='/api')