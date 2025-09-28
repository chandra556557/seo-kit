from flask import Blueprint, jsonify, request
from services.translation_service import TranslationService

languages_bp = Blueprint('languages', __name__)
translation_service = TranslationService()

@languages_bp.route('/api/languages/supported', methods=['GET'])
def get_supported_languages():
    """Get list of supported Indian languages"""
    try:
        languages = translation_service.get_supported_languages()
        
        # Add market data for each language (mock data for demo)
        enhanced_languages = []
        market_data = {
            'hi': {'speakers': '600M+', 'market_size': 'Very Large', 'seo_difficulty': 'Medium'},
            'ta': {'speakers': '75M+', 'market_size': 'Large', 'seo_difficulty': 'Medium'},
            'te': {'speakers': '95M+', 'market_size': 'Large', 'seo_difficulty': 'Medium'},
            'bn': {'speakers': '300M+', 'market_size': 'Very Large', 'seo_difficulty': 'Medium'},
            'mr': {'speakers': '83M+', 'market_size': 'Large', 'seo_difficulty': 'Medium'},
            'gu': {'speakers': '56M+', 'market_size': 'Medium', 'seo_difficulty': 'Low'},
            'kn': {'speakers': '44M+', 'market_size': 'Medium', 'seo_difficulty': 'Low'},
            'ml': {'speakers': '38M+', 'market_size': 'Medium', 'seo_difficulty': 'Low'},
            'pa': {'speakers': '125M+', 'market_size': 'Large', 'seo_difficulty': 'Medium'},
            'ur': {'speakers': '230M+', 'market_size': 'Very Large', 'seo_difficulty': 'High'},
            'or': {'speakers': '38M+', 'market_size': 'Medium', 'seo_difficulty': 'Low'},
            'as': {'speakers': '15M+', 'market_size': 'Small', 'seo_difficulty': 'Low'},
            'en': {'speakers': '1.5B+', 'market_size': 'Global', 'seo_difficulty': 'High'}
        }
        
        for code, lang_info in languages.items():
            market_info = market_data.get(code, {
                'speakers': 'N/A', 
                'market_size': 'Unknown', 
                'seo_difficulty': 'Medium'
            })
            
            enhanced_languages.append({
                'code': code,
                'name': lang_info['name'],
                'script': lang_info['script'],
                'rtl': lang_info['rtl'],
                'speakers': market_info['speakers'],
                'market_size': market_info['market_size'],
                'seo_difficulty': market_info['seo_difficulty'],
                'flag': '🇮🇳' if code != 'en' else '🇺🇸'
            })
        
        return jsonify({
            'success': True,
            'languages': enhanced_languages,
            'total_languages': len(enhanced_languages)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@languages_bp.route('/api/languages/<language_code>/cultural-context', methods=['GET'])
def get_cultural_context(language_code):
    """Get cultural context data for a specific Indian language"""
    try:
        cultural_data = translation_service.get_cultural_context(language_code)
        
        if not cultural_data:
            return jsonify({'error': 'Language not supported or no cultural data available'}), 404
        
        return jsonify({
            'success': True,
            'language_code': language_code,
            'cultural_context': cultural_data
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@languages_bp.route('/api/languages/market-insights', methods=['GET'])
def get_market_insights():
    """Get market insights for Indian language content"""
    try:
        insights = {
            'top_languages_by_speakers': [
                {'code': 'hi', 'name': 'Hindi', 'speakers': '600M+', 'growth_rate': '2.1%'},
                {'code': 'bn', 'name': 'Bengali', 'speakers': '300M+', 'growth_rate': '1.8%'},
                {'code': 'ur', 'name': 'Urdu', 'speakers': '230M+', 'growth_rate': '2.3%'},
                {'code': 'pa', 'name': 'Punjabi', 'speakers': '125M+', 'growth_rate': '1.9%'},
                {'code': 'te', 'name': 'Telugu', 'speakers': '95M+', 'growth_rate': '1.7%'}
            ],
            'digital_adoption': {
                'hi': {'internet_users': '45%', 'mobile_first': '89%', 'social_media': '67%'},
                'ta': {'internet_users': '52%', 'mobile_first': '91%', 'social_media': '71%'},
                'te': {'internet_users': '48%', 'mobile_first': '88%', 'social_media': '65%'},
                'bn': {'internet_users': '41%', 'mobile_first': '85%', 'social_media': '62%'},
                'mr': {'internet_users': '49%', 'mobile_first': '90%', 'social_media': '68%'}
            },
            'seo_opportunities': {
                'low_competition': ['kn', 'ml', 'or', 'as'],
                'medium_competition': ['hi', 'ta', 'te', 'mr', 'gu'],
                'high_competition': ['en', 'ur'],
                'emerging_markets': ['or', 'as', 'kn', 'ml']
            },
            'content_preferences': {
                'video_content': ['hi', 'ta', 'te'],
                'text_heavy': ['bn', 'ur', 'mr'],
                'visual_storytelling': ['gu', 'pa', 'kn'],
                'audio_content': ['hi', 'pa', 'ur']
            }
        }
        
        return jsonify({
            'success': True,
            'market_insights': insights,
            'last_updated': '2024-01-15'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500