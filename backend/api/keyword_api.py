from flask import request, jsonify
from flask_restx import Resource, fields
from swagger_config import api, keyword_ns
from services.keyword_service import KeywordService
from database_adapter import get_database
import json
import random

# Initialize services
keyword_service = KeywordService()
db = get_database()

# Define request/response models
keyword_research_request = api.model('KeywordResearchRequest', {
    'query': fields.String(required=True, description='The keyword to research', example='digital marketing')
})

keyword_research_response = api.model('KeywordResearchResponse', {
    'keyword': fields.String(description='The researched keyword'),
    'cpc': fields.Float(description='Cost per click'),
    'difficulty': fields.Integer(description='Keyword difficulty score'),
    'related_keywords': fields.List(fields.String, description='List of related keywords')
})

keyword_list_response = api.model('KeywordListResponse', {
    'keywords': fields.List(fields.Raw, description='List of keywords with their data')
})

@keyword_ns.route('/research')
class KeywordResearch(Resource):
    @api.doc('keyword_research')
    @api.expect(keyword_research_request)
    @api.marshal_with(keyword_research_response)
    @api.response(200, 'Success')
    @api.response(400, 'Bad Request')
    @api.response(500, 'Internal Server Error')
    def post(self):
        """Research keywords and get SEO metrics"""
        try:
            data = request.get_json()
            if not data or 'query' not in data:
                return {'error': 'Query parameter is required'}, 400
            
            query = data['query']
            
            # Generate mock keyword research data
            keyword_data = {
                'keyword': query,
                'cpc': round(random.uniform(0.5, 5.0), 2),
                'difficulty': random.randint(20, 80),
                'related_keywords': [
                    f"{query} tips",
                    f"{query} guide",
                    f"best {query}",
                    f"{query} strategy",
                    f"how to {query}"
                ]
            }
            
            # Store in database
            db.insert_keyword(
                keyword=keyword_data['keyword'],
                cpc=keyword_data['cpc'],
                difficulty=keyword_data['difficulty'],
                related_keywords=json.dumps(keyword_data['related_keywords'])
            )
            
            return keyword_data
            
        except Exception as e:
            return {'error': str(e)}, 500

@keyword_ns.route('/list')
class KeywordList(Resource):
    @api.doc('keyword_list')
    @api.marshal_with(keyword_list_response)
    @api.response(200, 'Success')
    @api.response(500, 'Internal Server Error')
    def get(self):
        """Get list of all researched keywords"""
        try:
            keywords = db.get_keywords()
            keyword_list = []
            
            for keyword in keywords:
                keyword_data = {
                    'id': keyword[0],
                    'keyword': keyword[1],
                    'cpc': keyword[2],
                    'difficulty': keyword[3],
                    'related_keywords': json.loads(keyword[4]) if keyword[4] else [],
                    'created_at': keyword[5],
                    'updated_at': keyword[6] if len(keyword) > 6 else None
                }
                keyword_list.append(keyword_data)
            
            return {'keywords': keyword_list}
            
        except Exception as e:
            return {'error': str(e)}, 500