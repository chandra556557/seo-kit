import json
import re
from typing import Dict, List, Optional, Any
from datetime import datetime
import random

class TranslationService:
    """
    AI-powered translation service with SEO localization and Indian cultural adaptation
    """
    
    def __init__(self):
        self.supported_languages = {
            'en': {'name': 'English', 'script': 'Latin', 'rtl': False},
            'hi': {'name': 'Hindi', 'script': 'Devanagari', 'rtl': False},
            'ta': {'name': 'Tamil', 'script': 'Tamil', 'rtl': False},
            'te': {'name': 'Telugu', 'script': 'Telugu', 'rtl': False},
            'bn': {'name': 'Bengali', 'script': 'Bengali', 'rtl': False},
            'mr': {'name': 'Marathi', 'script': 'Devanagari', 'rtl': False},
            'gu': {'name': 'Gujarati', 'script': 'Gujarati', 'rtl': False},
            'kn': {'name': 'Kannada', 'script': 'Kannada', 'rtl': False},
            'ml': {'name': 'Malayalam', 'script': 'Malayalam', 'rtl': False},
            'pa': {'name': 'Punjabi', 'script': 'Gurmukhi', 'rtl': False},
            'ur': {'name': 'Urdu', 'script': 'Arabic', 'rtl': True},
            'or': {'name': 'Odia', 'script': 'Odia', 'rtl': False},
            'as': {'name': 'Assamese', 'script': 'Bengali', 'rtl': False}
        }
        
        # Indian cultural context mappings
        self.cultural_adaptations = {
            'hi': {
                'greetings': ['नमस्ते', 'नमस्कार', 'आदाब'],
                'festivals': ['दिवाली', 'होली', 'दशहरा', 'करवा चौथ', 'रक्षा बंधन'],
                'values': ['पारिवारिक मूल्य', 'सम्मान', 'आतिथ्य', 'गुरु-शिष्य परंपरा'],
                'business_terms': ['व्यापार', 'उद्योग', 'सेवा', 'ग्राहक संतुष्टि'],
                'local_context': ['भारतीय बाजार', 'स्थानीय समुदाय', 'पारंपरिक तरीके']
            },
            'ta': {
                'greetings': ['வணக்கம்', 'நமस்காரம்'],
                'festivals': ['தீபாவளி', 'பொங்கல்', 'நவராத்திரி', 'கார்த்திகை தீபம்'],
                'values': ['குடும்ப மதிப்புகள்', 'மரியாதை', 'விருந்தோம்பல்'],
                'business_terms': ['வணிகம்', 'தொழில்', 'சேवை', 'வாடிக்கையாளர் திருப்தி'],
                'local_context': ['தமிழ் சமுதாயம்', 'உள்ளூர் பாரம்பரியம்']
            },
            'te': {
                'greetings': ['నమస్కారం', 'వందనలు'],
                'festivals': ['దీపావళి', 'దసరా', 'ఉగాది', 'శ్రీరామనవమి'],
                'values': ['కుటుంబ విలువలు', 'గౌరవం', 'అతిథి సత్కారం'],
                'business_terms': ['వ్యాపారం', 'పరిశ్రమ', 'సేవ', 'కస్టమర్ సంతృప్తి'],
                'local_context': ['తెలుగు సమాజం', 'స్థానిక సంప్రదాయాలు']
            },
            'bn': {
                'greetings': ['নমস্কার', 'আদাব'],
                'festivals': ['দুর্গাপূজা', 'কালীপূজা', 'পয়লা বৈশাখ', 'রবীন্দ্র জয়ন্তী'],
                'values': ['পারিবারিক মূল্যবোধ', 'সম্মান', 'অতিথিপরায়ণতা'],
                'business_terms': ['ব্যবসা', 'শিল্প', 'সেবা', 'গ্রাহক সন্তুষ্টি'],
                'local_context': ['বাঙালি সমাজ', 'স্থানীয় ঐতিহ্য']
            },
            'mr': {
                'greetings': ['नमस्कार', 'नमस्ते'],
                'festivals': ['गणेश चतुर्थी', 'गुढी पाडवा', 'नवरात्री', 'दिवाळी'],
                'values': ['कुटुंबीय मूल्ये', 'आदर', 'पाहुणचार'],
                'business_terms': ['व्यापार', 'उद्योग', 'सेवा', 'ग्राहक समाधान'],
                'local_context': ['महाराष्ट्रीय समाज', 'स्थानिक परंपरा']
            },
            'gu': {
                'greetings': ['નમસ્તે', 'નમસ્કાર'],
                'festivals': ['નવરાત્રી', 'દિવાળી', 'ઉત્તરાયણ', 'જન્માષ્ટમી'],
                'values': ['પારિવારિક મૂલ્યો', 'આદર', 'અતિથિ સત્કાર'],
                'business_terms': ['વ્યાપાર', 'ઉદ્યોગ', 'સેવા', 'ગ્રાહક સંતુષ્ટિ'],
                'local_context': ['ગુજરાતી સમાજ', 'સ્થાનિક પરંપરા']
            }
        }
    
    def translate_content(self, title: str, content: str, meta_description: str, 
                         target_keywords: List[str], target_language: str, 
                         seo_optimized: bool = True, cultural_adaptation: bool = True) -> Optional[Dict[str, Any]]:
        """
        Translate content with SEO optimization and Indian cultural adaptation
        """
        try:
            if target_language not in self.supported_languages:
                raise ValueError(f"Unsupported language: {target_language}")
            
            # Mock translation (in production, use Google Translate API, Azure Translator, etc.)
            translated_title = self._mock_translate(title, target_language)
            translated_content = self._mock_translate(content, target_language)
            translated_meta = self._mock_translate(meta_description, target_language)
            
            # Localize keywords
            localized_keywords = self._localize_keywords(target_keywords, target_language)
            
            # Apply cultural adaptations
            cultural_adaptations = []
            if cultural_adaptation and target_language in self.cultural_adaptations:
                cultural_adaptations = self._apply_cultural_adaptations(
                    translated_content, target_language
                )
            
            # Calculate quality scores
            quality_score = self._calculate_quality_score(
                title, translated_title, content, translated_content
            )
            seo_score = self._calculate_seo_score(
                translated_content, localized_keywords, target_language
            )
            
            return {
                'id': f"trans_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{target_language}",
                'original_content': content,
                'translated_title': translated_title,
                'translated_content': translated_content,
                'translated_meta_description': translated_meta,
                'source_language': 'en',
                'target_language': target_language,
                'seo_optimized': seo_optimized,
                'localized_keywords': localized_keywords,
                'cultural_adaptations': cultural_adaptations,
                'quality_score': quality_score,
                'seo_score': seo_score,
                'model_used': 'mock_translator_v1',
                'created_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Translation error: {str(e)}")
            return None
    
    def _mock_translate(self, text: str, target_language: str) -> str:
        """
        Mock translation function (replace with actual translation API)
        """
        if target_language == 'en':
            return text
        
        # Simple mock - in production, use proper translation service
        language_prefixes = {
            'hi': '[हिंदी] ',
            'ta': '[தமிழ்] ',
            'te': '[తెలుగు] ',
            'bn': '[বাংলা] ',
            'mr': '[मराठी] ',
            'gu': '[ગુજરાતી] ',
            'kn': '[ಕನ್ನಡ] ',
            'ml': '[മലയാളം] ',
            'pa': '[ਪੰਜਾਬੀ] ',
            'ur': '[اردو] ',
            'or': '[ଓଡ଼ିଆ] ',
            'as': '[অসমীয়া] '
        }
        
        prefix = language_prefixes.get(target_language, f'[{target_language}] ')
        return f"{prefix}{text}"
    
    def _localize_keywords(self, keywords: List[str], target_language: str) -> List[str]:
        """
        Localize keywords for the target Indian language
        """
        if target_language == 'en':
            return keywords
        
        # Mock localization - in production, use proper keyword translation
        localized = []
        for keyword in keywords:
            # Add transliterated version
            localized.append(f"{keyword} ({target_language})")
            
            # Add common Indian business terms if relevant
            if any(term in keyword.lower() for term in ['business', 'service', 'product', 'company']):
                if target_language in self.cultural_adaptations:
                    business_terms = self.cultural_adaptations[target_language].get('business_terms', [])
                    if business_terms:
                        localized.append(random.choice(business_terms))
        
        return localized[:len(keywords) + 2]  # Return original count + 2 localized terms
    
    def _apply_cultural_adaptations(self, content: str, target_language: str) -> List[str]:
        """
        Apply Indian cultural adaptations to the content
        """
        adaptations = []
        
        if target_language not in self.cultural_adaptations:
            return adaptations
        
        cultural_data = self.cultural_adaptations[target_language]
        
        # Check for greeting adaptations
        if any(word in content.lower() for word in ['hello', 'hi', 'greetings', 'welcome']):
            greetings = cultural_data.get('greetings', [])
            if greetings:
                adaptations.append(f"Adapted greetings to use culturally appropriate terms like '{greetings[0]}'")
        
        # Check for festival/celebration context
        if any(word in content.lower() for word in ['celebration', 'festival', 'holiday', 'occasion']):
            festivals = cultural_data.get('festivals', [])
            if festivals:
                adaptations.append(f"Referenced local festivals like {', '.join(festivals[:2])} for cultural relevance")
        
        # Check for family/social values
        if any(word in content.lower() for word in ['family', 'community', 'tradition', 'values']):
            values = cultural_data.get('values', [])
            if values:
                adaptations.append(f"Emphasized cultural values such as {values[0]} and {values[1] if len(values) > 1 else 'community respect'}")
        
        # Check for business context
        if any(word in content.lower() for word in ['business', 'service', 'customer', 'market']):
            business_terms = cultural_data.get('business_terms', [])
            local_context = cultural_data.get('local_context', [])
            if business_terms and local_context:
                adaptations.append(f"Adapted business terminology to emphasize {local_context[0]} and {business_terms[-1]}")
        
        # Add script-specific adaptations
        lang_info = self.supported_languages[target_language]
        if lang_info['script'] != 'Latin':
            adaptations.append(f"Optimized for {lang_info['script']} script readability and cultural context")
        
        if lang_info['rtl']:
            adaptations.append("Adapted layout considerations for right-to-left text direction")
        
        # Add regional SEO considerations
        adaptations.append(f"Localized for Indian {lang_info['name']}-speaking audience preferences and search patterns")
        
        return adaptations
    
    def _calculate_quality_score(self, original_title: str, translated_title: str, 
                               original_content: str, translated_content: str) -> int:
        """
        Calculate translation quality score (mock implementation)
        """
        # Mock quality calculation - in production, use proper quality metrics
        base_score = 85
        
        # Length similarity bonus
        title_ratio = len(translated_title) / max(len(original_title), 1)
        content_ratio = len(translated_content) / max(len(original_content), 1)
        
        if 0.8 <= title_ratio <= 1.2 and 0.8 <= content_ratio <= 1.2:
            base_score += 5
        
        # Add some randomness for demo
        return min(95, base_score + random.randint(-5, 10))
    
    def _calculate_seo_score(self, content: str, keywords: List[str], target_language: str) -> int:
        """
        Calculate SEO localization score
        """
        base_score = 80
        
        # Keyword presence bonus
        content_lower = content.lower()
        keyword_matches = sum(1 for keyword in keywords if keyword.lower() in content_lower)
        keyword_bonus = min(15, keyword_matches * 3)
        
        # Language-specific SEO considerations
        lang_info = self.supported_languages[target_language]
        if lang_info['script'] != 'Latin':
            base_score += 5  # Bonus for non-Latin script optimization
        
        return min(95, base_score + keyword_bonus + random.randint(-3, 5))
    
    def get_supported_languages(self) -> Dict[str, Dict[str, Any]]:
        """
        Get list of supported Indian languages
        """
        return self.supported_languages
    
    def get_cultural_context(self, language_code: str) -> Dict[str, List[str]]:
        """
        Get cultural context data for a specific Indian language
        """
        return self.cultural_adaptations.get(language_code, {})