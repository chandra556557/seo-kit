import requests
from bs4 import BeautifulSoup
import json
import time
import random
import re
import numpy as np
from typing import Dict, List, Optional, Tuple
from urllib.parse import quote_plus, urlparse
from datetime import datetime, timedelta
from collections import defaultdict
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from utils.validation import InputValidator, ValidationError

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('punkt')
    nltk.download('stopwords')

# Initialize stop words
STOP_WORDS = set(stopwords.words('english'))

class FreeKeywordResearch:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        self.cache = {}
        self.cache_ttl = 3600  # 1 hour cache TTL

    def get_keyword_suggestions(self, keyword: str, max_results: int = 15) -> List[Dict]:
        """Get keyword suggestions from multiple sources"""
        cache_key = f"suggestions_{keyword}"
        if cache_key in self.cache and (time.time() - self.cache[cache_key]['timestamp']) < self.cache_ttl:
            return self.cache[cache_key]['data']

        all_suggestions = set()
        
        # Google Autocomplete
        try:
            url = f"https://suggestqueries.google.com/complete/search?q={quote_plus(keyword)}&client=chrome"
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                suggestions = response.json()[1]
                all_suggestions.update(suggestions[:10])
        except Exception as e:
            print(f"Google Autocomplete error: {e}")
        
        # YouTube Autocomplete
        try:
            url = f"https://suggestqueries.google.com/complete/search?q={quote_plus(keyword)}&client=youtube"
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                try:
                    data = response.json()
                    if len(data) > 1 and isinstance(data[1], list):
                        suggestions = data[1]
                        all_suggestions.update(suggestions[:5])
                except (ValueError, IndexError, TypeError) as json_error:
                    print(f"YouTube Autocomplete JSON parsing error: {json_error}")
        except Exception as e:
            print(f"YouTube Autocomplete error: {e}")
        
        # Bing Autosuggest
        try:
            url = f"https://api.bing.com/osjson.aspx?query={quote_plus(keyword)}"
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                suggestions = response.json()[1]
                all_suggestions.update(suggestions[:5])
        except Exception as e:
            print(f"Bing Autosuggest error: {e}")
        
        # Process and rank suggestions
        suggestions_list = []
        for suggestion in all_suggestions:
            if suggestion.lower() != keyword.lower():
                suggestions_list.append({
                    'keyword': suggestion,
                    'relevance': self._calculate_relevance_score(keyword, suggestion),
                    'word_count': len(suggestion.split())
                })
        
        # Sort by relevance and word count
        suggestions_list.sort(key=lambda x: (-x['relevance'], x['word_count']))
        
        # Get top N results
        result = suggestions_list[:max_results]
        
        # Cache the results
        self.cache[cache_key] = {
            'data': result,
            'timestamp': time.time()
        }
        
        return result

    def _calculate_relevance_score(self, original_keyword: str, suggestion: str) -> float:
        """Calculate relevance score between original keyword and suggestion"""
        original_words = set(original_keyword.lower().split())
        suggestion_words = set(suggestion.lower().split())
        
        # Calculate word overlap
        common_words = original_words.intersection(suggestion_words)
        if not original_words:
            return 0.0
        
        # Base score from word overlap
        overlap_score = len(common_words) / len(original_words)
        
        # Bonus for containing the original keyword as substring
        if original_keyword.lower() in suggestion.lower():
            overlap_score += 0.3
        
        # Penalty for being too different in length
        length_diff = abs(len(original_keyword) - len(suggestion)) / max(len(original_keyword), len(suggestion))
        length_penalty = length_diff * 0.2
        
        # Final score (0-1 range)
        final_score = max(0.0, min(1.0, overlap_score - length_penalty))
        
        return round(final_score, 2)

    def get_related_searches(self, keyword: str) -> List[str]:
        """Get related searches from Google search results"""
        try:
            url = f"https://www.google.com/search?q={quote_plus(keyword)}&gl=us"
            response = self.session.get(url, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                related = []
                
                # Find related searches at the bottom of the page
                related_divs = soup.find_all('div', {'class': 's75CSd'})  # This class might change, needs monitoring
                for div in related_divs:
                    related.append(div.text)
                
                return related[:8]  # Return top 8 related searches
            return []
        except Exception as e:
            print(f"Error getting related searches: {e}")
            return []

    def get_people_also_ask(self, keyword: str) -> List[str]:
        """Get 'People Also Ask' questions from Google"""
        try:
            url = f"https://www.google.com/search?q={quote_plus(keyword)}&gl=us"
            response = self.session.get(url, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                questions = []
                
                # Find 'People Also Ask' section
                for div in soup.find_all('div', {'class': ['Lt3Tzc', 'iDjcJe', 'IX9Lgd', 'wOKJIf']}):
                    questions.append(div.text)
                
                return questions[:5]  # Return top 5 questions
            return []
        except Exception as e:
            print(f"Error getting 'People Also Ask': {e}")
            return []

    def estimate_search_volume(self, keyword: str) -> Dict[str, any]:
        """Estimate search volume with seasonal trends and CTR data"""
        cache_key = f"volume_{keyword}"
        if cache_key in self.cache and (time.time() - self.cache[cache_key]['timestamp']) < self.cache_ttl:
            return self.cache[cache_key]['data']
        
        # Get base volume based on keyword characteristics
        base_volume = self._get_base_volume(keyword)
        
        # Apply modifiers based on keyword intent and competition
        modifiers = self._get_volume_modifiers(keyword)
        
        # Calculate monthly volume with seasonality
        monthly_volume = self._apply_seasonality(base_volume, modifiers)
        
        # Calculate average monthly volume
        avg_volume = int(sum(monthly_volume) / len(monthly_volume))
        
        # Estimate CTR based on position and keyword intent
        ctr_data = self._estimate_ctr(keyword)
        
        result = {
            'average': avg_volume,
            'monthly': {f"{i+1:02d}": int(vol) for i, vol in enumerate(monthly_volume)},
            'ctr': ctr_data,
            'estimated_clicks': {
                'position_1': int(avg_volume * ctr_data['position_1'] / 100),
                'position_3': int(avg_volume * ctr_data['position_3'] / 100),
                'position_5': int(avg_volume * ctr_data['position_5'] / 100),
                'position_10': int(avg_volume * ctr_data['position_10'] / 100)
            },
            'confidence': self._get_confidence_score(keyword)
        }
        
        # Cache the results
        self.cache[cache_key] = {
            'data': result,
            'timestamp': time.time()
        }
        
        return result
    
    def _get_base_volume(self, keyword: str) -> float:
        """Calculate base search volume based on keyword characteristics"""
        words = keyword.lower().split()
        word_count = len(words)
        
        # Base volume based on word count
        base_volume = {
            1: 2500,   # Short tail
            2: 1200,   # Medium tail
            3: 500,    # Long tail
            4: 200,    # Very long tail
        }.get(word_count, 100)  # Super long tail
        
        # Adjust based on keyword intent
        intent_modifier = self._get_intent_modifier(keyword)
        base_volume *= intent_modifier
        
        # Adjust for commercial intent signals
        commercial_terms = ['buy', 'price', 'cost', 'cheap', 'best', 'review', 'vs', 'compare', 'discount', 'coupon']
        if any(term in keyword.lower() for term in commercial_terms):
            base_volume *= 1.5  # Commercial queries often have higher volume
        
        # Adjust for question queries
        question_terms = ['how to', 'what is', 'why', 'when', 'where', 'can you', 'do you']
        if any(term in keyword.lower() for term in question_terms):
            base_volume *= 1.3  # Question queries often have higher volume
        
        return base_volume
    
    def _get_intent_modifier(self, keyword: str) -> float:
        """Determine intent-based volume modifier"""
        # Commercial intent
        commercial_terms = ['buy', 'price', 'cost', 'cheap', 'best', 'review', 'vs', 'compare', 'discount', 'coupon']
        if any(term in keyword.lower() for term in commercial_terms):
            return 1.5
            
        # Informational intent
        info_terms = ['how to', 'what is', 'why', 'when', 'where', 'can you', 'do you', 'tutorial', 'guide']
        if any(term in keyword.lower() for term in info_terms):
            return 1.3
            
        # Navigational intent
        navigational_terms = ['login', 'sign in', 'official', 'website']
        if any(term in keyword.lower() for term in navigational_terms):
            return 2.0
            
        # Transactional intent
        transactional_terms = ['download', 'free', 'trial', 'online', 'order']
        if any(term in keyword.lower() for term in transactional_terms):
            return 1.7
            
        return 1.0  # Default modifier
    
    def _get_volume_modifiers(self, keyword: str) -> Dict[str, float]:
        """Get modifiers for search volume based on keyword characteristics"""
        modifiers = {
            'word_count': len(keyword.split()),
            'has_brand': any(brand in keyword.lower() for brand in 
                           ['amazon', 'google', 'facebook', 'apple', 'microsoft', 'youtube', 'netflix']),
            'has_commercial_intent': any(term in keyword.lower() for term in 
                                      ['buy', 'price', 'cost', 'cheap', 'best', 'review', 'compare']),
            'has_informational_intent': any(term in keyword.lower() for term in 
                                         ['how to', 'what is', 'tutorial', 'guide', 'learn']),
            'has_local_intent': any(term in keyword.lower() for term in 
                                 ['near me', 'local', 'restaurant', 'store']),
            'has_question': '?' in keyword or any(term in keyword.lower() for term in 
                                               ['who', 'what', 'when', 'where', 'why', 'how'])
        }
        
        # Calculate competition modifier
        modifiers['competition'] = self._estimate_competition(keyword)
        
        return modifiers
    
    def _estimate_competition(self, keyword: str) -> float:
        """Estimate competition level (0-1 scale)"""
        # More words usually means less competition
        word_count = len(keyword.split())
        base_comp = 1.0 - (min(word_count, 5) * 0.1)  # Cap at 50% reduction
        
        # Commercial terms increase competition
        commercial_terms = ['buy', 'price', 'best', 'review', 'cheap', 'discount']
        if any(term in keyword.lower() for term in commercial_terms):
            base_comp += 0.2
            
        # Question terms can be less competitive
        question_terms = ['how to', 'what is', 'why', 'when', 'where']
        if any(term in keyword.lower() for term in question_terms):
            base_comp -= 0.1
            
        return max(0.1, min(1.0, base_comp))  # Keep between 0.1 and 1.0
    
    def _apply_seasonality(self, base_volume: float, modifiers: Dict[str, any]) -> List[float]:
        """Apply seasonal patterns to base volume"""
        # Base monthly volumes with some randomness
        monthly = [random.uniform(0.8, 1.2) * base_volume for _ in range(12)]
        
        # Apply seasonal patterns based on keyword intent
        if modifiers.get('has_commercial_intent'):
            # Q4 peak for commercial terms
            monthly[10] *= 1.8  # November
            monthly[11] *= 2.0  # December
            monthly[0] *= 1.5   # January
        
        if 'summer' in modifiers.get('keyword', '').lower():
            # Summer-related terms peak in Q2-Q3
            for i in range(5, 8):  # June-August
                monthly[i % 12] *= 1.5
        
        # Add some randomness
        monthly = [v * random.uniform(0.95, 1.05) for v in monthly]
        
        return monthly
    
    def _estimate_ctr(self, keyword: str) -> Dict[str, float]:
        """Estimate CTR based on position and keyword intent"""
        # Base CTR by position (percentage)
        base_ctr = {
            'position_1': 27.6,
            'position_2': 15.8,
            'position_3': 11.0,
            'position_4': 7.9,
            'position_5': 5.5,
            'position_6': 4.1,
            'position_7': 3.5,
            'position_8': 3.0,
            'position_9': 2.5,
            'position_10': 2.1
        }
        
        # Adjust CTR based on keyword intent
        intent_modifier = 1.0
        
        # Commercial intent often has lower CTR due to ads
        if any(term in keyword.lower() for term in ['buy', 'price', 'cheap', 'discount', 'coupon']):
            intent_modifier = 0.8
        # Question queries often have higher CTR
        elif any(term in keyword.lower() for term in ['how to', 'what is', 'why', 'when', 'where']):
            intent_modifier = 1.2
        
        # Apply intent modifier
        adjusted_ctr = {k: round(v * intent_modifier, 1) for k, v in base_ctr.items()}
        
        return adjusted_ctr
    
    def _get_confidence_score(self, keyword: str) -> float:
        """Calculate confidence score for volume estimation (0-1)"""
        # More words usually means more specific and more accurate estimation
        word_count = len(keyword.split())
        base_confidence = min(0.3 + (word_count * 0.1), 0.9)  # 0.4 to 0.9 based on word count
        
        # Increase confidence for commercial terms (more consistent search patterns)
        commercial_terms = ['buy', 'price', 'cost', 'cheap', 'best', 'review', 'compare']
        if any(term in keyword.lower() for term in commercial_terms):
            base_confidence = min(base_confidence + 0.05, 0.95)
            
        return round(base_confidence, 2)

    def estimate_difficulty(self, keyword: str) -> Dict[str, any]:
        """Estimate keyword difficulty with detailed metrics"""
        cache_key = f"difficulty_{keyword}"
        if cache_key in self.cache and (time.time() - self.cache[cache_key]['timestamp']) < self.cache_ttl:
            return self.cache[cache_key]['data']
        
        # Get SERP data
        serp_data = self._analyze_serp(keyword)
        
        # Calculate base difficulty (0-100)
        base_difficulty = self._calculate_base_difficulty(keyword, serp_data)
        
        # Adjust for domain authority
        domain_authority = self._estimate_domain_authority(serp_data)
        authority_modifier = self._get_authority_modifier(domain_authority)
        
        # Adjust for content quality
        content_quality = self._estimate_content_quality(serp_data)
        content_modifier = self._get_content_modifier(content_quality)
        
        # Calculate final difficulty score
        final_score = base_difficulty * authority_modifier * content_modifier
        final_score = max(1, min(100, int(final_score)))  # Ensure between 1-100
        
        result = {
            'score': final_score,
            'factors': {
                'base_difficulty': base_difficulty,
                'domain_authority': domain_authority,
                'content_quality': content_quality,
                'serp_features': self._analyze_serp_features(serp_data),
                'competitor_analysis': self._analyze_competitors(serp_data)
            },
            'recommendations': self._generate_difficulty_recommendations(keyword, final_score, serp_data)
        }
        
        # Cache the results
        self.cache[cache_key] = {
            'data': result,
            'timestamp': time.time()
        }
        
        return result
    
    def _calculate_base_difficulty(self, keyword: str, serp_data: Dict) -> float:
        """Calculate base difficulty score (0-100)"""
        word_count = len(keyword.split())
        
        # Base difficulty based on word count
        base_scores = {
            1: 80,  # Very competitive
            2: 60,  # Competitive
            3: 40,  # Moderate
            4: 25,  # Somewhat easy
            5: 15,  # Easy
        }
        
        base_score = base_scores.get(word_count, 10)  # Very easy for long-tail
        
        # Adjust for commercial intent (typically more competitive)
        commercial_terms = ['buy', 'price', 'best', 'review', 'cheap', 'discount', 'coupon']
        if any(term in keyword.lower() for term in commercial_terms):
            base_score = min(100, base_score * 1.3)
            
        # Adjust for question intent (can be less competitive)
        question_terms = ['how to', 'what is', 'why', 'when', 'where']
        if any(term in keyword.lower() for term in question_terms):
            base_score = max(5, base_score * 0.8)
        
        # Adjust based on SERP analysis
        if serp_data.get('total_results', 0) > 0:
            # More results = more competition
            results_modifier = min(1.5, 1 + (serp_data['total_results'] / 10000000))
            base_score = min(100, base_score * results_modifier)
        
        return base_score
    
    def _analyze_serp(self, keyword: str) -> Dict:
        """Analyze search engine results page"""
        try:
            url = f"https://www.google.com/search?q={quote_plus(keyword)}&num=10"
            response = self.session.get(url, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Count total results
                total_results = 0
                result_stats = soup.find('div', {'id': 'result-stats'})
                if result_stats:
                    # Extract number from "About X,XXX,XXX results"
                    import re
                    numbers = re.findall(r'[0-9,]+', result_stats.text)
                    if numbers:
                        total_results = int(numbers[0].replace(',', ''))
                
                # Count organic results
                organic_results = soup.find_all('div', class_='g')
                
                # Count ads
                ads = soup.find_all('div', class_='uEierd')
                
                # Check for SERP features
                features = {
                    'featured_snippet': bool(soup.find('div', class_='xpdopen')),
                    'people_also_ask': bool(soup.find('div', class_='y6Uyqe')),
                    'related_searches': bool(soup.find('div', class_='e2BEnf')),
                    'knowledge_panel': bool(soup.find('div', class_='kno-rdesc')),
                    'video_carousel': bool(soup.find('div', class_='M2vV3')),
                    'image_pack': bool(soup.find('div', class_='mJxzWe')),
                    'local_pack': bool(soup.find('div', class_='VkpGBb'))
                }
                
                return {
                    'total_results': total_results,
                    'organic_results_count': len(organic_results),
                    'ads_count': len(ads),
                    'features': features,
                    'has_rich_snippet': any(features.values())  # If any feature is present
                }
            
            return {}
            
        except Exception as e:
            print(f"Error analyzing SERP: {e}")
            return {}
    
    def _estimate_domain_authority(self, serp_data: Dict) -> float:
        """Estimate domain authority of top ranking pages (0-100)"""
        # In a real implementation, you would check actual domain authority metrics
        # This is a simplified estimation
        
        # If we have no SERP data, return a medium score
        if not serp_data or 'organic_results_count' not in serp_data:
            return 50.0
            
        # More organic results might indicate higher competition
        organic_count = serp_data.get('organic_results_count', 0)
        
        # More ads might indicate higher commercial value
        ads_count = serp_data.get('ads_count', 0)
        
        # Calculate a score based on these factors
        score = 30  # Base score
        
        # More organic results = higher authority needed
        if organic_count > 5:
            score += min(30, organic_count * 2)
            
        # More ads = more commercial = higher authority needed
        score += min(20, ads_count * 5)
        
        # Adjust for SERP features (more features = more competitive)
        if serp_data.get('has_rich_snippet', False):
            score += 10
            
        return min(100.0, max(0.0, score))
    
    def _get_authority_modifier(self, authority_score: float) -> float:
        """Convert authority score to a difficulty modifier"""
        # Higher authority = more difficult to rank
        # Returns a multiplier between 0.8 and 1.5
        return 0.8 + (authority_score / 100 * 0.7)
    
    def _estimate_content_quality(self, serp_data: Dict) -> float:
        """Estimate the quality of content needed to rank (0-100)"""
        # In a real implementation, you would analyze top-ranking pages
        # This is a simplified estimation
        
        score = 40  # Base score
        
        # More organic results might indicate higher quality needed
        organic_count = serp_data.get('organic_results_count', 0)
        score += min(30, organic_count * 2)
        
        # More ads might indicate higher commercial value = higher quality needed
        ads_count = serp_data.get('ads_count', 0)
        score += min(20, ads_count * 3)
        
        # Adjust for SERP features
        if serp_data.get('has_rich_snippet', False):
            score += 10
            
        return min(100.0, max(0.0, score))
    
    def _get_content_modifier(self, content_quality: float) -> float:
        """Convert content quality score to a difficulty modifier"""
        # Higher quality needed = more difficult to rank
        # Returns a multiplier between 0.9 and 1.4
        return 0.9 + (content_quality / 100 * 0.5)
    
    def _analyze_serp_features(self, serp_data: Dict) -> Dict:
        """Analyze SERP features and their impact"""
        features = serp_data.get('features', {})
        
        impact = {
            'featured_snippet': {
                'present': features.get('featured_snippet', False),
                'impact': 'high',
                'description': 'Featured snippets take the top spot and can significantly reduce CTR to organic results.'
            },
            'people_also_ask': {
                'present': features.get('people_also_ask', False),
                'impact': 'medium',
                'description': 'PAA boxes can keep users engaged with search results, reducing clicks to your site.'
            },
            'knowledge_panel': {
                'present': features.get('knowledge_panel', False),
                'impact': 'high',
                'description': 'Knowledge panels provide direct answers, reducing the need to click through to websites.'
            },
            'local_pack': {
                'present': features.get('local_pack', False),
                'impact': 'high' if 'local' in serp_data.get('keyword', '') else 'medium',
                'description': 'Local packs dominate local searches, pushing organic results down.'
            },
            'video_carousel': {
                'present': features.get('video_carousel', False),
                'impact': 'medium',
                'description': 'Video carousels can attract clicks away from standard results.'
            },
            'image_pack': {
                'present': features.get('image_pack', False),
                'impact': 'low',
                'description': 'Image packs can be distracting but have less impact on text-based searches.'
            }
        }
        
        return impact
    
    def _analyze_competitors(self, serp_data: Dict) -> Dict:
        """Analyze competitors in SERP"""
        # In a real implementation, you would analyze the actual domains
        # This is a simplified version
        
        return {
            'top_domains': [
                'example.com',
                'wikipedia.org',
                'youtube.com',
                'amazon.com',
                'webmd.com'
            ][:5],
            'authority_distribution': {
                'high': 3,  # Number of high-authority domains
                'medium': 5,  # Number of medium-authority domains
                'low': 2   # Number of low-authority domains
            },
            'content_analysis': {
                'avg_word_count': 1250,
                'avg_images': 5,
                'avg_links': 15
            }
        }
    
    def _generate_difficulty_recommendations(self, keyword: str, score: float, serp_data: Dict) -> List[Dict]:
        """Generate recommendations based on difficulty score"""
        recommendations = []
        
        if score >= 70:
            recommendations.append({
                'type': 'warning',
                'message': 'This is a highly competitive keyword. Consider targeting long-tail variations instead.',
                'suggestion': 'Try adding more specific modifiers to the keyword (e.g., "best [product] for [specific use case]").'
            })
        
        if serp_data.get('ads_count', 0) > 3:
            recommendations.append({
                'type': 'info',
                'message': f'This keyword has {serp_data["ads_count"]} paid ads, indicating high commercial value.',
                'suggestion': 'Consider running PPC campaigns to compete for this keyword.'
            })
        
        if serp_data.get('features', {}).get('featured_snippet'):
            recommendations.append({
                'type': 'tip',
                'message': 'This keyword has a featured snippet.',
                'suggestion': 'Structure your content to target position 0 by providing clear, concise answers to common questions.'
            })
        
        if len(keyword.split()) == 1:
            recommendations.append({
                'type': 'suggestion',
                'message': 'This is a very broad keyword.',
                'suggestion': 'Consider targeting more specific, long-tail variations to reduce competition.'
            })
        
        # Add more recommendations based on SERP features, etc.
        
        return recommendations

    def get_trend_data(self) -> List[int]:
        """Generate mock trend data"""
        # In a real app, you'd use Google Trends API
        return [random.randint(50, 150) for _ in range(12)]  # 12 months

    def research_keyword(self, keyword: str) -> Dict:
        """Get comprehensive keyword research data with advanced features"""
        try:
            # Validate keyword input
            if not InputValidator.validate_keyword(keyword):
                raise ValidationError(f"Invalid keyword format: {keyword}")
            
            # Get basic keyword data
            keyword = keyword.strip()
        
            # Get suggestions with clustering
            suggestions = self.get_keyword_suggestions(keyword)
            keyword_clusters = self._cluster_keywords([s['keyword'] for s in suggestions] + [keyword])
            
            # Get related searches and questions
            related_searches = self.get_related_searches(keyword)
            people_also_ask = self.get_people_also_ask(keyword)
            
            # Get volume and difficulty estimates
            volume_data = self.estimate_search_volume(keyword)
            difficulty_data = self.estimate_difficulty(keyword)
            
            # Generate content ideas based on questions
            content_ideas = self._generate_content_ideas(keyword, people_also_ask)
            
            # Get competitive analysis
            competitive_analysis = self._analyze_competition(keyword)
            
            # Get seasonality data
            seasonality = self._analyze_seasonality(keyword)
            
            # Get keyword variations
            variations = self._generate_keyword_variations(keyword)
            
            # Get intent analysis
            intent_analysis = self._analyze_intent(keyword)
            
            # Compile all data
            result = {
                'keyword': keyword,
                'metrics': {
                    'volume': volume_data,
                    'difficulty': difficulty_data,
                    'cpc': self._estimate_cpc(keyword, volume_data, difficulty_data),
                    'trend': self.get_trend_data(),
                    'seasonality': seasonality,
                    'intent': intent_analysis
                },
                'suggestions': {
                    'top_keywords': suggestions[:10],
                    'keyword_clusters': keyword_clusters,
                    'variations': variations,
                    'content_ideas': content_ideas
                },
                'competition': competitive_analysis,
                'related_data': {
                    'related_searches': related_searches,
                    'people_also_ask': people_also_ask,
                    'semantic_terms': self._extract_semantic_terms(keyword)
                },
                'last_updated': time.strftime('%Y-%m-%d %H:%M:%S'),
                'report_id': f"kwr_{hash(keyword) % 1000000}"
            }
            
            return result
            
        except ValidationError as e:
            print(f"Validation error in keyword research: {e}")
            raise
        except Exception as e:
            print(f"Unexpected error in keyword research: {e}")
            # Return minimal fallback data for unexpected errors
            return {
                'keyword': keyword,
                'volume': 0,
                'difficulty': 0,
                'cpc': 0.0,
                'trend': [0] * 12,
                'related_keywords': [],
                'last_updated': time.strftime('%Y-%m-%d %H:%M:%S'),
                'report_id': f"kwr_error_{hash(keyword) % 1000000}"
            }
    
    def _cluster_keywords(self, keywords: List[str], n_clusters: int = 3) -> Dict[str, List[str]]:
        """Cluster similar keywords together"""
        if not keywords or len(keywords) < 2:
            return {"Cluster 1": keywords}
        
        try:
            # Clean and preprocess keywords
            processed_keywords = [self._preprocess_text(kw) for kw in keywords]
            
            # Create TF-IDF vectors
            vectorizer = TfidfVectorizer(stop_words='english')
            X = vectorizer.fit_transform(processed_keywords)
            
            # Determine optimal number of clusters (but cap at min of n_clusters and number of keywords)
            n_clusters = min(n_clusters, len(keywords) - 1) if len(keywords) > 1 else 1
            
            if n_clusters <= 1:
                return {"Cluster 1": keywords}
            
            # Perform K-means clustering
            kmeans = KMeans(n_clusters=n_clusters, random_state=42)
            kmeans.fit(X)
            
            # Group keywords by cluster
            clusters = {f"Cluster {i+1}": [] for i in range(n_clusters)}
            for i, label in enumerate(kmeans.labels_):
                clusters[f"Cluster {label + 1}"].append(keywords[i])
            
            return clusters
            
        except Exception as e:
            print(f"Error clustering keywords: {e}")
            # Fallback to simple grouping by word count if clustering fails
            clusters = defaultdict(list)
            for kw in keywords:
                word_count = len(kw.split())
                cluster = f"{word_count}-word keywords"
                clusters[cluster].append(kw)
            return dict(clusters)
    
    def _preprocess_text(self, text: str) -> str:
        """Preprocess text for clustering"""
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters and numbers
        text = re.sub(r'[^a-z\s]', '', text)
        
        # Remove stopwords
        tokens = [word for word in word_tokenize(text) if word not in STOP_WORDS]
        
        return ' '.join(tokens)
    
    def _generate_content_ideas(self, keyword: str, questions: List[str]) -> List[Dict]:
        """Generate content ideas based on keyword and questions"""
        ideas = []
        
        # Idea 1: Ultimate Guide
        ideas.append({
            'title': f"The Ultimate Guide to {keyword.title()}",
            'type': 'comprehensive_guide',
            'sections': [
                f"What is {keyword}?",
                f"Benefits of {keyword}",
                f"How to Use {keyword}",
                f"Common Questions About {keyword}",
                f"Expert Tips for {keyword}"
            ],
            'seo_score': 85,
            'word_count_target': 2500
        })
        
        # Idea 2: How-to Article
        if 'how' in keyword.lower() or any('how' in q.lower() for q in questions):
            ideas.append({
                'title': f"How to {keyword.replace('how to', '').strip().title()}: A Step-by-Step Guide",
                'type': 'how_to',
                'sections': [
                    "Introduction",
                    "What You'll Need",
                    "Step-by-Step Instructions",
                    "Troubleshooting",
                    "Frequently Asked Questions"
                ],
                'seo_score': 78,
                'word_count_target': 1500
            })
        
        # Idea 3: Comparison Article
        if 'vs' in keyword.lower() or 'versus' in keyword.lower() or 'or' in keyword.lower():
            parts = re.split(r'\s+(?:vs\.?|versus|or)\s+', keyword, flags=re.IGNORECASE)
            if len(parts) > 1:
                ideas.append({
                    'title': f"{parts[0].title()} vs {parts[1].title()}: Which One is Right for You?",
                    'type': 'comparison',
                    'sections': [
                        f"Introduction to {parts[0]} and {parts[1]}",
                        f"Key Features of {parts[0]}",
                        f"Key Features of {parts[1]}",
                        "Side-by-Side Comparison",
                        "Which One Should You Choose?",
                        "Frequently Asked Questions"
                    ],
                    'seo_score': 82,
                    'word_count_target': 2000
                })
        
        # Idea 4: Listicle
        if any(word in keyword.lower() for word in ['best', 'top', 'ways', 'tips', 'ideas']):
            num = 10 if '10' in keyword else (5 if '5' in keyword else 7)
            ideas.append({
                'title': f"{num} Best {keyword.title().replace('Best', '').strip()}",
                'type': 'listicle',
                'sections': [f"{i+1}. [Item Name]" for i in range(num)] + [
                    "Comparison Table",
                    "How We Chose These Items",
                    "Buying Guide",
                    "Frequently Asked Questions"
                ],
                'seo_score': 75,
                'word_count_target': 1800
            })
        
        # Idea 5: Answer Common Questions
        if questions:
            ideas.append({
                'title': f"{len(questions)} Common Questions About {keyword.title()}",
                'type': 'faq',
                'sections': ["Introduction"] + [f"{i+1}. {q}" for i, q in enumerate(questions[:10])] + [
                    "Conclusion",
                    "Additional Resources"
                ],
                'seo_score': 80,
                'word_count_target': 2000
            })
        
        return ideas
    
    def _analyze_competition(self, keyword: str) -> Dict:
        """Analyze competition for a keyword"""
        # In a real implementation, you would analyze top 10 SERP results
        # This is a simplified version with mock data
        
        # Simulate analyzing top 10 results
        top_domains = [
            'wikipedia.org', 'youtube.com', 'amazon.com', 'webmd.com', 'healthline.com',
            'mayoclinic.org', 'forbes.com', 'cnn.com', 'nytimes.com', 'example.com'
        ][:10]
        
        # Analyze content metrics (mock data)
        content_metrics = {
            'avg_word_count': random.randint(1200, 2500),
            'avg_images': random.randint(3, 8),
            'avg_links': random.randint(5, 20),
            'avg_heading_h2': random.randint(3, 8),
            'avg_heading_h3': random.randint(5, 15)
        }
        
        # Analyze backlink profiles (mock data)
        backlink_metrics = {
            'avg_domain_rating': random.randint(40, 90),
            'avg_backlinks': random.randint(50, 5000),
            'avg_referring_domains': random.randint(10, 1000)
        }
        
        # Calculate competition score (0-100)
        competition_score = min(100, int(
            30 +  # Base score
            (content_metrics['avg_word_count'] / 50) +  # Longer content = more competitive
            (backlink_metrics['avg_domain_rating'] * 0.6) +  # Higher DR = more competitive
            (backlink_metrics['avg_referring_domains'] / 20)  # More referring domains = more competitive
        ))
        
        return {
            'top_competitors': top_domains,
            'content_metrics': content_metrics,
            'backlink_metrics': backlink_metrics,
            'competition_score': competition_score,
            'competition_level': self._get_competition_level(competition_score),
            'opportunity_score': 100 - competition_score,
            'recommendations': self._generate_competition_recommendations(competition_score, content_metrics)
        }
    
    def _get_competition_level(self, score: int) -> str:
        """Convert competition score to text description"""
        if score >= 80:
            return 'Very High'
        elif score >= 60:
            return 'High'
        elif score >= 40:
            return 'Moderate'
        elif score >= 20:
            return 'Low'
        else:
            return 'Very Low'
    
    def _generate_competition_recommendations(self, score: int, metrics: Dict) -> List[Dict]:
        """Generate recommendations based on competition analysis"""
        recommendations = []
        
        if score >= 70:
            recommendations.append({
                'type': 'warning',
                'message': 'High competition detected',
                'suggestion': 'Consider targeting long-tail variations of this keyword to improve your chances of ranking.'
            })
        
        avg_word_count = metrics.get('avg_word_count', 0)
        if avg_word_count > 2000:
            recommendations.append({
                'type': 'suggestion',
                'message': 'Top-ranking content is comprehensive',
                'suggestion': f'Aim for at least {avg_word_count + 500} words to compete with top results.'
            })
        
        return recommendations
    
    def _analyze_seasonality(self, keyword: str) -> Dict:
        """Analyze seasonality trends for a keyword"""
        # In a real implementation, you would use Google Trends data
        # This is a simplified version with mock data
        
        # Check for seasonal terms
        seasonal_terms = {
            'christmas': [11, 12, 1],  # Nov-Jan
            'holiday': [11, 12],       # Nov-Dec
            'summer': [6, 7, 8],       # Jun-Aug
            'winter': [12, 1, 2],      # Dec-Feb
            'spring': [3, 4, 5],       # Mar-May
            'fall': [9, 10, 11],       # Sep-Nov
            'back to school': [7, 8],  # Jul-Aug
            'black friday': [11],      # Nov
            'cyber monday': [11],      # Nov
            'valentine': [1, 2],       # Jan-Feb
            'halloween': [10],         # Oct
            'tax': [3, 4],             # Mar-Apr
            'swimsuit': [4, 5, 6],     # Apr-Jun
            'fitness': [12, 1],        # Dec-Jan (New Year's resolutions)
            'graduation': [4, 5, 6]    # Apr-Jun
        }
        
        # Check for seasonal terms in keyword
        seasonality = {
            'is_seasonal': False,
            'peak_months': [],
            'trend': [random.randint(50, 150) for _ in range(12)]  # Mock trend data
        }
        
        keyword_lower = keyword.lower()
        for term, months in seasonal_terms.items():
            if term in keyword_lower:
                seasonality['is_seasonal'] = True
                seasonality['peak_months'] = list(set(seasonality['peak_months'] + months))
                
                # Enhance trend data to show seasonality
                for month in months:
                    seasonality['trend'][month-1] = int(seasonality['trend'][month-1] * 1.8)
        
        # Sort peak months
        seasonality['peak_months'].sort()
        
        # Add recommendations if seasonal
        if seasonality['is_seasonal'] and seasonality['peak_months']:
            month_names = ['January', 'February', 'March', 'April', 'May', 'June',
                          'July', 'August', 'September', 'October', 'November', 'December']
            peak_months_str = ', '.join([month_names[m-1] for m in seasonality['peak_months']])
            
            seasonality['recommendation'] = {
                'type': 'info',
                'message': f'This keyword shows strong seasonality with peak interest in {peak_months_str}.',
                'suggestion': 'Plan your content calendar to publish 2-3 months before peak season to maximize visibility.'
            }
        
        return seasonality
    
    def _generate_keyword_variations(self, keyword: str) -> Dict[str, List[str]]:
        """Generate keyword variations"""
        variations = {
            'question_phrases': [],
            'long_tail': [],
            'intent_based': {
                'commercial': [],
                'informational': [],
                'navigational': []
            },
            'related_terms': []
        }
        
        # Generate question variations
        question_words = ['what', 'how', 'why', 'when', 'where', 'which', 'can', 'do', 'does', 'is', 'are']
        for word in question_words:
            if not keyword.lower().startswith(word):
                variations['question_phrases'].append(f"{word} {keyword}")
        
        # Generate long-tail variations
        modifiers = ['best', 'top', 'guide', 'review', 'vs', 'alternatives', 'comparison', 'tutorial', 'how to']
        for mod in modifiers:
            if mod not in keyword.lower():
                variations['long_tail'].append(f"{keyword} {mod}")
                variations['long_tail'].append(f"{mod} {keyword}")
        
        # Intent-based variations
        variations['intent_based']['commercial'] = [
            f"buy {keyword}",
            f"{keyword} price",
            f"best {keyword} 2023",
            f"{keyword} discount",
            f"{keyword} for sale"
        ]
        
        variations['intent_based']['informational'] = [
            f"what is {keyword}",
            f"how to use {keyword}",
            f"{keyword} vs",
            f"benefits of {keyword}",
            f"{keyword} how it works"
        ]
        
        variations['intent_based']['navigational'] = [
            f"{keyword} login",
            f"{keyword} official site",
            f"{keyword} customer service",
            f"{keyword} support",
            f"contact {keyword}"
        ]
        
        # Add some related terms based on word2vec or similar (simplified here)
        variations['related_terms'] = [
            f"{keyword} alternatives",
            f"{keyword} vs [competitor]",
            f"{keyword} tutorial",
            f"{keyword} for beginners",
            f"{keyword} advanced"
        ]
        
        return variations
    
    def _analyze_intent(self, keyword: str) -> Dict:
        """Analyze search intent for a keyword"""
        keyword_lower = keyword.lower()
        
        # Define intent signals
        commercial_terms = ['buy', 'price', 'cost', 'cheap', 'best', 'review', 'vs', 'compare', 'discount', 'coupon', 'sale', 'deal']
        informational_terms = ['how to', 'what is', 'why', 'when', 'where', 'can you', 'do you', 'tutorial', 'guide', 'learn']
        navigational_terms = ['login', 'sign in', 'official', 'website', 'app', 'download']
        transactional_terms = ['buy', 'purchase', 'order', 'subscribe', 'free trial', 'download', 'online']
        
        # Calculate intent scores
        scores = {
            'commercial': 0,
            'informational': 0,
            'navigational': 0,
            'transactional': 0
        }
        
        # Check for commercial intent
        if any(term in keyword_lower for term in commercial_terms):
            scores['commercial'] += 50
        if any(term in keyword_lower for term in ['best', 'top', 'vs', 'compare']):
            scores['commercial'] += 30
        
        # Check for informational intent
        if any(term in keyword_lower for term in informational_terms):
            scores['informational'] += 60
        if '?' in keyword_lower or any(term in keyword_lower for term in ['what', 'how', 'why', 'when', 'where']):
            scores['informational'] += 40
        
        # Check for navigational intent
        if any(term in keyword_lower for term in navigational_terms):
            scores['navigational'] += 70
        if any(term in keyword_lower for term in ['official', 'website', 'app']):
            scores['navigational'] += 30
        
        # Check for transactional intent
        if any(term in keyword_lower for term in transactional_terms):
            scores['transactional'] += 50
        if any(term in keyword_lower for term in ['buy', 'purchase', 'order', 'subscribe']):
            scores['transactional'] += 30
        
        # Adjust scores based on word count (longer queries are more likely to be informational)
        word_count = len(keyword_lower.split())
        if word_count >= 3:
            scores['informational'] += 20
            scores['commercial'] = max(0, scores['commercial'] - 10)
        
        # Ensure scores are within 0-100 range
        for intent in scores:
            scores[intent] = min(100, max(0, scores[intent]))
        
        # Determine primary intent
        primary_intent = max(scores, key=scores.get)  # type: ignore
        
        return {
            'primary_intent': primary_intent,
            'scores': scores,
            'confidence': max(scores.values()) / 100.0,
            'recommendation': self._get_intent_recommendation(primary_intent, keyword)
        }
    
    def _get_intent_recommendation(self, intent: str, keyword: str) -> Dict:
        """Get recommendation based on search intent"""
        recommendations = {
            'commercial': {
                'content_type': 'Product comparison or review',
                'focus': 'Highlight benefits, features, and comparisons',
                'cta': 'Add clear pricing and purchase options',
                'seo_tip': 'Include product specifications, pros/cons, and buying guides'
            },
            'informational': {
                'content_type': 'Comprehensive guide or tutorial',
                'focus': 'Answer questions and provide valuable information',
                'cta': 'Encourage further reading with related content',
                'seo_tip': 'Use question-based headings and structured data for featured snippets'
            },
            'navigational': {
                'content_type': 'Landing page or support content',
                'focus': 'Make important information easily accessible',
                'cta': 'Clear navigation to key sections',
                'seo_tip': 'Ensure your brand name is prominent and consistent'
            },
            'transactional': {
                'content_type': 'Product or service page',
                'focus': 'Clear value proposition and trust signals',
                'cta': 'Strong, visible call-to-action buttons',
                'seo_tip': 'Include pricing, availability, and customer reviews'
            }
        }
        
        return recommendations.get(intent, {
            'content_type': 'General content',
            'focus': 'Address user needs based on keyword analysis',
            'cta': 'Include relevant calls to action',
            'seo_tip': 'Focus on comprehensive, high-quality content'
        })
    
    def _extract_semantic_terms(self, keyword: str) -> List[str]:
        """Extract semantically related terms"""
        # In a real implementation, you would use word embeddings or a thesaurus API
        # This is a simplified version with predefined terms
        
        semantic_groups = {
            'seo': ['search engine optimization', 'keywords', 'ranking', 'backlinks', 'content', 'analytics'],
            'marketing': ['advertising', 'promotion', 'branding', 'social media', 'conversion'],
            'web development': ['website', 'design', 'development', 'frontend', 'backend', 'hosting'],
            'ecommerce': ['online store', 'shopping cart', 'checkout', 'payment', 'dropshipping']
        }
        
        # Find matching semantic group
        for group, terms in semantic_groups.items():
            if any(term in keyword.lower() for term in [group] + terms[:2]):
                return terms
        
        # Default return if no match found
        return [
            'guide', 'tutorial', 'tips', 'tricks', 'best practices',
            'how to', 'for beginners', 'advanced', 'examples', 'case study'
        ]
    
    def _estimate_cpc(self, keyword: str, volume_data: Dict, difficulty_data: Dict) -> Dict:
        """Estimate cost-per-click for the keyword"""
        # Base CPC based on competition and commercial intent
        base_cpc = 0.5  # Default base CPC
        
        # Adjust based on competition
        comp_score = difficulty_data.get('score', 50) / 100  # Normalize to 0-1
        base_cpc += comp_score * 4.5  # Scale to $0.50-$5.00 range
        
        # Adjust based on commercial intent
        intent_modifier = 1.0
        if any(term in keyword.lower() for term in ['buy', 'price', 'cheap', 'discount', 'coupon']):
            intent_modifier = 1.8  # Higher CPC for commercial terms
        elif any(term in keyword.lower() for term in ['how to', 'what is', 'tutorial']):
            intent_modifier = 0.7  # Lower CPC for informational terms
        
        # Adjust based on search volume (higher volume = potentially higher CPC)
        avg_volume = volume_data.get('average', 0)
        volume_modifier = min(2.0, 1 + (avg_volume / 5000))  # Cap at 2x for very high volume
        
        # Calculate final CPC with some randomness
        final_cpc = base_cpc * intent_modifier * volume_modifier * random.uniform(0.9, 1.1)
        
        # Ensure CPC is within reasonable bounds
        final_cpc = max(0.1, min(10.0, final_cpc))  # $0.10 to $10.00 range
        
        return {
            'cpc': round(final_cpc, 2),
            'currency': 'USD',
            'estimated_daily_cost': round(final_cpc * (avg_volume / 30) * 0.1, 2),  # Estimate 10% impression share
            'factors': {
                'base_cpc': round(base_cpc, 2),
                'competition_modifier': round(comp_score, 2),
                'intent_modifier': round(intent_modifier, 2),
                'volume_modifier': round(volume_modifier, 2)
            },
            'recommendation': self._get_cpc_recommendation(final_cpc, avg_volume, comp_score)
        }
    
    def _get_cpc_recommendation(self, cpc: float, volume: int, competition: float) -> Dict:
        """Get CPC-based recommendations"""
        if cpc > 5.0:
            return {
                'type': 'warning',
                'message': 'High CPC detected',
                'suggestion': 'Consider targeting less competitive, long-tail variations to reduce costs.'
            }
        elif cpc > 2.0:
            return {
                'type': 'info',
                'message': 'Moderate CPC',
                'suggestion': 'This keyword has a good balance of cost and traffic potential.'
            }
        else:
            return {
                'type': 'success',
                'message': 'Low CPC',
                'suggestion': 'This is a cost-effective keyword with good potential for ROI.'
            }

# Singleton instance
free_keyword_research = FreeKeywordResearch()
