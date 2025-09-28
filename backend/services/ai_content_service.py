import openai
import json
import re
import os
from datetime import datetime
from typing import Dict, List, Optional
import requests
from textstat import flesch_reading_ease

class AIContentService:
    def __init__(self):
        # Initialize AI models - load from environment variables
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        self.claude_api_key = os.getenv('CLAUDE_API_KEY')
        
        # Set OpenAI API key if available
        if self.openai_api_key:
            openai.api_key = self.openai_api_key
        
        # Content templates for different types
        self.content_templates = {
            'blog_post': {
                'structure': ['introduction', 'main_points', 'conclusion'],
                'min_words': 300,
                'max_words': 2000,
                'seo_requirements': {
                    'title_length': (30, 60),
                    'meta_description_length': (120, 160),
                    'keyword_density': (1, 3),
                    'headings_required': True
                }
            },
            'meta_description': {
                'structure': ['hook', 'value_proposition', 'call_to_action'],
                'min_words': 20,
                'max_words': 30,
                'seo_requirements': {
                    'length': (120, 160),
                    'keyword_inclusion': True,
                    'action_words': True
                }
            },
            'product_description': {
                'structure': ['features', 'benefits', 'specifications'],
                'min_words': 50,
                'max_words': 300,
                'seo_requirements': {
                    'keyword_density': (2, 4),
                    'bullet_points': True,
                    'call_to_action': True
                }
            },
            'social_post': {
                'structure': ['hook', 'content', 'hashtags'],
                'min_words': 10,
                'max_words': 100,
                'seo_requirements': {
                    'hashtags': True,
                    'engagement_words': True
                }
            }
        }
    
    def generate_content(self, content_type: str, topic: str, keywords: List[str], 
                        tone: str = 'professional', language: str = 'en', 
                        word_count: int = 500, template_id: Optional[int] = None) -> Dict:
        """Generate AI-powered content based on requirements"""
        try:
            # Get content template requirements
            template = self.content_templates.get(content_type, self.content_templates['blog_post'])
            
            # Create generation prompt
            prompt = self._create_generation_prompt(
                content_type, topic, keywords, tone, language, word_count, template
            )
            
            # Generate content using available AI model
            generated_text = self._generate_with_ai(prompt, content_type)
            
            if not generated_text:
                return None
            
            # Parse and structure the generated content
            structured_content = self._parse_generated_content(generated_text, content_type)
            
            # Calculate readability score
            readability_score = self._calculate_readability(structured_content.get('content', ''))
            
            # Add metadata
            result = {
                'title': structured_content.get('title', ''),
                'content': structured_content.get('content', ''),
                'meta_description': structured_content.get('meta_description', ''),
                'word_count': len(structured_content.get('content', '').split()),
                'readability_score': readability_score,
                'ai_model': 'gpt-3.5-turbo',  # or the model used
                'prompt': prompt,
                'keywords_used': keywords,
                'tone': tone,
                'language': language,
                'generated_at': datetime.now().isoformat()
            }
            
            return result
            
        except Exception as e:
            print(f"Error generating content: {str(e)}")
            return None
    
    def _create_generation_prompt(self, content_type: str, topic: str, keywords: List[str], 
                                 tone: str, language: str, word_count: int, template: Dict) -> str:
        """Create a detailed prompt for AI content generation"""
        
        keyword_str = ', '.join(keywords)
        
        base_prompt = f"""
        Create a {content_type} about "{topic}" in {language} language.
        
        Requirements:
        - Tone: {tone}
        - Target word count: {word_count}
        - Primary keywords to include naturally: {keyword_str}
        - Language: {language}
        """
        
        if content_type == 'blog_post':
            prompt = base_prompt + f"""
            
            Structure the blog post with:
            1. Compelling title (30-60 characters)
            2. Meta description (120-160 characters)
            3. Introduction paragraph
            4. Main content with H2 and H3 headings
            5. Conclusion with call-to-action
            
            SEO Guidelines:
            - Include primary keyword in title and first paragraph
            - Use keywords naturally throughout (1-3% density)
            - Include related keywords and synonyms
            - Use proper heading hierarchy (H1, H2, H3)
            - Write engaging, valuable content for readers
            
            Format the response as JSON:
            {{
                "title": "Blog post title",
                "meta_description": "Meta description",
                "content": "Full blog post content with HTML headings"
            }}
            """
        
        elif content_type == 'meta_description':
            prompt = base_prompt + f"""
            
            Create a compelling meta description that:
            - Is 120-160 characters long
            - Includes the primary keyword naturally
            - Has a clear value proposition
            - Includes a call-to-action
            - Encourages clicks from search results
            
            Format the response as JSON:
            {{
                "meta_description": "The meta description text"
            }}
            """
        
        elif content_type == 'product_description':
            prompt = base_prompt + f"""
            
            Create a product description that:
            - Highlights key features and benefits
            - Uses bullet points for easy scanning
            - Includes technical specifications if relevant
            - Has a strong call-to-action
            - Incorporates keywords naturally
            
            Format the response as JSON:
            {{
                "title": "Product title",
                "content": "Product description with HTML formatting",
                "meta_description": "Product meta description"
            }}
            """
        
        elif content_type == 'social_post':
            prompt = base_prompt + f"""
            
            Create a social media post that:
            - Has an attention-grabbing hook
            - Is engaging and shareable
            - Includes relevant hashtags
            - Encourages interaction
            - Fits the platform's best practices
            
            Format the response as JSON:
            {{
                "content": "Social media post text with hashtags"
            }}
            """
        
        return prompt
    
    def _generate_with_ai(self, prompt: str, content_type: str) -> str:
        """Generate content using available AI models"""
        
        # Try OpenAI first if API key is available
        if self.openai_api_key:
            try:
                openai.api_key = self.openai_api_key
                response = openai.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are an expert SEO content writer and digital marketer."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=2000,
                    temperature=0.7
                )
                return response.choices[0].message.content
            except Exception as e:
                print(f"OpenAI API error: {str(e)}")
        
        # Fallback to mock generation for demo purposes
        return self._generate_mock_content(content_type, prompt)
    
    def _generate_mock_content(self, content_type: str, prompt: str) -> str:
        """Generate mock content for demonstration purposes"""
        
        mock_responses = {
            'blog_post': '''
            {
                "title": "The Ultimate Guide to SEO Content Creation in 2024",
                "meta_description": "Learn how to create SEO-optimized content that ranks higher in search results. Expert tips, strategies, and best practices for 2024.",
                "content": "<h1>The Ultimate Guide to SEO Content Creation in 2024</h1>\\n\\n<p>Creating content that ranks well in search engines while providing value to your audience is both an art and a science. In this comprehensive guide, we'll explore the latest strategies and best practices for SEO content creation.</p>\\n\\n<h2>Understanding Search Intent</h2>\\n\\n<p>Before creating any content, it's crucial to understand what your audience is searching for and why. Search intent falls into four main categories:</p>\\n\\n<ul>\\n<li>Informational: Users seeking information</li>\\n<li>Navigational: Users looking for a specific website</li>\\n<li>Transactional: Users ready to make a purchase</li>\\n<li>Commercial: Users researching before buying</li>\\n</ul>\\n\\n<h2>Keyword Research and Integration</h2>\\n\\n<p>Effective keyword research forms the foundation of successful SEO content. Use tools like Google Keyword Planner, SEMrush, or Ahrefs to identify relevant keywords with good search volume and manageable competition.</p>\\n\\n<h3>Best Practices for Keyword Integration</h3>\\n\\n<p>When incorporating keywords into your content, remember these key principles:</p>\\n\\n<ul>\\n<li>Use keywords naturally and contextually</li>\\n<li>Include primary keywords in titles and headings</li>\\n<li>Maintain a keyword density of 1-3%</li>\\n<li>Use semantic keywords and synonyms</li>\\n</ul>\\n\\n<h2>Content Structure and Formatting</h2>\\n\\n<p>Well-structured content is easier for both users and search engines to understand. Use clear headings, bullet points, and short paragraphs to improve readability.</p>\\n\\n<h2>Conclusion</h2>\\n\\n<p>Creating SEO-optimized content requires a balance of technical knowledge and creative writing skills. By following these best practices and staying updated with the latest SEO trends, you can create content that both ranks well and provides genuine value to your audience.</p>\\n\\n<p>Ready to improve your content strategy? Start implementing these techniques today and watch your search rankings improve.</p>"
            }
            ''',
            'meta_description': '''
            {
                "meta_description": "Discover proven SEO strategies to boost your website's search rankings. Expert tips, tools, and techniques for better visibility and traffic."
            }
            ''',
            'product_description': '''
            {
                "title": "Professional SEO Content Writing Service",
                "content": "<h2>Transform Your Online Presence with Expert SEO Content</h2>\\n\\n<p>Our professional SEO content writing service helps businesses create compelling, search-engine-optimized content that drives traffic and conversions.</p>\\n\\n<h3>Key Features:</h3>\\n\\n<ul>\\n<li>✓ Keyword-optimized content that ranks</li>\\n<li>✓ Engaging copy that converts visitors</li>\\n<li>✓ Fast turnaround times</li>\\n<li>✓ Unlimited revisions</li>\\n<li>✓ SEO best practices included</li>\\n</ul>\\n\\n<h3>What You Get:</h3>\\n\\n<ul>\\n<li>Thoroughly researched, original content</li>\\n<li>Proper keyword integration and density</li>\\n<li>Meta descriptions and title tags</li>\\n<li>Content optimized for user experience</li>\\n<li>Detailed SEO recommendations</li>\\n</ul>\\n\\n<p><strong>Ready to boost your search rankings?</strong> Order now and get professionally written SEO content that delivers results.</p>",
                "meta_description": "Professional SEO content writing service. Get keyword-optimized, engaging content that ranks higher and converts better. Fast delivery guaranteed."
            }
            ''',
            'social_post': '''
            {
                "content": "🚀 Want to dominate search results in 2024? Here are 5 game-changing SEO tips that actually work:\\n\\n1️⃣ Focus on search intent, not just keywords\\n2️⃣ Create comprehensive, in-depth content\\n3️⃣ Optimize for Core Web Vitals\\n4️⃣ Build topical authority\\n5️⃣ Leverage AI tools responsibly\\n\\nWhich tip will you implement first? 👇\\n\\n#SEO #DigitalMarketing #ContentMarketing #SearchEngineOptimization #MarketingTips #SEOStrategy #ContentCreation #OnlineMarketing"
            }
            '''
        }
        
        return mock_responses.get(content_type, mock_responses['blog_post'])
    
    def _parse_generated_content(self, generated_text: str, content_type: str) -> Dict:
        """Parse the generated content from AI response"""
        try:
            # Try to parse as JSON first
            if generated_text.strip().startswith('{'):
                return json.loads(generated_text)
            
            # If not JSON, try to extract content manually
            content_dict = {}
            
            if content_type == 'blog_post':
                # Extract title
                title_match = re.search(r'title["\']?\s*:\s*["\']([^"\']+)["\']', generated_text, re.IGNORECASE)
                if title_match:
                    content_dict['title'] = title_match.group(1)
                
                # Extract meta description
                meta_match = re.search(r'meta_description["\']?\s*:\s*["\']([^"\']+)["\']', generated_text, re.IGNORECASE)
                if meta_match:
                    content_dict['meta_description'] = meta_match.group(1)
                
                # Extract content
                content_match = re.search(r'content["\']?\s*:\s*["\']([^"\']+)["\']', generated_text, re.IGNORECASE | re.DOTALL)
                if content_match:
                    content_dict['content'] = content_match.group(1)
            
            return content_dict if content_dict else {'content': generated_text}
            
        except json.JSONDecodeError:
            return {'content': generated_text}
    
    def _calculate_readability(self, content: str) -> float:
        """Calculate readability score using Flesch Reading Ease"""
        try:
            # Remove HTML tags for readability calculation
            clean_content = re.sub(r'<[^>]+>', '', content)
            if len(clean_content.strip()) == 0:
                return 0.0
            
            score = flesch_reading_ease(clean_content)
            return round(score, 2)
        except:
            return 0.0
    
    def get_content_suggestions(self, topic: str, keywords: List[str]) -> Dict:
        """Get content suggestions and ideas"""
        suggestions = {
            'title_ideas': [
                f"The Complete Guide to {topic}",
                f"How to Master {topic} in 2024",
                f"{topic}: Best Practices and Tips",
                f"Everything You Need to Know About {topic}",
                f"Advanced {topic} Strategies That Work"
            ],
            'content_angles': [
                "How-to guide",
                "Best practices",
                "Common mistakes to avoid",
                "Case studies and examples",
                "Comparison and reviews",
                "Trends and predictions"
            ],
            'related_topics': keywords + [
                f"{topic} tips",
                f"{topic} strategies",
                f"{topic} best practices",
                f"{topic} guide",
                f"{topic} tutorial"
            ]
        }
        
        return suggestions