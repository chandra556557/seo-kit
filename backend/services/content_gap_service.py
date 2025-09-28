import json
import re
from datetime import datetime
from typing import Dict, List, Optional, Set
from collections import Counter, defaultdict
import sqlite3

class ContentGapService:
    def __init__(self):
        self.content_types = [
            'blog_post', 'product_page', 'landing_page', 'category_page',
            'how_to_guide', 'comparison', 'review', 'news', 'faq'
        ]
        
        self.intent_keywords = {
            'informational': ['how', 'what', 'why', 'when', 'where', 'guide', 'tutorial', 'tips'],
            'commercial': ['best', 'top', 'review', 'compare', 'vs', 'alternative', 'pricing'],
            'transactional': ['buy', 'purchase', 'order', 'discount', 'deal', 'coupon', 'free'],
            'navigational': ['login', 'contact', 'about', 'support', 'help']
        }
    
    def analyze_content_gaps(self, domain: str, competitors: List[str], 
                           target_keywords: List[str] = None) -> Dict:
        """Comprehensive content gap analysis"""
        
        analysis = {
            'gaps_found': [],
            'opportunities': [],
            'competitor_analysis': {},
            'keyword_gaps': [],
            'content_type_gaps': [],
            'topic_clusters': {},
            'priority_score': {},
            'analyzed_at': datetime.now().isoformat()
        }
        
        try:
            # Get existing content for domain
            domain_content = self._get_domain_content(domain)
            
            # Analyze each competitor
            for competitor in competitors:
                competitor_content = self._get_competitor_content(competitor)
                analysis['competitor_analysis'][competitor] = competitor_content
                
                # Find content gaps
                gaps = self._identify_content_gaps(domain_content, competitor_content)
                analysis['gaps_found'].extend(gaps)
            
            # Analyze keyword gaps
            if target_keywords:
                keyword_gaps = self._analyze_keyword_gaps(domain_content, analysis['competitor_analysis'], target_keywords)
                analysis['keyword_gaps'] = keyword_gaps
            
            # Identify content type gaps
            content_type_gaps = self._analyze_content_type_gaps(domain_content, analysis['competitor_analysis'])
            analysis['content_type_gaps'] = content_type_gaps
            
            # Generate topic clusters
            topic_clusters = self._generate_topic_clusters(analysis['gaps_found'])
            analysis['topic_clusters'] = topic_clusters
            
            # Calculate priority scores
            priority_scores = self._calculate_priority_scores(analysis['gaps_found'])
            analysis['priority_score'] = priority_scores
            
            # Generate actionable opportunities
            opportunities = self._generate_opportunities(analysis)
            analysis['opportunities'] = opportunities
            
            # Store analysis in database
            self._store_gap_analysis(domain, analysis)
            
        except Exception as e:
            print(f"Error in content gap analysis: {str(e)}")
            analysis['error'] = str(e)
        
        return analysis
    
    def _get_domain_content(self, domain: str) -> Dict:
        """Get existing content for the domain"""
        try:
            from ..database import SEODatabase
            db = SEODatabase()
            conn = db.get_connection()
            cursor = conn.cursor()
            
            # Get generated content for this domain
            cursor.execute('''
                SELECT title, content_type, target_keywords, content, meta_description
                FROM generated_content 
                WHERE domain = ?
            ''', (domain,))
            
            content_data = cursor.fetchall()
            conn.close()
            
            content_info = {
                'pages': [],
                'keywords': set(),
                'content_types': Counter(),
                'topics': set()
            }
            
            for row in content_data:
                title, content_type, keywords_json, content, meta_desc = row
                keywords = json.loads(keywords_json) if keywords_json else []
                
                content_info['pages'].append({
                    'title': title,
                    'content_type': content_type,
                    'keywords': keywords,
                    'content': content,
                    'meta_description': meta_desc
                })
                
                content_info['keywords'].update(keywords)
                content_info['content_types'][content_type] += 1
                
                # Extract topics from title and content
                topics = self._extract_topics(title + ' ' + (content or ''))
                content_info['topics'].update(topics)
            
            return content_info
            
        except Exception as e:
            print(f"Error getting domain content: {str(e)}")
            return {'pages': [], 'keywords': set(), 'content_types': Counter(), 'topics': set()}
    
    def _get_competitor_content(self, competitor_domain: str) -> Dict:
        """Get competitor content data (simulated for demo)"""
        # In a real implementation, this would scrape competitor websites
        # or use SEO tools APIs like Ahrefs, SEMrush, etc.
        
        # Simulated competitor data
        competitor_data = {
            'pages': [],
            'keywords': set(),
            'content_types': Counter(),
            'topics': set(),
            'estimated_traffic': 0,
            'top_pages': []
        }
        
        # Simulate some competitor content based on domain
        if 'ecommerce' in competitor_domain or 'shop' in competitor_domain:
            competitor_data['pages'] = [
                {
                    'title': 'Best Products 2024 - Complete Buying Guide',
                    'content_type': 'buying_guide',
                    'keywords': ['best products', 'buying guide', '2024'],
                    'estimated_traffic': 5000,
                    'url': f'https://{competitor_domain}/best-products-guide'
                },
                {
                    'title': 'Product Reviews and Comparisons',
                    'content_type': 'review',
                    'keywords': ['product reviews', 'comparisons', 'ratings'],
                    'estimated_traffic': 3000,
                    'url': f'https://{competitor_domain}/reviews'
                }
            ]
        elif 'tech' in competitor_domain or 'software' in competitor_domain:
            competitor_data['pages'] = [
                {
                    'title': 'How to Choose the Right Software Solution',
                    'content_type': 'how_to_guide',
                    'keywords': ['software selection', 'how to choose', 'solution'],
                    'estimated_traffic': 4000,
                    'url': f'https://{competitor_domain}/software-guide'
                },
                {
                    'title': 'Top 10 Software Tools for Business',
                    'content_type': 'listicle',
                    'keywords': ['top software', 'business tools', 'productivity'],
                    'estimated_traffic': 6000,
                    'url': f'https://{competitor_domain}/top-software-tools'
                }
            ]
        else:
            # Generic competitor content
            competitor_data['pages'] = [
                {
                    'title': 'Ultimate Guide to Digital Marketing',
                    'content_type': 'guide',
                    'keywords': ['digital marketing', 'online marketing', 'strategy'],
                    'estimated_traffic': 8000,
                    'url': f'https://{competitor_domain}/digital-marketing-guide'
                },
                {
                    'title': 'SEO Best Practices for 2024',
                    'content_type': 'blog_post',
                    'keywords': ['SEO', 'best practices', '2024', 'optimization'],
                    'estimated_traffic': 5500,
                    'url': f'https://{competitor_domain}/seo-best-practices'
                }
            ]
        
        # Process competitor data
        for page in competitor_data['pages']:
            competitor_data['keywords'].update(page['keywords'])
            competitor_data['content_types'][page['content_type']] += 1
            competitor_data['estimated_traffic'] += page['estimated_traffic']
            
            topics = self._extract_topics(page['title'])
            competitor_data['topics'].update(topics)
        
        return competitor_data
    
    def _identify_content_gaps(self, domain_content: Dict, competitor_content: Dict) -> List[Dict]:
        """Identify specific content gaps"""
        gaps = []
        
        # Topic gaps
        competitor_topics = competitor_content['topics']
        domain_topics = domain_content['topics']
        missing_topics = competitor_topics - domain_topics
        
        for topic in missing_topics:
            gaps.append({
                'type': 'topic_gap',
                'topic': topic,
                'opportunity': f"Create content about '{topic}'",
                'priority': 'medium',
                'estimated_impact': 'medium'
            })
        
        # Content type gaps
        competitor_types = set(competitor_content['content_types'].keys())
        domain_types = set(domain_content['content_types'].keys())
        missing_types = competitor_types - domain_types
        
        for content_type in missing_types:
            gaps.append({
                'type': 'content_type_gap',
                'content_type': content_type,
                'opportunity': f"Create {content_type} content",
                'priority': 'high' if content_type in ['guide', 'how_to_guide'] else 'medium',
                'estimated_impact': 'high'
            })
        
        # Keyword gaps
        competitor_keywords = competitor_content['keywords']
        domain_keywords = domain_content['keywords']
        missing_keywords = competitor_keywords - domain_keywords
        
        for keyword in list(missing_keywords)[:10]:  # Limit to top 10
            gaps.append({
                'type': 'keyword_gap',
                'keyword': keyword,
                'opportunity': f"Target keyword '{keyword}'",
                'priority': self._calculate_keyword_priority(keyword),
                'estimated_impact': 'medium'
            })
        
        return gaps
    
    def _analyze_keyword_gaps(self, domain_content: Dict, competitor_analysis: Dict, 
                            target_keywords: List[str]) -> List[Dict]:
        """Analyze keyword gaps specifically"""
        keyword_gaps = []
        
        domain_keywords = domain_content['keywords']
        
        # Check target keywords coverage
        for keyword in target_keywords:
            if keyword not in domain_keywords:
                # Check if competitors are targeting this keyword
                competitor_coverage = []
                for competitor, data in competitor_analysis.items():
                    if keyword in data['keywords']:
                        competitor_coverage.append(competitor)
                
                keyword_gaps.append({
                    'keyword': keyword,
                    'status': 'missing',
                    'competitor_coverage': competitor_coverage,
                    'opportunity_score': len(competitor_coverage) * 20,  # Higher if more competitors target it
                    'suggested_content_type': self._suggest_content_type_for_keyword(keyword)
                })
        
        # Find high-opportunity keywords from competitors
        all_competitor_keywords = set()
        for competitor_data in competitor_analysis.values():
            all_competitor_keywords.update(competitor_data['keywords'])
        
        missing_competitor_keywords = all_competitor_keywords - domain_keywords
        
        for keyword in list(missing_competitor_keywords)[:15]:  # Top 15 opportunities
            competitor_count = sum(1 for data in competitor_analysis.values() 
                                 if keyword in data['keywords'])
            
            if competitor_count >= 2:  # Multiple competitors targeting this
                keyword_gaps.append({
                    'keyword': keyword,
                    'status': 'opportunity',
                    'competitor_count': competitor_count,
                    'opportunity_score': competitor_count * 25,
                    'suggested_content_type': self._suggest_content_type_for_keyword(keyword)
                })
        
        return sorted(keyword_gaps, key=lambda x: x['opportunity_score'], reverse=True)
    
    def _analyze_content_type_gaps(self, domain_content: Dict, competitor_analysis: Dict) -> List[Dict]:
        """Analyze content type gaps"""
        content_type_gaps = []
        
        domain_types = domain_content['content_types']
        
        # Aggregate competitor content types
        competitor_types = Counter()
        for competitor_data in competitor_analysis.values():
            competitor_types.update(competitor_data['content_types'])
        
        # Find underrepresented content types
        for content_type, competitor_count in competitor_types.items():
            domain_count = domain_types.get(content_type, 0)
            
            if competitor_count > domain_count:
                gap_size = competitor_count - domain_count
                content_type_gaps.append({
                    'content_type': content_type,
                    'domain_count': domain_count,
                    'competitor_average': competitor_count / len(competitor_analysis),
                    'gap_size': gap_size,
                    'priority': 'high' if gap_size >= 3 else 'medium',
                    'suggested_topics': self._suggest_topics_for_content_type(content_type)
                })
        
        return sorted(content_type_gaps, key=lambda x: x['gap_size'], reverse=True)
    
    def _generate_topic_clusters(self, gaps: List[Dict]) -> Dict:
        """Generate topic clusters from identified gaps"""
        clusters = defaultdict(list)
        
        for gap in gaps:
            if gap['type'] == 'topic_gap':
                topic = gap['topic']
                # Simple clustering based on word similarity
                cluster_key = self._get_cluster_key(topic)
                clusters[cluster_key].append(gap)
        
        # Convert to regular dict and add metadata
        result = {}
        for cluster_name, cluster_gaps in clusters.items():
            result[cluster_name] = {
                'gaps': cluster_gaps,
                'total_opportunities': len(cluster_gaps),
                'avg_priority': self._calculate_avg_priority(cluster_gaps),
                'suggested_content_plan': self._suggest_content_plan(cluster_gaps)
            }
        
        return result
    
    def _calculate_priority_scores(self, gaps: List[Dict]) -> Dict:
        """Calculate priority scores for gaps"""
        priority_scores = {}
        
        for i, gap in enumerate(gaps):
            score = 0
            
            # Base score by type
            if gap['type'] == 'keyword_gap':
                score += 30
            elif gap['type'] == 'content_type_gap':
                score += 25
            elif gap['type'] == 'topic_gap':
                score += 20
            
            # Priority modifier
            if gap.get('priority') == 'high':
                score += 20
            elif gap.get('priority') == 'medium':
                score += 10
            
            # Impact modifier
            if gap.get('estimated_impact') == 'high':
                score += 15
            elif gap.get('estimated_impact') == 'medium':
                score += 10
            
            priority_scores[f"gap_{i}"] = score
        
        return priority_scores
    
    def _generate_opportunities(self, analysis: Dict) -> List[Dict]:
        """Generate actionable content opportunities"""
        opportunities = []
        
        # High-priority keyword opportunities
        for keyword_gap in analysis['keyword_gaps'][:5]:
            opportunities.append({
                'type': 'keyword_opportunity',
                'title': f"Create content targeting '{keyword_gap['keyword']}'",
                'description': f"Target the keyword '{keyword_gap['keyword']}' with {keyword_gap['suggested_content_type']} content",
                'priority': 'high' if keyword_gap['opportunity_score'] > 50 else 'medium',
                'estimated_effort': 'medium',
                'potential_impact': 'high',
                'suggested_actions': [
                    f"Research long-tail variations of '{keyword_gap['keyword']}'",
                    f"Create comprehensive {keyword_gap['suggested_content_type']} content",
                    "Optimize for featured snippets",
                    "Build internal links to support the content"
                ]
            })
        
        # Content type opportunities
        for type_gap in analysis['content_type_gaps'][:3]:
            opportunities.append({
                'type': 'content_type_opportunity',
                'title': f"Develop {type_gap['content_type']} content strategy",
                'description': f"Create {type_gap['gap_size']} more {type_gap['content_type']} pieces to match competitor coverage",
                'priority': type_gap['priority'],
                'estimated_effort': 'high' if type_gap['gap_size'] > 5 else 'medium',
                'potential_impact': 'high',
                'suggested_actions': [
                    f"Plan {type_gap['gap_size']} {type_gap['content_type']} pieces",
                    "Research competitor approaches",
                    "Create content calendar",
                    "Develop templates for consistency"
                ]
            })
        
        # Topic cluster opportunities
        for cluster_name, cluster_data in analysis['topic_clusters'].items():
            if cluster_data['total_opportunities'] >= 3:
                opportunities.append({
                    'type': 'topic_cluster_opportunity',
                    'title': f"Build content hub around '{cluster_name}'",
                    'description': f"Create comprehensive content covering {cluster_data['total_opportunities']} related topics",
                    'priority': cluster_data['avg_priority'],
                    'estimated_effort': 'high',
                    'potential_impact': 'very_high',
                    'suggested_actions': cluster_data['suggested_content_plan']
                })
        
        return sorted(opportunities, key=lambda x: self._priority_to_score(x['priority']), reverse=True)
    
    def _extract_topics(self, text: str) -> Set[str]:
        """Extract topics from text"""
        # Simple topic extraction - in production, use NLP libraries
        words = re.findall(r'\b\w+\b', text.lower())
        
        # Filter out common words and short words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        topics = {word for word in words if len(word) > 3 and word not in stop_words}
        
        return topics
    
    def _calculate_keyword_priority(self, keyword: str) -> str:
        """Calculate keyword priority based on characteristics"""
        keyword_lower = keyword.lower()
        
        # High priority keywords
        if any(intent in keyword_lower for intent in ['best', 'top', 'how to', 'guide']):
            return 'high'
        
        # Commercial intent
        if any(intent in keyword_lower for intent in ['buy', 'price', 'cost', 'review']):
            return 'high'
        
        # Long tail keywords (usually easier to rank)
        if len(keyword.split()) >= 3:
            return 'medium'
        
        return 'low'
    
    def _suggest_content_type_for_keyword(self, keyword: str) -> str:
        """Suggest content type based on keyword"""
        keyword_lower = keyword.lower()
        
        if any(word in keyword_lower for word in ['how to', 'guide', 'tutorial']):
            return 'how_to_guide'
        elif any(word in keyword_lower for word in ['best', 'top', 'review']):
            return 'review'
        elif any(word in keyword_lower for word in ['vs', 'compare', 'comparison']):
            return 'comparison'
        elif any(word in keyword_lower for word in ['what is', 'definition']):
            return 'blog_post'
        else:
            return 'blog_post'
    
    def _suggest_topics_for_content_type(self, content_type: str) -> List[str]:
        """Suggest topics for a content type"""
        suggestions = {
            'how_to_guide': ['Step-by-step tutorials', 'Best practices', 'Common mistakes to avoid'],
            'review': ['Product comparisons', 'Pros and cons analysis', 'User experience reviews'],
            'blog_post': ['Industry trends', 'Expert insights', 'Case studies'],
            'guide': ['Comprehensive overviews', 'Getting started guides', 'Advanced techniques'],
            'listicle': ['Top tools/resources', 'Tips and tricks', 'Trending topics']
        }
        
        return suggestions.get(content_type, ['General topics', 'Industry-specific content'])
    
    def _get_cluster_key(self, topic: str) -> str:
        """Get cluster key for topic grouping"""
        # Simple clustering - in production, use semantic similarity
        if any(word in topic.lower() for word in ['seo', 'search', 'optimization']):
            return 'SEO & Search'
        elif any(word in topic.lower() for word in ['marketing', 'promotion', 'advertising']):
            return 'Marketing'
        elif any(word in topic.lower() for word in ['content', 'writing', 'blog']):
            return 'Content Creation'
        elif any(word in topic.lower() for word in ['tech', 'software', 'tool']):
            return 'Technology'
        else:
            return 'General'
    
    def _calculate_avg_priority(self, gaps: List[Dict]) -> str:
        """Calculate average priority for a list of gaps"""
        priorities = [gap.get('priority', 'low') for gap in gaps]
        priority_scores = {'high': 3, 'medium': 2, 'low': 1}
        
        avg_score = sum(priority_scores.get(p, 1) for p in priorities) / len(priorities)
        
        if avg_score >= 2.5:
            return 'high'
        elif avg_score >= 1.5:
            return 'medium'
        else:
            return 'low'
    
    def _suggest_content_plan(self, gaps: List[Dict]) -> List[str]:
        """Suggest content plan for topic cluster"""
        return [
            "Create pillar content covering main topic",
            "Develop supporting articles for subtopics",
            "Build internal linking structure",
            "Create content calendar for regular updates",
            "Monitor performance and iterate"
        ]
    
    def _priority_to_score(self, priority: str) -> int:
        """Convert priority to numeric score"""
        scores = {'very_high': 5, 'high': 4, 'medium': 3, 'low': 2, 'very_low': 1}
        return scores.get(priority, 1)
    
    def _store_gap_analysis(self, domain: str, analysis: Dict):
        """Store gap analysis in database"""
        try:
            from ..database import SEODatabase
            db = SEODatabase()
            conn = db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO content_gaps 
                (domain, gap_type, opportunity, priority, estimated_impact, analysis_data)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                domain,
                'comprehensive_analysis',
                f"Found {len(analysis['gaps_found'])} content gaps",
                'high',
                'high',
                json.dumps(analysis)
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"Error storing gap analysis: {str(e)}")
    
    def get_gap_history(self, domain: str) -> List[Dict]:
        """Get historical gap analysis for domain"""
        try:
            from ..database import SEODatabase
            db = SEODatabase()
            conn = db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM content_gaps 
                WHERE domain = ? 
                ORDER BY created_at DESC 
                LIMIT 10
            ''', (domain,))
            
            results = cursor.fetchall()
            conn.close()
            
            return [dict(zip([col[0] for col in cursor.description], row)) for row in results]
            
        except Exception as e:
            print(f"Error getting gap history: {str(e)}")
            return []