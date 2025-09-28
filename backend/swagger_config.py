from flask import Blueprint
from flask_restx import Api, fields

# Create blueprint for API documentation with different prefix to avoid conflicts
api_bp = Blueprint('swagger_api', __name__, url_prefix='/swagger')

# Initialize Flask-RESTX API with explicit static folder configuration
api = Api(
    api_bp,
    version='1.0',
    title='SEO Analytics API',
    description='Comprehensive SEO Analytics and Research API',
    doc='/docs/',
    validate=True
)

# Define namespaces for organizing endpoints
keyword_ns = api.namespace('keywords', description='Keyword research and analysis operations')
competitor_ns = api.namespace('competitors', description='Competitor analysis operations')
audit_ns = api.namespace('audit', description='Site audit and SEO analysis operations')
social_media_ns = api.namespace('social-media', description='Social media management and analytics operations')
marketing_automation_ns = api.namespace('marketing-automation', description='Marketing automation and workflow operations')
paid_advertising_ns = api.namespace('paid-advertising', description='Paid advertising campaign management operations')
content_marketing_ns = api.namespace('content-marketing', description='Content marketing and publishing operations')
email_marketing_ns = api.namespace('email-marketing', description='Email marketing campaign operations')
lead_generation_ns = api.namespace('lead-generation', description='Lead generation and nurturing operations')
analytics_reporting_ns = api.namespace('analytics-reporting', description='Analytics and reporting operations')
integration_management_ns = api.namespace('integration-management', description='Third-party integration management operations')

# Common response models
error_model = api.model('Error', {
    'error': fields.String(required=True, description='Error message')
})

success_model = api.model('Success', {
    'message': fields.String(required=True, description='Success message')
})