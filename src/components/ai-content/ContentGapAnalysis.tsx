import React, { useState, useEffect } from 'react';
import {
  MagnifyingGlassIcon,
  ChartBarIcon,
  LightBulbIcon,
  ArrowTrendingUpIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
  ClockIcon,
  TagIcon,
  DocumentTextIcon,
  GlobeAltIcon
} from '@heroicons/react/24/outline';

interface ContentGap {
  id: string;
  type: 'topic' | 'content_type' | 'keyword';
  title: string;
  description: string;
  priority_score: number;
  opportunity_size: string;
  difficulty: string;
  suggested_keywords: string[];
  competitor_coverage: number;
  search_volume?: number;
  content_type?: string;
  target_audience?: string;
  estimated_traffic?: number;
  created_at: string;
}

interface ContentGapAnalysisProps {
  domain?: string;
  competitors?: string[];
  onGenerateContent?: (gap: ContentGap) => void;
}

const ContentGapAnalysis: React.FC<ContentGapAnalysisProps> = ({
  domain = '',
  competitors = [],
  onGenerateContent
}) => {
  const [gaps, setGaps] = useState<ContentGap[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedType, setSelectedType] = useState<string>('all');
  const [sortBy, setSortBy] = useState<string>('priority');

  const fetchContentGaps = async () => {
    if (!domain) return;

    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/content-generation/gaps', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          domain,
          competitors: competitors.length > 0 ? competitors : ['competitor1.com', 'competitor2.com']
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to analyze content gaps');
      }

      const data = await response.json();
      setGaps(data.gaps || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (domain) {
      fetchContentGaps();
    }
  }, [domain]);

  const getPriorityColor = (score: number) => {
    if (score >= 80) return 'text-red-600 bg-red-100';
    if (score >= 60) return 'text-orange-600 bg-orange-100';
    if (score >= 40) return 'text-yellow-600 bg-yellow-100';
    return 'text-green-600 bg-green-100';
  };

  const getPriorityLabel = (score: number) => {
    if (score >= 80) return 'Critical';
    if (score >= 60) return 'High';
    if (score >= 40) return 'Medium';
    return 'Low';
  };

  const getDifficultyColor = (difficulty: string) => {
    switch (difficulty.toLowerCase()) {
      case 'easy': return 'text-green-600 bg-green-100';
      case 'medium': return 'text-yellow-600 bg-yellow-100';
      case 'hard': return 'text-red-600 bg-red-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  const getTypeIcon = (type: string) => {
    switch (type) {
      case 'topic': return <LightBulbIcon className="h-4 w-4" />;
      case 'content_type': return <DocumentTextIcon className="h-4 w-4" />;
      case 'keyword': return <TagIcon className="h-4 w-4" />;
      default: return <MagnifyingGlassIcon className="h-4 w-4" />;
    }
  };

  const filteredAndSortedGaps = gaps
    .filter(gap => selectedType === 'all' || gap.type === selectedType)
    .sort((a, b) => {
      switch (sortBy) {
        case 'priority':
          return b.priority_score - a.priority_score;
        case 'traffic':
          return (b.estimated_traffic || 0) - (a.estimated_traffic || 0);
        case 'difficulty':
          const difficultyOrder = { easy: 1, medium: 2, hard: 3 };
          return (difficultyOrder[a.difficulty.toLowerCase() as keyof typeof difficultyOrder] || 2) - 
                 (difficultyOrder[b.difficulty.toLowerCase() as keyof typeof difficultyOrder] || 2);
        default:
          return 0;
      }
    });

  const gapTypeStats = gaps.reduce((acc, gap) => {
    acc[gap.type] = (acc[gap.type] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center justify-center py-12">
          <div className="text-center">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-4"></div>
            <p className="text-gray-600">Analyzing content gaps...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="text-center py-12">
          <ExclamationTriangleIcon className="h-12 w-12 text-red-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">Analysis Failed</h3>
          <p className="text-gray-500 mb-4">{error}</p>
          <button
            onClick={fetchContentGaps}
            className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
          >
            Retry Analysis
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200">
      {/* Header */}
      <div className="border-b border-gray-200 p-4">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-gray-900 flex items-center">
            <MagnifyingGlassIcon className="h-5 w-5 mr-2 text-blue-500" />
            Content Gap Analysis
          </h2>
          <button
            onClick={fetchContentGaps}
            className="px-3 py-1.5 text-sm bg-blue-600 text-white rounded-md hover:bg-blue-700"
          >
            Refresh Analysis
          </button>
        </div>

        {/* Stats Overview */}
        <div className="grid grid-cols-4 gap-4 mb-4">
          <div className="bg-blue-50 p-3 rounded-lg">
            <div className="text-2xl font-bold text-blue-600">{gaps.length}</div>
            <div className="text-sm text-blue-700">Total Gaps</div>
          </div>
          <div className="bg-red-50 p-3 rounded-lg">
            <div className="text-2xl font-bold text-red-600">
              {gaps.filter(g => g.priority_score >= 80).length}
            </div>
            <div className="text-sm text-red-700">Critical</div>
          </div>
          <div className="bg-orange-50 p-3 rounded-lg">
            <div className="text-2xl font-bold text-orange-600">
              {gaps.filter(g => g.priority_score >= 60 && g.priority_score < 80).length}
            </div>
            <div className="text-sm text-orange-700">High Priority</div>
          </div>
          <div className="bg-green-50 p-3 rounded-lg">
            <div className="text-2xl font-bold text-green-600">
              {gaps.filter(g => g.difficulty.toLowerCase() === 'easy').length}
            </div>
            <div className="text-sm text-green-700">Easy Wins</div>
          </div>
        </div>

        {/* Filters */}
        <div className="flex items-center space-x-4">
          <div>
            <label className="text-sm font-medium text-gray-700 mr-2">Type:</label>
            <select
              value={selectedType}
              onChange={(e) => setSelectedType(e.target.value)}
              className="text-sm border border-gray-300 rounded-md px-2 py-1"
            >
              <option value="all">All Types</option>
              <option value="topic">Topics ({gapTypeStats.topic || 0})</option>
              <option value="content_type">Content Types ({gapTypeStats.content_type || 0})</option>
              <option value="keyword">Keywords ({gapTypeStats.keyword || 0})</option>
            </select>
          </div>
          <div>
            <label className="text-sm font-medium text-gray-700 mr-2">Sort by:</label>
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              className="text-sm border border-gray-300 rounded-md px-2 py-1"
            >
              <option value="priority">Priority Score</option>
              <option value="traffic">Estimated Traffic</option>
              <option value="difficulty">Difficulty</option>
            </select>
          </div>
        </div>
      </div>

      {/* Content Gaps List */}
      <div className="p-4">
        {filteredAndSortedGaps.length === 0 ? (
          <div className="text-center py-12">
            <CheckCircleIcon className="h-12 w-12 text-green-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No Content Gaps Found</h3>
            <p className="text-gray-500">
              {domain ? 'Your content strategy appears comprehensive!' : 'Enter a domain to analyze content gaps.'}
            </p>
          </div>
        ) : (
          <div className="space-y-4">
            {filteredAndSortedGaps.map((gap) => (
              <div key={gap.id} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
                <div className="flex items-start justify-between mb-3">
                  <div className="flex items-start space-x-3">
                    <div className="flex-shrink-0 mt-1">
                      {getTypeIcon(gap.type)}
                    </div>
                    <div>
                      <h3 className="text-lg font-semibold text-gray-900 mb-1">{gap.title}</h3>
                      <p className="text-gray-600 text-sm mb-2">{gap.description}</p>
                      
                      {/* Metadata */}
                      <div className="flex items-center space-x-4 text-xs text-gray-500">
                        <span className="flex items-center">
                          <ClockIcon className="h-3 w-3 mr-1" />
                          {new Date(gap.created_at).toLocaleDateString()}
                        </span>
                        {gap.search_volume && (
                          <span className="flex items-center">
                            <ChartBarIcon className="h-3 w-3 mr-1" />
                            {gap.search_volume.toLocaleString()} searches/month
                          </span>
                        )}
                        {gap.estimated_traffic && (
                          <span className="flex items-center">
                            <ArrowTrendingUpIcon className="h-3 w-3 mr-1" />
                            ~{gap.estimated_traffic} potential traffic
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                  
                  <div className="flex items-center space-x-2">
                    <span className={`px-2 py-1 text-xs font-medium rounded-full ${getPriorityColor(gap.priority_score)}`}>
                      {getPriorityLabel(gap.priority_score)}
                    </span>
                    <span className={`px-2 py-1 text-xs font-medium rounded-full ${getDifficultyColor(gap.difficulty)}`}>
                      {gap.difficulty}
                    </span>
                  </div>
                </div>

                {/* Keywords */}
                {gap.suggested_keywords.length > 0 && (
                  <div className="mb-3">
                    <h4 className="text-sm font-medium text-gray-700 mb-2">Suggested Keywords:</h4>
                    <div className="flex flex-wrap gap-1">
                      {gap.suggested_keywords.slice(0, 8).map((keyword, index) => (
                        <span
                          key={index}
                          className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-md"
                        >
                          {keyword}
                        </span>
                      ))}
                      {gap.suggested_keywords.length > 8 && (
                        <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded-md">
                          +{gap.suggested_keywords.length - 8} more
                        </span>
                      )}
                    </div>
                  </div>
                )}

                {/* Metrics */}
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-4 text-sm text-gray-600">
                    <div className="flex items-center">
                      <span className="font-medium">Opportunity:</span>
                      <span className="ml-1 capitalize">{gap.opportunity_size}</span>
                    </div>
                    <div className="flex items-center">
                      <span className="font-medium">Competitor Coverage:</span>
                      <span className="ml-1">{gap.competitor_coverage}%</span>
                    </div>
                    {gap.content_type && (
                      <div className="flex items-center">
                        <span className="font-medium">Type:</span>
                        <span className="ml-1 capitalize">{gap.content_type}</span>
                      </div>
                    )}
                  </div>
                  
                  {onGenerateContent && (
                    <button
                      onClick={() => onGenerateContent(gap)}
                      className="px-3 py-1.5 bg-green-600 text-white text-sm rounded-md hover:bg-green-700 flex items-center"
                    >
                      <DocumentTextIcon className="h-4 w-4 mr-1" />
                      Generate Content
                    </button>
                  )}
                </div>

                {/* Progress Bar for Priority */}
                <div className="mt-3">
                  <div className="flex items-center justify-between text-xs text-gray-500 mb-1">
                    <span>Priority Score</span>
                    <span>{gap.priority_score}/100</span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-1.5">
                    <div
                      className={`h-1.5 rounded-full ${
                        gap.priority_score >= 80 ? 'bg-red-500' :
                        gap.priority_score >= 60 ? 'bg-orange-500' :
                        gap.priority_score >= 40 ? 'bg-yellow-500' : 'bg-green-500'
                      }`}
                      style={{ width: `${gap.priority_score}%` }}
                    ></div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default ContentGapAnalysis;