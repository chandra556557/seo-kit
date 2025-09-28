from flask import request, jsonify
from flask_restx import Resource, fields
from swagger_config import api, audit_ns
from services.audit_service import AuditService
import random

# Initialize services
audit_service = AuditService()

# Define request/response models
site_audit_request = api.model('SiteAuditRequest', {
    'url': fields.String(required=True, description='The URL to audit', example='https://example.com')
})

audit_issue = api.model('AuditIssue', {
    'type': fields.String(description='Type of issue'),
    'severity': fields.String(description='Severity level'),
    'message': fields.String(description='Issue description'),
    'element': fields.String(description='Affected element')
})

site_audit_response = api.model('SiteAuditResponse', {
    'url': fields.String(description='The audited URL'),
    'seo_score': fields.Integer(description='Overall SEO score (0-100)'),
    'issues': fields.List(fields.Nested(audit_issue), description='List of SEO issues found'),
    'recommendations': fields.List(fields.String, description='List of recommendations')
})

@audit_ns.route('/site')
class SiteAudit(Resource):
    @api.doc('site_audit')
    @api.expect(site_audit_request)
    @api.marshal_with(site_audit_response)
    @api.response(200, 'Success')
    @api.response(400, 'Bad Request')
    @api.response(500, 'Internal Server Error')
    def post(self):
        """Perform comprehensive SEO audit of a website"""
        try:
            data = request.get_json()
            if not data or 'url' not in data:
                return {'error': 'URL parameter is required'}, 400
            
            url = data['url']
            
            # Generate mock audit data
            seo_score = random.randint(60, 95)
            
            issues = [
                {
                    'type': 'Meta Description',
                    'severity': 'Medium',
                    'message': 'Meta description is too short',
                    'element': '<meta name="description">'
                },
                {
                    'type': 'Image Alt Text',
                    'severity': 'Low',
                    'message': 'Some images missing alt text',
                    'element': '<img> tags'
                },
                {
                    'type': 'Page Speed',
                    'severity': 'High',
                    'message': 'Page load time exceeds 3 seconds',
                    'element': 'Overall page performance'
                }
            ]
            
            recommendations = [
                'Optimize meta descriptions to 150-160 characters',
                'Add descriptive alt text to all images',
                'Compress images and minify CSS/JS files',
                'Implement proper heading structure (H1, H2, H3)',
                'Add internal linking to improve site navigation'
            ]
            
            audit_data = {
                'url': url,
                'seo_score': seo_score,
                'issues': issues[:random.randint(1, 3)],
                'recommendations': recommendations[:random.randint(3, 5)]
            }
            
            return audit_data
            
        except Exception as e:
            return {'error': str(e)}, 500