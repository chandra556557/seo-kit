import numpy as np
import pandas as pd
import json
import re
from typing import Dict, List, Tuple, Any, Optional
from datetime import datetime
import logging
from collections import Counter, defaultdict
import sqlite3
from utils.database import get_db_connection

# NLP and Text Analysis imports
try:
    import nltk
    from nltk.sentiment import SentimentIntensityAnalyzer
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize, sent_tokenize, RegexpTokenizer
    from nltk.stem import WordNetLemmatizer, PorterStemmer
    from nltk.chunk import ne_chunk
    from nltk.tag import pos_tag
    from nltk.collocations import BigramCollocationFinder, TrigramCollocationFinder
    from nltk.metrics import BigramAssocMeasures, TrigramAssocMeasures
    import textstat
    NLP_AVAILABLE = True
    
    # Download required NLTK data
    required_data = ['punkt', 'stopwords', 'wordnet', 'vader_lexicon', 'averaged_perceptron_tagger', 'maxent_ne_chunker', 'words']
    for data in required_data:
        try:
            nltk.data.find(f'tokenizers/{data}' if data == 'punkt' else f'corpora/{data}' if data in ['stopwords', 'wordnet', 'words'] else f'taggers/{data}' if 'tagger' in data else f'chunkers/{data}' if 'chunker' in data else f'vader_lexicon')
        except LookupError:
            nltk.download(data)
            
except ImportError:
    NLP_AVAILABLE = False
    print("NLTK not available. NLP features will be disabled.")

# Advanced text analysis
try:
    from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
    from sklearn.decomposition import LatentDirichletAllocation, NMF
    from sklearn.cluster import KMeans
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("Scikit-learn not available. Advanced text analysis features will be disabled.")

# Web scraping for competitor analysis
try:
    import requests
    from bs4 import BeautifulSoup
    WEB_SCRAPING_AVAILABLE = True
except ImportError:
    WEB_SCRAPING_AVAILABLE = False
    print("Web scraping libraries not available.")

logger = logging.getLogger(__name__)

class NLPSEOService:
    """
    Advanced NLP Service for SEO Content Analysis and Optimization
    """
    
    def __init__(self, db_path: str = "seo_ai_database.db"):
        self.db_path = db_path
        
        if NLP_AVAILABLE:
            self.sentiment_analyzer = SentimentIntensityAnalyzer()
            self.lemmatizer = WordNetLemmatizer()
            self.stemmer = PorterStemmer()
            self.stop_words = set(stopwords.words('english'))
            self.tokenizer = RegexpTokenizer(r'\w+')
        
        if SKLEARN_AVAILABLE:
            self.tfidf_vectorizer = TfidfVectorizer(
                max_features=1000, 
                stop_words='english',
                ngram_range=(1, 3),
                min_df=2,
                max_df=0.8
            )
            self.lda_model = LatentDirichletAllocation(
                n_components=10, 
                random_state=42,
                max_iter=10
            )
        
        logger.info("NLP SEO Service initialized successfully")
    
    def comprehensive_content_analysis(self, content: str, target_keyword: str = None, url: str = None) -> Dict[str, Any]:
        """Comprehensive NLP analysis of content for SEO optimization"""
        if not NLP_AVAILABLE:
            return {"error": "NLP features not available"}
        
        try:
            analysis = {}
            
            # Basic content metrics
            analysis['basic_metrics'] = self._get_basic_content_metrics(content)
            
            # Readability analysis
            analysis['readability'] = self._analyze_readability(content)
            
            # Sentiment analysis
            analysis['sentiment'] = self._analyze_sentiment(content)
            
            # Keyword analysis
            if target_keyword:
                analysis['keyword_analysis'] = self._analyze_keyword_usage(content, target_keyword)
            
            # Content structure analysis
            analysis['structure'] = self._analyze_content_structure(content)
            
            # Topic modeling and themes
            analysis['topics'] = self._extract_topics_and_themes(content)
            
            # SEO content scoring
            analysis['seo_score'] = self._calculate_seo_content_score(content, target_keyword)
            
            # Content optimization suggestions
            analysis['optimization_suggestions'] = self._generate_content_optimization_suggestions(analysis, target_keyword)
            
            # Competitive analysis (if URL provided)
            if url and WEB_SCRAPING_AVAILABLE:
                analysis['competitive_insights'] = self._analyze_competitive_content(url, target_keyword)
            
            # Store analysis in database
            self._store_content_analysis(content, target_keyword, url, analysis)
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error in comprehensive content analysis: {str(e)}")
            return {"error": str(e)}
    
    def _get_basic_content_metrics(self, content: str) -> Dict[str, Any]:
        """Extract basic content metrics"""
        sentences = sent_tokenize(content)
        words = word_tokenize(content)
        paragraphs = content.split('\n\n')
        
        return {
            'word_count': len(words),
            'sentence_count': len(sentences),
            'paragraph_count': len([p for p in paragraphs if p.strip()]),
            'character_count': len(content),
            'character_count_no_spaces': len(content.replace(' ', '')),
            'avg_words_per_sentence': len(words) / max(len(sentences), 1),
            'avg_sentences_per_paragraph': len(sentences) / max(len(paragraphs), 1),
            'avg_word_length': np.mean([len(word) for word in words if word.isalpha()]) if words else 0
        }
    
    def _analyze_readability(self, content: str) -> Dict[str, Any]:
        """Comprehensive readability analysis"""
        return {
            'flesch_reading_ease': textstat.flesch_reading_ease(content),
            'flesch_kincaid_grade': textstat.flesch_kincaid_grade(content),
            'gunning_fog': textstat.gunning_fog(content),
            'smog_index': textstat.smog_index(content),
            'automated_readability_index': textstat.automated_readability_index(content),
            'coleman_liau_index': textstat.coleman_liau_index(content),
            'linsear_write_formula': textstat.linsear_write_formula(content),
            'dale_chall_readability_score': textstat.dale_chall_readability_score(content),
            'reading_time_minutes': textstat.reading_time(content, ms_per_char=14.69)
        }
    
    def _analyze_sentiment(self, content: str) -> Dict[str, Any]:
        """Analyze content sentiment and emotional tone"""
        # Overall sentiment
        sentiment_scores = self.sentiment_analyzer.polarity_scores(content)
        
        # Sentence-level sentiment analysis
        sentences = sent_tokenize(content)
        sentence_sentiments = []
        
        for sentence in sentences:
            sent_score = self.sentiment_analyzer.polarity_scores(sentence)
            sentence_sentiments.append({
                'sentence': sentence[:100] + '...' if len(sentence) > 100 else sentence,
                'compound': sent_score['compound'],
                'positive': sent_score['pos'],
                'negative': sent_score['neg'],
                'neutral': sent_score['neu']
            })
        
        # Emotional keywords detection
        emotional_keywords = self._detect_emotional_keywords(content)
        
        return {
            'overall_sentiment': {
                'compound': sentiment_scores['compound'],
                'positive': sentiment_scores['pos'],
                'negative': sentiment_scores['neg'],
                'neutral': sentiment_scores['neu'],
                'classification': self._classify_sentiment(sentiment_scores['compound'])
            },
            'sentence_sentiments': sentence_sentiments[:10],  # Limit to first 10 sentences
            'emotional_keywords': emotional_keywords,
            'sentiment_consistency': np.std([s['compound'] for s in sentence_sentiments]) if sentence_sentiments else 0
        }
    
    def _analyze_keyword_usage(self, content: str, target_keyword: str) -> Dict[str, Any]:
        """Analyze keyword usage and optimization"""
        content_lower = content.lower()
        keyword_lower = target_keyword.lower()
        
        # Basic keyword metrics
        keyword_count = content_lower.count(keyword_lower)
        word_count = len(content.split())
        keyword_density = (keyword_count / word_count) * 100 if word_count > 0 else 0
        
        # Keyword variations and related terms
        keyword_variations = self._find_keyword_variations(content, target_keyword)
        
        # Keyword placement analysis
        placement_analysis = self._analyze_keyword_placement(content, target_keyword)
        
        # LSI (Latent Semantic Indexing) keywords
        lsi_keywords = self._extract_lsi_keywords(content, target_keyword)
        
        return {
            'primary_keyword': {
                'keyword': target_keyword,
                'count': keyword_count,
                'density': round(keyword_density, 2),
                'optimal_density_range': [1.0, 3.0],
                'is_optimal': 1.0 <= keyword_density <= 3.0
            },
            'keyword_variations': keyword_variations,
            'placement_analysis': placement_analysis,
            'lsi_keywords': lsi_keywords,
            'keyword_stuffing_risk': keyword_density > 5.0,
            'keyword_prominence': self._calculate_keyword_prominence(content, target_keyword)
        }
    
    def _analyze_content_structure(self, content: str) -> Dict[str, Any]:
        """Analyze content structure and organization"""
        # Extract headings (assuming markdown or HTML-like structure)
        headings = re.findall(r'^#+\s+(.+)$|<h[1-6][^>]*>(.+?)</h[1-6]>', content, re.MULTILINE | re.IGNORECASE)
        
        # Analyze paragraph structure
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        
        # Extract lists and bullet points
        lists = re.findall(r'^\s*[-*+]\s+(.+)$|^\s*\d+\.\s+(.+)$', content, re.MULTILINE)
        
        # Analyze sentence variety
        sentences = sent_tokenize(content)
        sentence_lengths = [len(sentence.split()) for sentence in sentences]
        
        return {
            'headings': {
                'count': len(headings),
                'headings_list': [h[0] or h[1] for h in headings[:10]]  # First 10 headings
            },
            'paragraphs': {
                'count': len(paragraphs),
                'avg_length': np.mean([len(p.split()) for p in paragraphs]) if paragraphs else 0,
                'length_distribution': {
                    'short': len([p for p in paragraphs if len(p.split()) < 50]),
                    'medium': len([p for p in paragraphs if 50 <= len(p.split()) <= 150]),
                    'long': len([p for p in paragraphs if len(p.split()) > 150])
                }
            },
            'lists': {
                'count': len(lists),
                'items': [item[0] or item[1] for item in lists[:5]]  # First 5 list items
            },
            'sentence_variety': {
                'avg_length': np.mean(sentence_lengths) if sentence_lengths else 0,
                'length_std': np.std(sentence_lengths) if sentence_lengths else 0,
                'short_sentences': len([s for s in sentence_lengths if s < 10]),
                'medium_sentences': len([s for s in sentence_lengths if 10 <= s <= 20]),
                'long_sentences': len([s for s in sentence_lengths if s > 20])
            }
        }
    
    def _extract_topics_and_themes(self, content: str) -> Dict[str, Any]:
        """Extract topics and themes using NLP techniques"""
        if not SKLEARN_AVAILABLE:
            return {"error": "Advanced text analysis not available"}
        
        try:
            # Preprocess text
            tokens = self.tokenizer.tokenize(content.lower())
            tokens = [self.lemmatizer.lemmatize(token) for token in tokens 
                     if token not in self.stop_words and len(token) > 2]
            
            # Extract key phrases using collocations
            bigram_finder = BigramCollocationFinder.from_words(tokens)
            bigram_finder.apply_freq_filter(2)
            bigrams = bigram_finder.nbest(BigramAssocMeasures.chi_sq, 10)
            
            trigram_finder = TrigramCollocationFinder.from_words(tokens)
            trigram_finder.apply_freq_filter(2)
            trigrams = trigram_finder.nbest(TrigramAssocMeasures.chi_sq, 5)
            
            # Most frequent terms
            word_freq = Counter(tokens)
            most_common_words = word_freq.most_common(20)
            
            # Named entity recognition
            named_entities = self._extract_named_entities(content)
            
            return {
                'key_bigrams': [' '.join(bigram) for bigram in bigrams],
                'key_trigrams': [' '.join(trigram) for trigram in trigrams],
                'most_common_words': dict(most_common_words),
                'named_entities': named_entities,
                'topic_coherence': self._calculate_topic_coherence(tokens),
                'content_themes': self._identify_content_themes(tokens)
            }
            
        except Exception as e:
            logger.error(f"Error in topic extraction: {str(e)}")
            return {"error": str(e)}
    
    def _calculate_seo_content_score(self, content: str, target_keyword: str = None) -> Dict[str, Any]:
        """Calculate comprehensive SEO content score"""
        score_components = {}
        total_score = 0
        max_score = 0
        
        # Content length score (20 points)
        word_count = len(content.split())
        if word_count >= 1500:
            length_score = 20
        elif word_count >= 1000:
            length_score = 15
        elif word_count >= 500:
            length_score = 10
        else:
            length_score = 5
        
        score_components['content_length'] = {'score': length_score, 'max': 20}
        total_score += length_score
        max_score += 20
        
        # Readability score (15 points)
        flesch_score = textstat.flesch_reading_ease(content)
        if 60 <= flesch_score <= 70:
            readability_score = 15
        elif 50 <= flesch_score <= 80:
            readability_score = 12
        elif 30 <= flesch_score <= 90:
            readability_score = 8
        else:
            readability_score = 5
        
        score_components['readability'] = {'score': readability_score, 'max': 15}
        total_score += readability_score
        max_score += 15
        
        # Keyword optimization score (25 points)
        if target_keyword:
            keyword_analysis = self._analyze_keyword_usage(content, target_keyword)
            keyword_density = keyword_analysis['primary_keyword']['density']
            
            if 1.0 <= keyword_density <= 3.0:
                keyword_score = 25
            elif 0.5 <= keyword_density <= 5.0:
                keyword_score = 15
            else:
                keyword_score = 5
            
            score_components['keyword_optimization'] = {'score': keyword_score, 'max': 25}
            total_score += keyword_score
            max_score += 25
        
        # Content structure score (20 points)
        structure = self._analyze_content_structure(content)
        structure_score = 0
        
        if structure['headings']['count'] >= 3:
            structure_score += 8
        elif structure['headings']['count'] >= 1:
            structure_score += 5
        
        if structure['paragraphs']['count'] >= 5:
            structure_score += 7
        elif structure['paragraphs']['count'] >= 3:
            structure_score += 5
        
        if structure['lists']['count'] >= 1:
            structure_score += 5
        
        score_components['content_structure'] = {'score': structure_score, 'max': 20}
        total_score += structure_score
        max_score += 20
        
        # Engagement potential score (20 points)
        sentiment = self._analyze_sentiment(content)
        engagement_score = 0
        
        # Positive sentiment bonus
        if sentiment['overall_sentiment']['compound'] > 0.1:
            engagement_score += 8
        elif sentiment['overall_sentiment']['compound'] > -0.1:
            engagement_score += 5
        
        # Emotional keywords bonus
        if len(sentiment['emotional_keywords']) >= 5:
            engagement_score += 7
        elif len(sentiment['emotional_keywords']) >= 2:
            engagement_score += 5
        
        # Sentence variety bonus
        sentence_variety = structure['sentence_variety']
        if sentence_variety['length_std'] > 5:
            engagement_score += 5
        elif sentence_variety['length_std'] > 3:
            engagement_score += 3
        
        score_components['engagement_potential'] = {'score': engagement_score, 'max': 20}
        total_score += engagement_score
        max_score += 20
        
        # Calculate final percentage
        final_score = (total_score / max_score) * 100 if max_score > 0 else 0
        
        return {
            'overall_score': round(final_score, 1),
            'score_components': score_components,
            'grade': self._get_content_grade(final_score),
            'total_points': total_score,
            'max_points': max_score
        }
    
    def _generate_content_optimization_suggestions(self, analysis: Dict[str, Any], target_keyword: str = None) -> List[str]:
        """Generate actionable content optimization suggestions"""
        suggestions = []
        
        # Content length suggestions
        if 'basic_metrics' in analysis:
            word_count = analysis['basic_metrics']['word_count']
            if word_count < 500:
                suggestions.append("Increase content length to at least 500 words for better SEO performance")
            elif word_count < 1000:
                suggestions.append("Consider expanding content to 1000+ words for comprehensive coverage")
        
        # Readability suggestions
        if 'readability' in analysis:
            flesch_score = analysis['readability']['flesch_reading_ease']
            if flesch_score < 30:
                suggestions.append("Improve readability by using shorter sentences and simpler words")
            elif flesch_score > 90:
                suggestions.append("Content might be too simple; consider adding more detailed explanations")
        
        # Keyword optimization suggestions
        if target_keyword and 'keyword_analysis' in analysis:
            keyword_data = analysis['keyword_analysis']['primary_keyword']
            density = keyword_data['density']
            
            if density < 1.0:
                suggestions.append(f"Increase keyword '{target_keyword}' usage (current density: {density}%)")
            elif density > 3.0:
                suggestions.append(f"Reduce keyword '{target_keyword}' usage to avoid over-optimization (current density: {density}%)")
            
            if not analysis['keyword_analysis']['placement_analysis']['in_first_paragraph']:
                suggestions.append(f"Include '{target_keyword}' in the first paragraph")
        
        # Structure suggestions
        if 'structure' in analysis:
            if analysis['structure']['headings']['count'] < 3:
                suggestions.append("Add more headings to improve content structure and scannability")
            
            if analysis['structure']['paragraphs']['count'] < 5:
                suggestions.append("Break content into more paragraphs for better readability")
            
            if analysis['structure']['lists']['count'] == 0:
                suggestions.append("Consider adding bullet points or numbered lists to improve content structure")
        
        # Engagement suggestions
        if 'sentiment' in analysis:
            if analysis['sentiment']['overall_sentiment']['compound'] < 0:
                suggestions.append("Consider using more positive language to improve engagement")
            
            if len(analysis['sentiment']['emotional_keywords']) < 3:
                suggestions.append("Add more emotional and engaging words to connect with readers")
        
        return suggestions[:10]  # Limit to top 10 suggestions
    
    def _find_keyword_variations(self, content: str, target_keyword: str) -> List[Dict[str, Any]]:
        """Find keyword variations and related terms"""
        variations = []
        content_lower = content.lower()
        
        # Stemmed version
        keyword_stemmed = self.stemmer.stem(target_keyword.lower())
        
        # Find words with same stem
        words = word_tokenize(content_lower)
        for word in set(words):
            if self.stemmer.stem(word) == keyword_stemmed and word != target_keyword.lower():
                count = content_lower.count(word)
                variations.append({
                    'variation': word,
                    'count': count,
                    'type': 'stemmed'
                })
        
        # Find partial matches
        keyword_words = target_keyword.lower().split()
        for word in keyword_words:
            if len(word) > 3:  # Only consider words longer than 3 characters
                count = content_lower.count(word)
                if count > 0:
                    variations.append({
                        'variation': word,
                        'count': count,
                        'type': 'partial'
                    })
        
        return sorted(variations, key=lambda x: x['count'], reverse=True)[:10]
    
    def _analyze_keyword_placement(self, content: str, target_keyword: str) -> Dict[str, Any]:
        """Analyze keyword placement throughout the content"""
        content_lower = content.lower()
        keyword_lower = target_keyword.lower()
        
        # Check placement in different sections
        paragraphs = content.split('\n\n')
        first_paragraph = paragraphs[0] if paragraphs else ""
        last_paragraph = paragraphs[-1] if paragraphs else ""
        
        # Check in headings
        headings = re.findall(r'^#+\s+(.+)$|<h[1-6][^>]*>(.+?)</h[1-6]>', content, re.MULTILINE | re.IGNORECASE)
        heading_text = ' '.join([h[0] or h[1] for h in headings]).lower()
        
        return {
            'in_first_paragraph': keyword_lower in first_paragraph.lower(),
            'in_last_paragraph': keyword_lower in last_paragraph.lower(),
            'in_headings': keyword_lower in heading_text,
            'first_occurrence_position': content_lower.find(keyword_lower),
            'last_occurrence_position': content_lower.rfind(keyword_lower),
            'distribution_score': self._calculate_keyword_distribution(content, target_keyword)
        }
    
    def _extract_lsi_keywords(self, content: str, target_keyword: str) -> List[str]:
        """Extract LSI (Latent Semantic Indexing) keywords"""
        if not SKLEARN_AVAILABLE:
            return []
        
        try:
            # Simple LSI keyword extraction using TF-IDF
            sentences = sent_tokenize(content)
            if len(sentences) < 2:
                return []
            
            # Create TF-IDF matrix
            tfidf = TfidfVectorizer(stop_words='english', max_features=100)
            tfidf_matrix = tfidf.fit_transform(sentences)
            
            # Get feature names (words)
            feature_names = tfidf.get_feature_names_out()
            
            # Calculate average TF-IDF scores
            mean_scores = np.mean(tfidf_matrix.toarray(), axis=0)
            
            # Get top words (excluding the target keyword)
            word_scores = list(zip(feature_names, mean_scores))
            word_scores = [(word, score) for word, score in word_scores 
                          if target_keyword.lower() not in word.lower()]
            word_scores.sort(key=lambda x: x[1], reverse=True)
            
            return [word for word, score in word_scores[:15]]
            
        except Exception as e:
            logger.error(f"Error extracting LSI keywords: {str(e)}")
            return []
    
    def _extract_named_entities(self, content: str) -> Dict[str, List[str]]:
        """Extract named entities from content"""
        try:
            tokens = word_tokenize(content)
            pos_tags = pos_tag(tokens)
            chunks = ne_chunk(pos_tags)
            
            entities = defaultdict(list)
            for chunk in chunks:
                if hasattr(chunk, 'label'):
                    entity_name = ' '.join([token for token, pos in chunk.leaves()])
                    entities[chunk.label()].append(entity_name)
            
            return dict(entities)
            
        except Exception as e:
            logger.error(f"Error extracting named entities: {str(e)}")
            return {}
    
    def _detect_emotional_keywords(self, content: str) -> List[str]:
        """Detect emotional keywords in content"""
        emotional_words = [
            'amazing', 'awesome', 'incredible', 'fantastic', 'excellent', 'outstanding',
            'revolutionary', 'breakthrough', 'innovative', 'cutting-edge', 'powerful',
            'essential', 'crucial', 'important', 'vital', 'critical', 'necessary',
            'easy', 'simple', 'effortless', 'quick', 'fast', 'instant', 'immediate',
            'proven', 'guaranteed', 'reliable', 'trusted', 'expert', 'professional'
        ]
        
        content_lower = content.lower()
        found_emotional_words = []
        
        for word in emotional_words:
            if word in content_lower:
                found_emotional_words.append(word)
        
        return found_emotional_words
    
    def _classify_sentiment(self, compound_score: float) -> str:
        """Classify sentiment based on compound score"""
        if compound_score >= 0.05:
            return 'positive'
        elif compound_score <= -0.05:
            return 'negative'
        else:
            return 'neutral'
    
    def _calculate_keyword_prominence(self, content: str, target_keyword: str) -> float:
        """Calculate keyword prominence score"""
        content_lower = content.lower()
        keyword_lower = target_keyword.lower()
        
        # Check early occurrence
        first_occurrence = content_lower.find(keyword_lower)
        content_length = len(content)
        
        if first_occurrence == -1:
            return 0.0
        
        # Calculate prominence (earlier occurrence = higher score)
        prominence = 1.0 - (first_occurrence / content_length)
        return round(prominence, 3)
    
    def _calculate_keyword_distribution(self, content: str, target_keyword: str) -> float:
        """Calculate how evenly keywords are distributed throughout content"""
        content_lower = content.lower()
        keyword_lower = target_keyword.lower()
        
        # Find all keyword positions
        positions = []
        start = 0
        while True:
            pos = content_lower.find(keyword_lower, start)
            if pos == -1:
                break
            positions.append(pos)
            start = pos + 1
        
        if len(positions) < 2:
            return 0.0
        
        # Calculate distribution evenness
        content_length = len(content)
        ideal_spacing = content_length / len(positions)
        
        actual_spacings = []
        for i in range(1, len(positions)):
            actual_spacings.append(positions[i] - positions[i-1])
        
        if not actual_spacings:
            return 0.0
        
        # Calculate coefficient of variation (lower = more even distribution)
        mean_spacing = np.mean(actual_spacings)
        std_spacing = np.std(actual_spacings)
        
        if mean_spacing == 0:
            return 0.0
        
        cv = std_spacing / mean_spacing
        distribution_score = max(0.0, 1.0 - cv)
        
        return round(distribution_score, 3)
    
    def _calculate_topic_coherence(self, tokens: List[str]) -> float:
        """Calculate topic coherence score"""
        if len(tokens) < 10:
            return 0.0
        
        # Simple coherence based on word repetition
        word_freq = Counter(tokens)
        total_words = len(tokens)
        unique_words = len(word_freq)
        
        # Higher repetition of key terms indicates better coherence
        coherence = 1.0 - (unique_words / total_words)
        return round(coherence, 3)
    
    def _identify_content_themes(self, tokens: List[str]) -> List[str]:
        """Identify main themes in content"""
        word_freq = Counter(tokens)
        
        # Get most common words as themes
        themes = [word for word, count in word_freq.most_common(10) if count >= 2]
        
        return themes
    
    def _get_content_grade(self, score: float) -> str:
        """Get content grade based on score"""
        if score >= 90:
            return 'A+'
        elif score >= 80:
            return 'A'
        elif score >= 70:
            return 'B'
        elif score >= 60:
            return 'C'
        elif score >= 50:
            return 'D'
        else:
            return 'F'
    
    def _analyze_competitive_content(self, url: str, target_keyword: str) -> Dict[str, Any]:
        """Analyze competitive content for the same keyword"""
        if not WEB_SCRAPING_AVAILABLE:
            return {"error": "Web scraping not available"}
        
        try:
            # This is a simplified version - in production, you'd want more sophisticated competitor analysis
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract text content
                for script in soup(["script", "style"]):
                    script.decompose()
                
                text = soup.get_text()
                lines = (line.strip() for line in text.splitlines())
                chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                content = ' '.join(chunk for chunk in chunks if chunk)
                
                # Analyze competitor content
                competitor_analysis = self.comprehensive_content_analysis(content, target_keyword)
                
                return {
                    'competitor_url': url,
                    'content_length': len(content.split()),
                    'keyword_density': competitor_analysis.get('keyword_analysis', {}).get('primary_keyword', {}).get('density', 0),
                    'seo_score': competitor_analysis.get('seo_score', {}).get('overall_score', 0),
                    'readability_score': competitor_analysis.get('readability', {}).get('flesch_reading_ease', 0)
                }
            
            return {"error": f"Could not fetch content from {url}"}
            
        except Exception as e:
            logger.error(f"Error in competitive analysis: {str(e)}")
            return {"error": str(e)}
    
    def _store_content_analysis(self, content: str, target_keyword: str, url: str, analysis: Dict[str, Any]):
        """Store content analysis results in database"""
        try:
            with get_db_connection(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Create table if not exists
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS content_analysis (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        url TEXT,
                        target_keyword TEXT,
                        content_length INTEGER,
                        seo_score REAL,
                        readability_score REAL,
                        keyword_density REAL,
                        sentiment_score REAL,
                        analysis_data TEXT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Insert analysis data
                cursor.execute('''
                    INSERT INTO content_analysis 
                    (url, target_keyword, content_length, seo_score, readability_score, 
                     keyword_density, sentiment_score, analysis_data)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    url,
                    target_keyword,
                    analysis.get('basic_metrics', {}).get('word_count', 0),
                    analysis.get('seo_score', {}).get('overall_score', 0),
                    analysis.get('readability', {}).get('flesch_reading_ease', 0),
                    analysis.get('keyword_analysis', {}).get('primary_keyword', {}).get('density', 0),
                    analysis.get('sentiment', {}).get('overall_sentiment', {}).get('compound', 0),
                    json.dumps(analysis)
                ))
                
                conn.commit()
                
        except Exception as e:
            logger.error(f"Error storing content analysis: {str(e)}")
    
    def get_content_optimization_insights(self, domain: str = None) -> Dict[str, Any]:
        """Get insights from stored content analyses"""
        try:
            with get_db_connection(self.db_path) as conn:
                query = '''
                    SELECT AVG(seo_score) as avg_seo_score,
                           AVG(readability_score) as avg_readability,
                           AVG(keyword_density) as avg_keyword_density,
                           AVG(sentiment_score) as avg_sentiment,
                           COUNT(*) as total_analyses
                    FROM content_analysis
                '''
                
                if domain:
                    query += ' WHERE url LIKE ?'
                    params = (f'%{domain}%',)
                else:
                    params = ()
                
                df = pd.read_sql_query(query, conn, params=params)
                
                insights = {
                    'average_seo_score': round(df.iloc[0]['avg_seo_score'] or 0, 1),
                    'average_readability': round(df.iloc[0]['avg_readability'] or 0, 1),
                    'average_keyword_density': round(df.iloc[0]['avg_keyword_density'] or 0, 2),
                    'average_sentiment': round(df.iloc[0]['avg_sentiment'] or 0, 3),
                    'total_analyses': int(df.iloc[0]['total_analyses'] or 0)
                }
                
                return insights
                
        except Exception as e:
            logger.error(f"Error getting content optimization insights: {str(e)}")
            return {"error": str(e)}