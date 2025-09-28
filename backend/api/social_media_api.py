"""
Social Media API Module
Handles social media posting, analytics, account management, and social listening
"""

from flask import Blueprint, request, jsonify
from flask_restx import Api, Resource, fields, Namespace
from datetime import datetime, timedelta
import json
from typing import Dict, List, Any
import uuid
from swagger_config import social_media_ns

# Create blueprint
social_media_bp = Blueprint('social_media', __name__)

# Use the namespace from swagger_config
social_ns = social_media_ns

# Data models for Swagger documentation
social_account_model = social_ns.model('SocialAccount', {
    'id': fields.String(required=True, description='Account ID'),
    'platform': fields.String(required=True, description='Social media platform'),
    'username': fields.String(required=True, description='Account username'),
    'status': fields.String(required=True, description='Connection status'),
    'followers': fields.Integer(description='Number of followers'),
    'following': fields.Integer(description='Number of following'),
    'posts_count': fields.Integer(description='Number of posts'),
    'last_sync': fields.String(description='Last synchronization time')
})

social_post_model = social_ns.model('SocialPost', {
    'id': fields.String(required=True, description='Post ID'),
    'platform': fields.String(required=True, description='Social media platform'),
    'content': fields.String(required=True, description='Post content'),
    'media_urls': fields.List(fields.String, description='Media URLs'),
    'scheduled_time': fields.String(description='Scheduled posting time'),
    'status': fields.String(required=True, description='Post status'),
    'engagement': fields.Raw(description='Engagement metrics'),
    'created_at': fields.String(description='Creation timestamp')
})

analytics_model = social_ns.model('SocialAnalytics', {
    'platform': fields.String(required=True, description='Platform name'),
    'followers': fields.Integer(description='Follower count'),
    'engagement_rate': fields.Float(description='Engagement rate percentage'),
    'reach': fields.Integer(description='Post reach'),
    'impressions': fields.Integer(description='Post impressions'),
    'posts_count': fields.Integer(description='Number of posts'),
    'likes': fields.Integer(description='Total likes'),
    'comments': fields.Integer(description='Total comments'),
    'shares': fields.Integer(description='Total shares')
})

# Mock data storage (in production, use a proper database)
connected_accounts = [
    {
        'id': 'twitter_001',
        'platform': 'twitter',
        'username': '@company_handle',
        'status': 'connected',
        'followers': 15420,
        'following': 892,
        'posts_count': 1247,
        'last_sync': '2024-01-20T10:30:00Z',
        'profile_image': 'https://example.com/profile.jpg',
        'verified': True
    },
    {
        'id': 'facebook_001',
        'platform': 'facebook',
        'username': 'Company Page',
        'status': 'connected',
        'followers': 8934,
        'following': 0,
        'posts_count': 567,
        'last_sync': '2024-01-20T09:15:00Z',
        'profile_image': 'https://example.com/fb_profile.jpg',
        'verified': False
    },
    {
        'id': 'instagram_001',
        'platform': 'instagram',
        'username': '@company_insta',
        'status': 'connected',
        'followers': 23567,
        'following': 445,
        'posts_count': 892,
        'last_sync': '2024-01-20T11:00:00Z',
        'profile_image': 'https://example.com/ig_profile.jpg',
        'verified': True
    },
    {
        'id': 'linkedin_001',
        'platform': 'linkedin',
        'username': 'Company LinkedIn',
        'status': 'error',
        'followers': 5678,
        'following': 234,
        'posts_count': 123,
        'last_sync': '2024-01-19T14:30:00Z',
        'profile_image': 'https://example.com/li_profile.jpg',
        'verified': False
    }
]

recent_posts = [
    {
        'id': 'post_001',
        'platform': 'twitter',
        'content': 'Excited to announce our new product launch! 🚀 #innovation #tech',
        'media_urls': ['https://example.com/image1.jpg'],
        'scheduled_time': None,
        'status': 'published',
        'engagement': {
            'likes': 245,
            'comments': 32,
            'shares': 18,
            'reach': 5420
        },
        'created_at': '2024-01-20T08:30:00Z',
        'published_at': '2024-01-20T08:30:00Z'
    },
    {
        'id': 'post_002',
        'platform': 'facebook',
        'content': 'Check out our latest blog post about industry trends and insights.',
        'media_urls': [],
        'scheduled_time': '2024-01-21T12:00:00Z',
        'status': 'scheduled',
        'engagement': {
            'likes': 0,
            'comments': 0,
            'shares': 0,
            'reach': 0
        },
        'created_at': '2024-01-20T10:15:00Z',
        'published_at': None
    },
    {
        'id': 'post_003',
        'platform': 'instagram',
        'content': 'Behind the scenes at our office! 📸 #teamwork #culture',
        'media_urls': ['https://example.com/image2.jpg', 'https://example.com/image3.jpg'],
        'scheduled_time': None,
        'status': 'published',
        'engagement': {
            'likes': 567,
            'comments': 89,
            'shares': 45,
            'reach': 12340
        },
        'created_at': '2024-01-19T16:45:00Z',
        'published_at': '2024-01-19T16:45:00Z'
    }
]

platform_analytics = [
    {
        'platform': 'twitter',
        'followers': 15420,
        'engagement_rate': 3.2,
        'reach': 45230,
        'impressions': 89450,
        'posts_count': 24,
        'likes': 1245,
        'comments': 234,
        'shares': 156,
        'growth_rate': 12.5
    },
    {
        'platform': 'facebook',
        'followers': 8934,
        'engagement_rate': 2.8,
        'reach': 23450,
        'impressions': 56780,
        'posts_count': 18,
        'likes': 892,
        'comments': 167,
        'shares': 89,
        'growth_rate': 8.3
    },
    {
        'platform': 'instagram',
        'followers': 23567,
        'engagement_rate': 4.1,
        'reach': 67890,
        'impressions': 134560,
        'posts_count': 32,
        'likes': 2345,
        'comments': 456,
        'shares': 234,
        'growth_rate': 15.7
    },
    {
        'platform': 'linkedin',
        'followers': 5678,
        'engagement_rate': 1.9,
        'reach': 12340,
        'impressions': 23450,
        'posts_count': 12,
        'likes': 234,
        'comments': 45,
        'shares': 23,
        'growth_rate': 5.2
    }
]

# Social listening data
social_mentions = [
    {
        'id': 'mention_001',
        'platform': 'twitter',
        'author': '@user123',
        'content': 'Great experience with @company_handle! Highly recommend their services.',
        'sentiment': 'positive',
        'engagement': {'likes': 12, 'retweets': 3, 'replies': 2},
        'timestamp': '2024-01-20T14:30:00Z',
        'url': 'https://twitter.com/user123/status/123456789',
        'keywords': ['great', 'experience', 'recommend']
    },
    {
        'id': 'mention_002',
        'platform': 'facebook',
        'author': 'John Doe',
        'content': 'Had some issues with the customer service, but they resolved it quickly.',
        'sentiment': 'neutral',
        'engagement': {'likes': 5, 'comments': 8, 'shares': 1},
        'timestamp': '2024-01-20T11:15:00Z',
        'url': 'https://facebook.com/posts/123456789',
        'keywords': ['issues', 'customer service', 'resolved']
    },
    {
        'id': 'mention_003',
        'platform': 'instagram',
        'author': '@influencer_user',
        'content': 'Love the new product from @company_insta! Amazing quality 💯',
        'sentiment': 'positive',
        'engagement': {'likes': 234, 'comments': 45, 'shares': 12},
        'timestamp': '2024-01-20T09:45:00Z',
        'url': 'https://instagram.com/p/ABC123DEF456/',
        'keywords': ['love', 'new product', 'amazing quality']
    }
]

@social_ns.route('/accounts')
class SocialAccounts(Resource):
    @social_ns.doc('get_social_accounts')
    @social_ns.marshal_list_with(social_account_model)
    def get(self):
        """Get all connected social media accounts"""
        try:
            return {
                'success': True,
                'accounts': connected_accounts,
                'total_accounts': len(connected_accounts),
                'connected_count': len([acc for acc in connected_accounts if acc['status'] == 'connected'])
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @social_ns.doc('connect_social_account')
    @social_ns.expect(social_account_model)
    def post(self):
        """Connect a new social media account"""
        try:
            data = request.get_json()
            
            new_account = {
                'id': f"{data['platform']}_{uuid.uuid4().hex[:6]}",
                'platform': data['platform'],
                'username': data['username'],
                'status': 'connected',
                'followers': data.get('followers', 0),
                'following': data.get('following', 0),
                'posts_count': data.get('posts_count', 0),
                'last_sync': datetime.now().isoformat() + 'Z',
                'profile_image': data.get('profile_image', ''),
                'verified': data.get('verified', False)
            }
            
            connected_accounts.append(new_account)
            
            return {
                'success': True,
                'message': f'{data["platform"]} account connected successfully',
                'account': new_account
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@social_ns.route('/accounts/<string:account_id>')
class SocialAccount(Resource):
    @social_ns.doc('disconnect_social_account')
    def delete(self, account_id):
        """Disconnect a social media account"""
        try:
            global connected_accounts
            connected_accounts = [acc for acc in connected_accounts if acc['id'] != account_id]
            
            return {
                'success': True,
                'message': 'Account disconnected successfully'
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@social_ns.route('/posts')
class SocialPosts(Resource):
    @social_ns.doc('get_social_posts')
    @social_ns.marshal_list_with(social_post_model)
    def get(self):
        """Get all social media posts"""
        try:
            platform = request.args.get('platform')
            status = request.args.get('status')
            
            filtered_posts = recent_posts
            
            if platform:
                filtered_posts = [post for post in filtered_posts if post['platform'] == platform]
            
            if status:
                filtered_posts = [post for post in filtered_posts if post['status'] == status]
            
            return {
                'success': True,
                'posts': filtered_posts,
                'total_posts': len(filtered_posts)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

    @social_ns.doc('create_social_post')
    @social_ns.expect(social_post_model)
    def post(self):
        """Create a new social media post"""
        try:
            data = request.get_json()
            
            new_post = {
                'id': f"post_{uuid.uuid4().hex[:6]}",
                'platform': data['platform'],
                'content': data['content'],
                'media_urls': data.get('media_urls', []),
                'scheduled_time': data.get('scheduled_time'),
                'status': 'scheduled' if data.get('scheduled_time') else 'published',
                'engagement': {
                    'likes': 0,
                    'comments': 0,
                    'shares': 0,
                    'reach': 0
                },
                'created_at': datetime.now().isoformat() + 'Z',
                'published_at': None if data.get('scheduled_time') else datetime.now().isoformat() + 'Z'
            }
            
            recent_posts.append(new_post)
            
            return {
                'success': True,
                'message': 'Post created successfully',
                'post': new_post
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@social_ns.route('/posts/<string:post_id>')
class SocialPost(Resource):
    @social_ns.doc('delete_social_post')
    def delete(self, post_id):
        """Delete a social media post"""
        try:
            global recent_posts
            recent_posts = [post for post in recent_posts if post['id'] != post_id]
            
            return {
                'success': True,
                'message': 'Post deleted successfully'
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@social_ns.route('/analytics')
class SocialAnalytics(Resource):
    @social_ns.doc('get_social_analytics')
    @social_ns.marshal_list_with(analytics_model)
    def get(self):
        """Get social media analytics"""
        try:
            platform = request.args.get('platform')
            date_range = request.args.get('date_range', '30')
            
            analytics_data = platform_analytics
            
            if platform:
                analytics_data = [data for data in analytics_data if data['platform'] == platform]
            
            # Calculate totals
            total_followers = sum(data['followers'] for data in analytics_data)
            total_reach = sum(data['reach'] for data in analytics_data)
            total_engagement = sum(data['likes'] + data['comments'] + data['shares'] for data in analytics_data)
            avg_engagement_rate = sum(data['engagement_rate'] for data in analytics_data) / len(analytics_data) if analytics_data else 0
            
            return {
                'success': True,
                'analytics': analytics_data,
                'summary': {
                    'total_followers': total_followers,
                    'total_reach': total_reach,
                    'total_engagement': total_engagement,
                    'avg_engagement_rate': round(avg_engagement_rate, 2),
                    'platforms_count': len(analytics_data)
                }
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@social_ns.route('/listening')
class SocialListening(Resource):
    @social_ns.doc('get_social_mentions')
    def get(self):
        """Get social media mentions and sentiment analysis"""
        try:
            platform = request.args.get('platform')
            sentiment = request.args.get('sentiment')
            
            filtered_mentions = social_mentions
            
            if platform:
                filtered_mentions = [mention for mention in filtered_mentions if mention['platform'] == platform]
            
            if sentiment:
                filtered_mentions = [mention for mention in filtered_mentions if mention['sentiment'] == sentiment]
            
            # Calculate sentiment distribution
            sentiment_counts = {'positive': 0, 'neutral': 0, 'negative': 0}
            for mention in social_mentions:
                sentiment_counts[mention['sentiment']] += 1
            
            return {
                'success': True,
                'mentions': filtered_mentions,
                'total_mentions': len(filtered_mentions),
                'sentiment_distribution': sentiment_counts,
                'sentiment_score': round((sentiment_counts['positive'] - sentiment_counts['negative']) / len(social_mentions) * 100, 2) if social_mentions else 0
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@social_ns.route('/unified-posting')
class UnifiedPosting(Resource):
    @social_ns.doc('unified_post')
    def post(self):
        """Post to multiple social media platforms simultaneously"""
        try:
            data = request.get_json()
            
            platforms = data.get('platforms', [])
            content = data.get('content', '')
            media_urls = data.get('media_urls', [])
            scheduled_time = data.get('scheduled_time')
            
            created_posts = []
            
            for platform in platforms:
                new_post = {
                    'id': f"post_{uuid.uuid4().hex[:6]}",
                    'platform': platform,
                    'content': content,
                    'media_urls': media_urls,
                    'scheduled_time': scheduled_time,
                    'status': 'scheduled' if scheduled_time else 'published',
                    'engagement': {
                        'likes': 0,
                        'comments': 0,
                        'shares': 0,
                        'reach': 0
                    },
                    'created_at': datetime.now().isoformat() + 'Z',
                    'published_at': None if scheduled_time else datetime.now().isoformat() + 'Z'
                }
                
                recent_posts.append(new_post)
                created_posts.append(new_post)
            
            return {
                'success': True,
                'message': f'Posted to {len(platforms)} platforms successfully',
                'posts': created_posts
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

@social_ns.route('/dashboard')
class SocialDashboard(Resource):
    @social_ns.doc('get_social_dashboard')
    def get(self):
        """Get social media dashboard data"""
        try:
            # Calculate dashboard metrics
            total_followers = sum(acc['followers'] for acc in connected_accounts)
            total_posts = len(recent_posts)
            total_reach = sum(data['reach'] for data in platform_analytics)
            avg_engagement_rate = sum(data['engagement_rate'] for data in platform_analytics) / len(platform_analytics) if platform_analytics else 0
            
            # Recent activity
            recent_activity = [
                {
                    'type': 'post',
                    'message': f'New post published on {post["platform"]}',
                    'timestamp': post['created_at'],
                    'platform': post['platform']
                }
                for post in recent_posts[-5:]  # Last 5 posts
            ]
            
            return {
                'success': True,
                'dashboard': {
                    'connected_accounts': len(connected_accounts),
                    'total_followers': total_followers,
                    'total_posts': total_posts,
                    'total_reach': total_reach,
                    'avg_engagement_rate': round(avg_engagement_rate, 2),
                    'recent_posts': recent_posts[-10:],  # Last 10 posts
                    'platform_analytics': platform_analytics,
                    'recent_activity': recent_activity,
                    'top_performing_post': max(recent_posts, key=lambda x: x['engagement']['likes'] + x['engagement']['comments'] + x['engagement']['shares']) if recent_posts else None
                }
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}, 500

# Register routes with Flask app
def register_social_media_routes(app):
    """Register social media routes with the Flask app"""
    from swagger_config import api
    # Add the namespace to the API instance
    api.add_namespace(social_ns)
    app.register_blueprint(social_media_bp, url_prefix='/api')