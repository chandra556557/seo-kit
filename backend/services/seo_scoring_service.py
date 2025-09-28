import re
import json
from datetime import datetime
from typing import Dict, List, Optional
from textstat import flesch_reading_ease, flesch_kincaid_grade
from collections import Counter
import math

class SEOScoringService:
    def __init__(self):
        self.stop_words = {
            'en': ['the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them']
        }
        
        # SEO scoring weights
        self.scoring_weights = {
            'title_optimization': 0.20,
            'meta_description': 0.15,
            'keyword_density': 0.15,
            'content_length': 0.10,
            'heading_structure': 0.15,
            'readability': 0.10,
            'internal_links': 0.05,
            'image_optimization': 0.10
        }
    
    def analyze_content(self, content_id: Optional[int], title: str, content: str, 
                       meta_description: str, target_keywords: List[str]) -> Dict:
        """Comprehensive SEO analysis of content"""
        
        analysis = {
            'overall_score': 0,
            'scores': {},
            'suggestions': [],
            'keyword_analysis': {},
            'content_stats': {},
            'analyzed_at': datetime.now().isoformat()
        }
        
        # Clean content for analysis
        clean_content = self._clean_html(content)
        
        # Analyze each SEO factor
        title_score = self._analyze_title(title, target_keywords)
        meta_score = self._analyze_meta_description(meta_description, target_keywords)
        keyword_score = self._analyze_keyword_density(clean_content, target_keywords)
        length_score = self._analyze_content_length(clean_content)
        heading_score = self._analyze_heading_structure(content, target_keywords)
        readability_score = self._analyze_readability(clean_content)
        links_score = self._analyze_internal_links(content)
        image_score = self._analyze_image_optimization(content)
        
        # Store individual scores
        analysis['scores'] = {
            'title_optimization': title_score['score'],
            'meta_description_score': meta_score['score'],
            'keyword_density': keyword_score['score'],
            'content_length_score': length_score['score'],
            'heading_structure_score': heading_score['score'],
            'readability_score': readability_score['score'],
            'internal_links_score': links_score['score'],
            'image_optimization_score': image_score['score']
        }
        
        # Calculate overall score
        overall_score = (
            title_score['score'] * self.scoring_weights['title_optimization'] +
            meta_score['score'] * self.scoring_weights['meta_description'] +
            keyword_score['score'] * self.scoring_weights['keyword_density'] +
            length_score['score'] * self.scoring_weights['content_length'] +
            heading_score['score'] * self.scoring_weights['heading_structure'] +
            readability_score['score'] * self.scoring_weights['readability'] +
            links_score['score'] * self.scoring_weights['internal_links'] +
            image_score['score'] * self.scoring_weights['image_optimization']
        )
        
        analysis['overall_score'] = round(overall_score)
        
        # Compile suggestions
        suggestions = []
        suggestions.extend(title_score['suggestions'])
        suggestions.extend(meta_score['suggestions'])
        suggestions.extend(keyword_score['suggestions'])
        suggestions.extend(length_score['suggestions'])
        suggestions.extend(heading_score['suggestions'])
        suggestions.extend(readability_score['suggestions'])
        suggestions.extend(links_score['suggestions'])
        suggestions.extend(image_score['suggestions'])
        
        analysis['suggestions'] = suggestions
        
        # Keyword analysis
        analysis['keyword_analysis'] = keyword_score['details']
        
        # Content statistics
        analysis['content_stats'] = {
            'word_count': len(clean_content.split()),
            'character_count': len(clean_content),
            'paragraph_count': len([p for p in clean_content.split('\n\n') if p.strip()]),
            'sentence_count': len(re.findall(r'[.!?]+', clean_content)),
            'readability_grade': readability_score['grade']
        }
        
        # Store in database if content_id provided
        if content_id:
            self._store_seo_score(content_id, analysis)
        
        return analysis
    
    def _analyze_title(self, title: str, keywords: List[str]) -> Dict:
        """Analyze title optimization"""
        score = 0
        suggestions = []
        
        title_length = len(title)
        
        # Title length check (30-60 characters is optimal)
        if 30 <= title_length <= 60:
            score += 40
        elif 20 <= title_length < 30:
            score += 25
            suggestions.append("Consider making your title longer (30-60 characters is optimal)")
        elif 60 < title_length <= 70:
            score += 25
            suggestions.append("Your title is a bit long, consider shortening it to under 60 characters")
        else:
            score += 10
            if title_length < 20:
                suggestions.append("Your title is too short. Aim for 30-60 characters")
            else:
                suggestions.append("Your title is too long and may be truncated in search results")
        
        # Keyword inclusion check
        title_lower = title.lower()
        primary_keyword_found = False
        
        for keyword in keywords:
            if keyword.lower() in title_lower:
                if not primary_keyword_found:
                    score += 40
                    primary_keyword_found = True
                else:
                    score += 10
        
        if not primary_keyword_found and keywords:
            suggestions.append(f"Include your primary keyword '{keywords[0]}' in the title")
        
        # Title structure check
        if title.count('|') > 0 or title.count('-') > 0 or title.count(':') > 0:
            score += 10
        else:
            suggestions.append("Consider using separators (|, -, :) to structure your title")
        
        # Capitalize first letter
        if title and title[0].isupper():
            score += 10
        else:
            suggestions.append("Capitalize the first letter of your title")
        
        return {
            'score': min(score, 100),
            'suggestions': suggestions
        }
    
    def _analyze_meta_description(self, meta_description: str, keywords: List[str]) -> Dict:
        """Analyze meta description optimization"""
        score = 0
        suggestions = []
        
        if not meta_description:
            return {
                'score': 0,
                'suggestions': ["Add a meta description to improve click-through rates"]
            }
        
        desc_length = len(meta_description)
        
        # Length check (120-160 characters is optimal)
        if 120 <= desc_length <= 160:
            score += 50
        elif 100 <= desc_length < 120:
            score += 35
            suggestions.append("Consider making your meta description longer (120-160 characters is optimal)")
        elif 160 < desc_length <= 180:
            score += 35
            suggestions.append("Your meta description is a bit long, consider shortening it")
        else:
            score += 15
            if desc_length < 100:
                suggestions.append("Your meta description is too short. Aim for 120-160 characters")
            else:
                suggestions.append("Your meta description is too long and may be truncated")
        
        # Keyword inclusion
        desc_lower = meta_description.lower()
        keyword_found = False
        
        for keyword in keywords:
            if keyword.lower() in desc_lower:
                score += 30
                keyword_found = True
                break
        
        if not keyword_found and keywords:
            suggestions.append(f"Include your primary keyword '{keywords[0]}' in the meta description")
        
        # Call-to-action check
        cta_words = ['learn', 'discover', 'find out', 'get', 'download', 'try', 'start', 'explore', 'see', 'read']
        if any(word in desc_lower for word in cta_words):
            score += 20
        else:
            suggestions.append("Include a call-to-action to encourage clicks")
        
        return {
            'score': min(score, 100),
            'suggestions': suggestions
        }
    
    def _analyze_keyword_density(self, content: str, keywords: List[str]) -> Dict:
        """Analyze keyword density and distribution"""
        score = 0
        suggestions = []
        details = {}
        
        if not content or not keywords:
            return {
                'score': 0,
                'suggestions': ["Add content and target keywords for analysis"],
                'details': {}
            }
        
        content_lower = content.lower()
        words = re.findall(r'\b\w+\b', content_lower)
        total_words = len(words)
        
        if total_words == 0:
            return {
                'score': 0,
                'suggestions': ["Add more content for keyword analysis"],
                'details': {}
            }
        
        for i, keyword in enumerate(keywords):
            keyword_lower = keyword.lower()
            keyword_count = content_lower.count(keyword_lower)
            density = (keyword_count / total_words) * 100
            
            details[keyword] = {
                'count': keyword_count,
                'density': round(density, 2),
                'positions': []
            }
            
            # Find keyword positions
            sentences = re.split(r'[.!?]+', content)
            for j, sentence in enumerate(sentences):
                if keyword_lower in sentence.lower():
                    details[keyword]['positions'].append(j)
            
            # Score based on density (1-3% is optimal)
            if i == 0:  # Primary keyword
                if 1 <= density <= 3:
                    score += 40
                elif 0.5 <= density < 1:
                    score += 25
                    suggestions.append(f"Consider using '{keyword}' more frequently (aim for 1-3% density)")
                elif 3 < density <= 5:
                    score += 25
                    suggestions.append(f"'{keyword}' density is a bit high, consider reducing usage")
                else:
                    score += 10
                    if density < 0.5:
                        suggestions.append(f"Use '{keyword}' more frequently in your content")
                    else:
                        suggestions.append(f"'{keyword}' density is too high, reduce keyword stuffing")
            else:  # Secondary keywords
                if 0.5 <= density <= 2:
                    score += 15
                elif density > 2:
                    suggestions.append(f"Consider reducing usage of '{keyword}'")
        
        # Check keyword distribution
        if keywords and details[keywords[0]]['positions']:
            positions = details[keywords[0]]['positions']
            total_sentences = len(re.split(r'[.!?]+', content))
            
            # Check if keyword appears in first and last 25% of content
            first_quarter = total_sentences * 0.25
            last_quarter = total_sentences * 0.75
            
            if any(pos <= first_quarter for pos in positions):
                score += 15
            else:
                suggestions.append("Include your primary keyword in the first paragraph")
            
            if any(pos >= last_quarter for pos in positions):
                score += 15
            else:
                suggestions.append("Include your primary keyword in the conclusion")
        
        return {
            'score': min(score, 100),
            'suggestions': suggestions,
            'details': details
        }
    
    def _analyze_content_length(self, content: str) -> Dict:
        """Analyze content length"""
        score = 0
        suggestions = []
        
        word_count = len(content.split())
        
        # Optimal length varies by content type, assuming blog post
        if 300 <= word_count <= 2000:
            score = 100
        elif 200 <= word_count < 300:
            score = 70
            suggestions.append("Consider adding more content (300+ words is recommended)")
        elif 2000 < word_count <= 3000:
            score = 80
            suggestions.append("Your content is quite long, ensure it remains engaging")
        elif word_count < 200:
            score = 30
            suggestions.append("Your content is too short. Aim for at least 300 words")
        else:
            score = 60
            suggestions.append("Very long content can be overwhelming. Consider breaking it into sections")
        
        return {
            'score': score,
            'suggestions': suggestions
        }
    
    def _analyze_heading_structure(self, content: str, keywords: List[str]) -> Dict:
        """Analyze heading structure and keyword usage"""
        score = 0
        suggestions = []
        
        # Find all headings
        headings = re.findall(r'<h([1-6])[^>]*>(.*?)</h[1-6]>', content, re.IGNORECASE)
        
        if not headings:
            return {
                'score': 20,
                'suggestions': ["Add headings (H2, H3) to structure your content"]
            }
        
        # Check heading hierarchy
        heading_levels = [int(level) for level, _ in headings]
        
        # Should have H1 (usually the title, not always in content)
        has_h2 = any(level == 2 for level in heading_levels)
        has_h3 = any(level == 3 for level in heading_levels)
        
        if has_h2:
            score += 40
        else:
            suggestions.append("Add H2 headings to structure your content")
        
        if has_h3:
            score += 20
        
        # Check for proper hierarchy (no skipping levels)
        sorted_levels = sorted(set(heading_levels))
        proper_hierarchy = all(sorted_levels[i] + 1 >= sorted_levels[i + 1] 
                              for i in range(len(sorted_levels) - 1))
        
        if proper_hierarchy:
            score += 20
        else:
            suggestions.append("Maintain proper heading hierarchy (don't skip heading levels)")
        
        # Check keyword usage in headings
        if keywords:
            keyword_in_heading = False
            for _, heading_text in headings:
                for keyword in keywords:
                    if keyword.lower() in heading_text.lower():
                        keyword_in_heading = True
                        break
                if keyword_in_heading:
                    break
            
            if keyword_in_heading:
                score += 20
            else:
                suggestions.append(f"Include your primary keyword '{keywords[0]}' in at least one heading")
        
        return {
            'score': min(score, 100),
            'suggestions': suggestions
        }
    
    def _analyze_readability(self, content: str) -> Dict:
        """Analyze content readability"""
        score = 0
        suggestions = []
        grade = 0
        
        if not content.strip():
            return {
                'score': 0,
                'suggestions': ["Add content for readability analysis"],
                'grade': 0
            }
        
        try:
            # Flesch Reading Ease (higher is better)
            ease_score = flesch_reading_ease(content)
            grade = flesch_kincaid_grade(content)
            
            if ease_score >= 70:  # Easy to read
                score = 100
            elif ease_score >= 60:  # Standard
                score = 80
                suggestions.append("Good readability, consider simplifying some sentences")
            elif ease_score >= 50:  # Fairly difficult
                score = 60
                suggestions.append("Content is fairly difficult to read, use shorter sentences")
            elif ease_score >= 30:  # Difficult
                score = 40
                suggestions.append("Content is difficult to read, simplify language and sentence structure")
            else:  # Very difficult
                score = 20
                suggestions.append("Content is very difficult to read, significantly simplify language")
            
            # Additional readability checks
            sentences = re.split(r'[.!?]+', content)
            avg_sentence_length = sum(len(s.split()) for s in sentences if s.strip()) / len([s for s in sentences if s.strip()])
            
            if avg_sentence_length > 25:
                suggestions.append("Use shorter sentences (aim for under 20 words per sentence)")
            
        except:
            score = 50
            suggestions.append("Unable to calculate readability score")
        
        return {
            'score': score,
            'suggestions': suggestions,
            'grade': round(grade, 1) if grade else 0
        }
    
    def _analyze_internal_links(self, content: str) -> Dict:
        """Analyze internal linking"""
        score = 0
        suggestions = []
        
        # Find all links
        links = re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>', content, re.IGNORECASE)
        
        # Count internal vs external links (assuming internal links don't start with http)
        internal_links = [link for link in links if not link.startswith(('http://', 'https://', 'mailto:', 'tel:'))]
        external_links = [link for link in links if link.startswith(('http://', 'https://'))]
        
        word_count = len(content.split())
        
        if word_count > 300:
            expected_internal_links = max(1, word_count // 300)  # At least 1 internal link per 300 words
            
            if len(internal_links) >= expected_internal_links:
                score = 100
            elif len(internal_links) > 0:
                score = 70
                suggestions.append("Consider adding more internal links to related content")
            else:
                score = 30
                suggestions.append("Add internal links to related pages on your website")
        else:
            if len(internal_links) > 0:
                score = 100
            else:
                score = 50
                suggestions.append("Consider adding internal links to related content")
        
        return {
            'score': score,
            'suggestions': suggestions
        }
    
    def _analyze_image_optimization(self, content: str) -> Dict:
        """Analyze image optimization"""
        score = 0
        suggestions = []
        
        # Find all images
        images = re.findall(r'<img[^>]+>', content, re.IGNORECASE)
        
        if not images:
            return {
                'score': 80,  # Not penalized heavily if no images
                'suggestions': ["Consider adding relevant images to enhance content"]
            }
        
        images_with_alt = 0
        images_with_title = 0
        
        for img in images:
            if 'alt=' in img.lower():
                images_with_alt += 1
            if 'title=' in img.lower():
                images_with_title += 1
        
        # Score based on alt text usage
        if images_with_alt == len(images):
            score += 70
        elif images_with_alt > 0:
            score += 40
            suggestions.append("Add alt text to all images for better accessibility and SEO")
        else:
            score += 10
            suggestions.append("Add descriptive alt text to all images")
        
        # Bonus for title attributes
        if images_with_title > 0:
            score += 15
        
        # Check for descriptive filenames (basic check)
        filename_check = any(re.search(r'src=["\'][^"\']*[a-zA-Z]{3,}[^"\']*\.(jpg|jpeg|png|gif|webp)', img, re.IGNORECASE) for img in images)
        if filename_check:
            score += 15
        else:
            suggestions.append("Use descriptive filenames for images")
        
        return {
            'score': min(score, 100),
            'suggestions': suggestions
        }
    
    def _clean_html(self, content: str) -> str:
        """Remove HTML tags from content"""
        clean = re.sub(r'<[^>]+>', '', content)
        clean = re.sub(r'\s+', ' ', clean)
        return clean.strip()
    
    def _store_seo_score(self, content_id: int, analysis: Dict):
        """Store SEO analysis in database"""
        try:
            from ..database import SEODatabase
            db = SEODatabase()
            conn = db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO seo_scores 
                (content_id, overall_score, keyword_density, title_optimization,
                 meta_description_score, heading_structure_score, content_length_score,
                 readability_score, internal_links_score, image_optimization_score, suggestions)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                content_id,
                analysis['overall_score'],
                analysis['scores'].get('keyword_density', 0),
                analysis['scores'].get('title_optimization', 0),
                analysis['scores'].get('meta_description_score', 0),
                analysis['scores'].get('heading_structure_score', 0),
                analysis['scores'].get('content_length_score', 0),
                analysis['scores'].get('readability_score', 0),
                analysis['scores'].get('internal_links_score', 0),
                analysis['scores'].get('image_optimization_score', 0),
                json.dumps(analysis['suggestions'])
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"Error storing SEO score: {str(e)}")
    
    def get_seo_recommendations(self, overall_score: int) -> List[str]:
        """Get general SEO recommendations based on overall score"""
        if overall_score >= 90:
            return ["Excellent SEO optimization! Keep monitoring and updating your content."]
        elif overall_score >= 80:
            return [
                "Great SEO optimization! Minor improvements could boost your score further.",
                "Consider updating content regularly to maintain freshness."
            ]
        elif overall_score >= 70:
            return [
                "Good SEO foundation. Focus on the highest-impact improvements first.",
                "Improve keyword usage and content structure for better results."
            ]
        elif overall_score >= 60:
            return [
                "Moderate SEO optimization. Several areas need improvement.",
                "Focus on title optimization and keyword density.",
                "Improve content structure with proper headings."
            ]
        else:
            return [
                "Significant SEO improvements needed.",
                "Start with basic optimization: title, meta description, and keyword usage.",
                "Add proper heading structure and improve content length.",
                "Consider professional SEO consultation for best results."
            ]