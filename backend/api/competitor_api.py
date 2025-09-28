from flask import request, jsonify
from flask_restx import Resource, fields
from swagger_config import api, competitor_ns
from services.competitor_service import CompetitorService
from database_adapter import get_database
import json
import random

# Initialize services
competitor_service = CompetitorService()
db = get_database()

# Define request/response models
competitor_analysis_request = api.model('CompetitorAnalysisRequest', {
    'domain': fields.String(required=True, description='The domain to analyze', example='example.com')
})

competitor_analysis_response = api.model('CompetitorAnalysisResponse', {
    'domain': fields.String(description='The analyzed domain'),
    'organic_traffic': fields.Integer(description='Estimated organic traffic'),
    'organic_keywords': fields.Integer(description='Number of organic keywords'),
    'backlinks': fields.Integer(description='Number of backlinks'),
    'domain_rating': fields.Float(description='Domain rating score'),
    'top_keywords': fields.List(fields.String, description='Top performing keywords')
})

competitor_list_response = api.model('CompetitorListResponse', {
    'competitors': fields.List(fields.Raw, description='List of analyzed competitors')
})

@competitor_ns.route('/analyze')
class CompetitorAnalysis(Resource):
    @api.doc('competitor_analysis')
    @api.expect(competitor_analysis_request)
    @api.marshal_with(competitor_analysis_response)
    @api.response(200, 'Success')
    @api.response(400, 'Bad Request')
    @api.response(500, 'Internal Server Error')
    def post(self):
        """Analyze competitor domain and get SEO metrics"""
        try:
            data = request.get_json()
            if not data or 'domain' not in data:
                return {'error': 'Domain parameter is required'}, 400
            
            domain = data['domain']
            
            # Check if competitor already exists
            existing_competitor = db.get_competitor(domain)
            if existing_competitor:
                return {
                    'domain': existing_competitor[1],
                    'organic_traffic': existing_competitor[2],
                    'organic_keywords': existing_competitor[3],
                    'backlinks': existing_competitor[4],
                    'domain_rating': existing_competitor[5],
                    'top_keywords': json.loads(existing_competitor[6]) if existing_competitor[6] else []
                }
            
            # Generate mock competitor analysis data
            competitor_data = {
                'domain': domain,
                'organic_traffic': random.randint(1000, 100000),
                'organic_keywords': random.randint(500, 50000),
                'backlinks': random.randint(100, 10000),
                'domain_rating': round(random.uniform(20.0, 90.0), 1),
                'top_keywords': [
                    f"{domain.split('.')[0]} reviews",
                    f"best {domain.split('.')[0]}",
                    f"{domain.split('.')[0]} pricing",
                    f"{domain.split('.')[0]} alternatives",
                    f"how to use {domain.split('.')[0]}"
                ]
            }
            
            # Store in database
            db.insert_competitor(
                domain=competitor_data['domain'],
                organic_traffic=competitor_data['organic_traffic'],
                organic_keywords=competitor_data['organic_keywords'],
                backlinks=competitor_data['backlinks'],
                domain_rating=competitor_data['domain_rating'],
                top_keywords=json.dumps(competitor_data['top_keywords'])
            )
            
            return competitor_data
            
        except Exception as e:
            return {'error': str(e)}, 500

@competitor_ns.route('/list')
class CompetitorList(Resource):
    @api.doc('competitor_list')
    @api.marshal_with(competitor_list_response)
    @api.response(200, 'Success')
    @api.response(500, 'Internal Server Error')
    def get(self):
        """Get list of all analyzed competitors"""
        try:
            competitors = db.get_competitors()
            competitor_list = []
            
            for competitor in competitors:
                competitor_data = {
                    'id': competitor[0],
                    'domain': competitor[1],
                    'organic_traffic': competitor[2],
                    'organic_keywords': competitor[3],
                    'backlinks': competitor[4],
                    'domain_rating': competitor[5],
                    'top_keywords': json.loads(competitor[6]) if competitor[6] else [],
                    'created_at': competitor[7],
                    'updated_at': competitor[8] if len(competitor) > 8 else None
                }
                competitor_list.append(competitor_data)
            
            return {'competitors': competitor_list}
            
        except Exception as e:
            return {'error': str(e)}, 500