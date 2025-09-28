import React, { useState, useEffect } from 'react';
import {
  ChartBarIcon,
  UserGroupIcon,
  HeartIcon,
  ChatBubbleLeftIcon,
  ShareIcon,
  EyeIcon,
  TrendingUpIcon as ArrowTrendingUpIcon,
  TrendingDownIcon as ArrowTrendingDownIcon,
  PlusIcon,
  Cog6ToothIcon,
  PaperAirplaneIcon,
  LinkIcon
} from '@heroicons/react/24/outline';
import AccountConnection from './AccountConnection';
import UnifiedPosting from './UnifiedPosting';

interface ConnectedAccount {
  platform: string;
  connected_at: string;
  expires_at?: string;
  is_valid: boolean;
  scope: string;
  profile?: {
    id: string;
    name: string;
    username?: string;
    profile_image_url?: string;
    followers_count?: number;
    following_count?: number;
  };
}

interface SocialPost {
  id: string;
  platform: string;
  content: string;
  created_at: string;
  engagement: {
    likes: number;
    comments: number;
    shares: number;
    views?: number;
  };
  media_url?: string;
}

interface PlatformAnalytics {
  platform: string;
  followers: number;
  engagement_rate: number;
  posts_count: number;
  reach: number;
  impressions: number;
}

const PLATFORM_CONFIGS = {
  twitter: { name: 'Twitter/X', icon: '𝕏', color: 'bg-black' },
  facebook: { name: 'Facebook', icon: 'f', color: 'bg-blue-600' },
  instagram: { name: 'Instagram', icon: '📷', color: 'bg-gradient-to-r from-purple-500 to-pink-500' },
  linkedin: { name: 'LinkedIn', icon: 'in', color: 'bg-blue-700' },
  youtube: { name: 'YouTube', icon: '▶️', color: 'bg-red-600' },
  tiktok: { name: 'TikTok', icon: '🎵', color: 'bg-black' },
  pinterest: { name: 'Pinterest', icon: '📌', color: 'bg-red-500' }
};

const SocialMediaDashboard: React.FC = () => {
  const [activeTab, setActiveTab] = useState('overview');
  const [connectedAccounts, setConnectedAccounts] = useState<ConnectedAccount[]>([]);
  const [recentPosts, setRecentPosts] = useState<SocialPost[]>([]);
  const [analytics, setAnalytics] = useState<PlatformAnalytics[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      
      // Fetch connected accounts
      const accountsResponse = await fetch('/api/social/accounts?user_id=default_user');
      const accountsData = await accountsResponse.json();
      
      if (accountsResponse.ok) {
        const validAccounts = (accountsData.accounts || []).filter((account: ConnectedAccount) => account.is_valid);
        setConnectedAccounts(validAccounts);
        
        // Fetch profiles and analytics for each connected account
        for (const account of validAccounts) {
          await Promise.all([
            fetchAccountProfile(account.platform),
            fetchPlatformAnalytics(account.platform),
            fetchRecentPosts(account.platform)
          ]);
        }
      }
    } catch (err) {
      setError('Failed to load dashboard data');
      console.error('Dashboard data fetch error:', err);
    } finally {
      setLoading(false);
    }
  };

  const fetchAccountProfile = async (platform: string) => {
    try {
      const response = await fetch(`/api/social/profile/${platform}?user_id=default_user`);
      const data = await response.json();
      
      if (response.ok && data.success) {
        setConnectedAccounts(prev => 
          prev.map(account => 
            account.platform === platform 
              ? { ...account, profile: data.profile }
              : account
          )
        );
      }
    } catch (err) {
      console.error(`Failed to fetch profile for ${platform}:`, err);
    }
  };

  const fetchPlatformAnalytics = async (platform: string) => {
    try {
      const response = await fetch(`/api/social/analytics/${platform}?user_id=default_user`);
      const data = await response.json();
      
      if (response.ok && data.success) {
        setAnalytics(prev => {
          const filtered = prev.filter(a => a.platform !== platform);
          return [...filtered, {
            platform,
            followers: data.analytics.followers_count || 0,
            engagement_rate: data.analytics.engagement_rate || 0,
            posts_count: data.analytics.posts_count || 0,
            reach: data.analytics.reach || 0,
            impressions: data.analytics.impressions || 0
          }];
        });
      }
    } catch (err) {
      console.error(`Failed to fetch analytics for ${platform}:`, err);
    }
  };

  const fetchRecentPosts = async (platform: string) => {
    try {
      const response = await fetch(`/api/social/posts/${platform}?user_id=default_user&limit=5`);
      const data = await response.json();
      
      if (response.ok && data.success) {
        const posts = (data.posts || []).map((post: any) => ({
          id: post.id,
          platform,
          content: post.text || post.caption || '',
          created_at: post.created_at,
          engagement: {
            likes: post.public_metrics?.like_count || post.like_count || 0,
            comments: post.public_metrics?.reply_count || post.comments_count || 0,
            shares: post.public_metrics?.retweet_count || post.shares_count || 0,
            views: post.public_metrics?.impression_count || post.views_count
          },
          media_url: post.media?.[0]?.url || post.media_url
        }));
        
        setRecentPosts(prev => {
          const filtered = prev.filter(p => p.platform !== platform);
          return [...filtered, ...posts].sort((a, b) => 
            new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
          );
        });
      }
    } catch (err) {
      console.error(`Failed to fetch posts for ${platform}:`, err);
    }
  };

  // Calculate total metrics from all platforms
  const getTotalFollowers = () => {
    return connectedAccounts.reduce((total, account) => 
      total + (account.profile?.followers_count || 0), 0
    );
  };

  const getAverageEngagement = () => {
    if (analytics.length === 0) return 0;
    const total = analytics.reduce((sum, platform) => sum + platform.engagement_rate, 0);
    return (total / analytics.length).toFixed(1);
  };

  const getTotalPosts = () => {
    return analytics.reduce((total, platform) => total + platform.posts_count, 0);
  };

  const getTotalReach = () => {
    return analytics.reduce((total, platform) => total + platform.reach, 0);
  };

  const StatCard: React.FC<{ title: string; value: string | number; icon: React.ElementType; color: string; change?: string }> = 
    ({ title, value, icon: Icon, color, change }) => (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm font-medium text-gray-600">{title}</p>
          <p className="text-2xl font-bold text-gray-900">{value}</p>
          {change && (
            <p className={`text-sm ${change.startsWith('+') ? 'text-green-600' : 'text-red-600'}`}>
              {change}
            </p>
          )}
        </div>
        <div className={`p-3 rounded-lg ${color}`}>
          <Icon className="w-6 h-6 text-white" />
        </div>
      </div>
    </div>
  );

  const OverviewTab = () => (
    <div className="space-y-6">
      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Total Followers"
          value={getTotalFollowers().toLocaleString()}
          icon={UserGroupIcon}
          color="bg-blue-500"
          change="+12.5%"
        />
        <StatCard
          title="Connected Accounts"
          value={connectedAccounts.length}
          icon={LinkIcon}
          color="bg-green-500"
          change={`+${connectedAccounts.length}`}
        />
        <StatCard
          title="Total Posts"
          value={getTotalPosts()}
          icon={ShareIcon}
          color="bg-purple-500"
          change="+8"
        />
        <StatCard
          title="Avg Engagement"
          value={`${getAverageEngagement()}%`}
          icon={HeartIcon}
          color="bg-pink-500"
          change="+0.8%"
        />
      </div>

      {/* Connected Accounts Overview */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Connected Accounts</h3>
        {connectedAccounts.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <p className="mb-4">No social media accounts connected yet.</p>
            <button
              onClick={() => setActiveTab('accounts')}
              className="inline-flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              <PlusIcon className="h-4 w-4 mr-2" />
              Connect Your First Account
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {connectedAccounts.map((account) => {
              const config = PLATFORM_CONFIGS[account.platform as keyof typeof PLATFORM_CONFIGS];
              return (
                <div key={account.platform} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex items-center mb-3">
                    <div className={`w-10 h-10 rounded-lg ${config?.color} flex items-center justify-center text-white text-sm font-bold mr-3`}>
                      {config?.icon}
                    </div>
                    <div>
                      <h4 className="font-medium text-gray-900">{config?.name}</h4>
                      <p className="text-sm text-gray-600">
                        @{account.profile?.username || account.profile?.name}
                      </p>
                    </div>
                  </div>
                  <div className="text-sm text-gray-600">
                    <p>{(account.profile?.followers_count || 0).toLocaleString()} followers</p>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Recent Posts */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-gray-900">Recent Posts</h3>
          <button
            onClick={() => setActiveTab('posting')}
            className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            <PaperAirplaneIcon className="w-4 h-4" />
            <span>Create Post</span>
          </button>
        </div>
        <div className="space-y-4">
          {recentPosts.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              <p>No recent posts found. Start posting to see your content here!</p>
            </div>
          ) : (
            recentPosts.slice(0, 5).map((post) => {
              const config = PLATFORM_CONFIGS[post.platform as keyof typeof PLATFORM_CONFIGS];
              return (
                <div key={post.id} className="flex items-start p-4 border border-gray-200 rounded-lg">
                  <div className={`w-8 h-8 rounded ${config?.color} flex items-center justify-center text-white text-xs font-bold mr-3 mt-1`}>
                    {config?.icon}
                  </div>
                  <div className="flex-1">
                    <div className="flex items-center justify-between mb-2">
                      <p className="font-medium text-gray-900">{config?.name}</p>
                      <p className="text-xs text-gray-500">
                        {new Date(post.created_at).toLocaleDateString()}
                      </p>
                    </div>
                    <p className="text-sm text-gray-600 mb-3">{post.content}</p>
                    <div className="flex space-x-4 text-sm text-gray-600">
                      <span className="flex items-center">
                        <HeartIcon className="w-4 h-4 mr-1" />
                        {post.engagement.likes}
                      </span>
                      <span className="flex items-center">
                        <ChatBubbleLeftIcon className="w-4 h-4 mr-1" />
                        {post.engagement.comments}
                      </span>
                      <span className="flex items-center">
                        <ShareIcon className="w-4 h-4 mr-1" />
                        {post.engagement.shares}
                      </span>
                      {post.engagement.views && (
                        <span className="flex items-center">
                          <EyeIcon className="w-4 h-4 mr-1" />
                          {post.engagement.views}
                        </span>
                      )}
                    </div>
                  </div>
                </div>
              );
            })
          )}
        </div>
      </div>
    </div>
  );

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
        <span className="ml-4 text-gray-600">Loading dashboard...</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-6">
        <div className="text-red-700">
          <h3 className="font-medium mb-2">Error Loading Dashboard</h3>
          <p>{error}</p>
          <button
            onClick={fetchDashboardData}
            className="mt-4 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Social Media Management</h1>
          <p className="text-gray-600">Manage your social media presence across all platforms</p>
        </div>
      </div>

      {/* Tab Navigation */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-8">
          {[
            { id: 'overview', name: 'Overview', icon: ChartBarIcon },
            { id: 'accounts', name: 'Accounts', icon: UserGroupIcon },
            { id: 'posting', name: 'Create Post', icon: PaperAirplaneIcon },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center space-x-2 py-2 px-1 border-b-2 font-medium text-sm ${
                activeTab === tab.id
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <tab.icon className="w-4 h-4" />
              <span>{tab.name}</span>
            </button>
          ))}
        </nav>
      </div>

      {/* Tab Content */}
      {activeTab === 'overview' && <OverviewTab />}
      {activeTab === 'accounts' && <AccountConnection />}
      {activeTab === 'posting' && <UnifiedPosting />}
    </div>
  );
};

export default SocialMediaDashboard;