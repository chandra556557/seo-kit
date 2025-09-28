import React from 'react';
import { 
  ChartBarIcon, 
  CheckCircleIcon, 
  ExclamationTriangleIcon,
  InformationCircleIcon,
  ArrowPathIcon
} from '@heroicons/react/24/outline';

interface SEOAnalysis {
  overall_score: number;
  scores: {
    title_optimization: number;
    meta_description_score: number;
    keyword_density: number;
    content_length_score: number;
    heading_structure_score: number;
    readability_score: number;
    internal_links_score: number;
    image_optimization_score: number;
  };
  suggestions: string[];
  keyword_analysis: Record<string, any>;
  content_stats: {
    word_count: number;
    character_count: number;
    paragraph_count: number;
    sentence_count: number;
    readability_grade: number;
  };
}

interface SEOScorePanelProps {
  analysis: SEOAnalysis | null;
  isAnalyzing: boolean;
  onReanalyze: () => void;
}

const SEOScorePanel: React.FC<SEOScorePanelProps> = ({ 
  analysis, 
  isAnalyzing, 
  onReanalyze 
}) => {
  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getScoreBg = (score: number) => {
    if (score >= 80) return 'bg-green-100';
    if (score >= 60) return 'bg-yellow-100';
    return 'bg-red-100';
  };

  const getProgressColor = (score: number) => {
    if (score >= 80) return 'bg-green-500';
    if (score >= 60) return 'bg-yellow-500';
    return 'bg-red-500';
  };

  const scoreCategories = [
    { key: 'title_optimization', label: 'Title Optimization', weight: 20 },
    { key: 'meta_description_score', label: 'Meta Description', weight: 15 },
    { key: 'keyword_density', label: 'Keyword Density', weight: 15 },
    { key: 'content_length_score', label: 'Content Length', weight: 10 },
    { key: 'heading_structure_score', label: 'Heading Structure', weight: 15 },
    { key: 'readability_score', label: 'Readability', weight: 10 },
    { key: 'internal_links_score', label: 'Internal Links', weight: 5 },
    { key: 'image_optimization_score', label: 'Image Optimization', weight: 10 }
  ];

  const getSuggestionIcon = (suggestion: string) => {
    if (suggestion.toLowerCase().includes('error') || suggestion.toLowerCase().includes('missing')) {
      return <ExclamationTriangleIcon className="h-4 w-4 text-red-500" />;
    }
    if (suggestion.toLowerCase().includes('consider') || suggestion.toLowerCase().includes('improve')) {
      return <InformationCircleIcon className="h-4 w-4 text-yellow-500" />;
    }
    return <CheckCircleIcon className="h-4 w-4 text-blue-500" />;
  };

  const getPriorityLevel = (suggestion: string) => {
    if (suggestion.toLowerCase().includes('error') || suggestion.toLowerCase().includes('missing')) {
      return 'high';
    }
    if (suggestion.toLowerCase().includes('consider') || suggestion.toLowerCase().includes('improve')) {
      return 'medium';
    }
    return 'low';
  };

  const groupSuggestionsByPriority = (suggestions: string[]) => {
    const grouped = {
      high: [] as string[],
      medium: [] as string[],
      low: [] as string[]
    };

    suggestions.forEach(suggestion => {
      const priority = getPriorityLevel(suggestion);
      grouped[priority].push(suggestion);
    });

    return grouped;
  };

  if (isAnalyzing) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center justify-center py-12">
          <div className="text-center">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-4"></div>
            <p className="text-gray-600">Analyzing SEO performance...</p>
          </div>
        </div>
      </div>
    );
  }

  if (!analysis) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="text-center py-12">
          <ChartBarIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">SEO Analysis</h3>
          <p className="text-gray-500 mb-4">
            Generate or select content to see detailed SEO analysis and optimization suggestions.
          </p>
        </div>
      </div>
    );
  }

  const groupedSuggestions = groupSuggestionsByPriority(analysis.suggestions);

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200">
      {/* Header */}
      <div className="border-b border-gray-200 p-4">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold text-gray-900 flex items-center">
            <ChartBarIcon className="h-5 w-5 mr-2 text-blue-500" />
            SEO Score
          </h2>
          <button
            onClick={onReanalyze}
            className="p-2 text-gray-400 hover:text-gray-600 rounded-md hover:bg-gray-100"
            title="Re-analyze content"
          >
            <ArrowPathIcon className="h-4 w-4" />
          </button>
        </div>
      </div>

      <div className="p-4 space-y-6">
        {/* Overall Score */}
        <div className="text-center">
          <div className={`inline-flex items-center justify-center w-20 h-20 rounded-full ${getScoreBg(analysis.overall_score)} mb-2`}>
            <span className={`text-2xl font-bold ${getScoreColor(analysis.overall_score)}`}>
              {analysis.overall_score}
            </span>
          </div>
          <p className="text-sm text-gray-600">Overall SEO Score</p>
          <div className="w-full bg-gray-200 rounded-full h-2 mt-2">
            <div
              className={`h-2 rounded-full ${getProgressColor(analysis.overall_score)}`}
              style={{ width: `${analysis.overall_score}%` }}
            ></div>
          </div>
        </div>

        {/* Score Breakdown */}
        <div>
          <h3 className="text-sm font-semibold text-gray-900 mb-3">Score Breakdown</h3>
          <div className="space-y-3">
            {scoreCategories.map(category => {
              const score = analysis.scores[category.key as keyof typeof analysis.scores] || 0;
              return (
                <div key={category.key} className="flex items-center justify-between">
                  <div className="flex-1">
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-xs font-medium text-gray-700">
                        {category.label}
                      </span>
                      <span className={`text-xs font-semibold ${getScoreColor(score)}`}>
                        {score}/100
                      </span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-1.5">
                      <div
                        className={`h-1.5 rounded-full ${getProgressColor(score)}`}
                        style={{ width: `${score}%` }}
                      ></div>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Content Statistics */}
        {analysis.content_stats && (
          <div>
            <h3 className="text-sm font-semibold text-gray-900 mb-3">Content Statistics</h3>
            <div className="grid grid-cols-2 gap-3 text-sm">
              <div className="bg-gray-50 p-2 rounded">
                <div className="font-medium text-gray-900">{analysis.content_stats.word_count}</div>
                <div className="text-gray-600">Words</div>
              </div>
              <div className="bg-gray-50 p-2 rounded">
                <div className="font-medium text-gray-900">{analysis.content_stats.paragraph_count}</div>
                <div className="text-gray-600">Paragraphs</div>
              </div>
              <div className="bg-gray-50 p-2 rounded">
                <div className="font-medium text-gray-900">{analysis.content_stats.sentence_count}</div>
                <div className="text-gray-600">Sentences</div>
              </div>
              <div className="bg-gray-50 p-2 rounded">
                <div className="font-medium text-gray-900">{analysis.content_stats.readability_grade}</div>
                <div className="text-gray-600">Grade Level</div>
              </div>
            </div>
          </div>
        )}

        {/* Keyword Analysis */}
        {analysis.keyword_analysis && Object.keys(analysis.keyword_analysis).length > 0 && (
          <div>
            <h3 className="text-sm font-semibold text-gray-900 mb-3">Keyword Analysis</h3>
            <div className="space-y-2">
              {Object.entries(analysis.keyword_analysis).map(([keyword, data]: [string, any]) => (
                <div key={keyword} className="bg-gray-50 p-3 rounded-md">
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-sm font-medium text-gray-900">{keyword}</span>
                    <span className="text-xs text-gray-600">{data.density}% density</span>
                  </div>
                  <div className="flex items-center justify-between text-xs text-gray-600">
                    <span>{data.count} occurrences</span>
                    <span>{data.positions?.length || 0} positions</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Suggestions */}
        <div>
          <h3 className="text-sm font-semibold text-gray-900 mb-3">Optimization Suggestions</h3>
          
          {/* High Priority Suggestions */}
          {groupedSuggestions.high.length > 0 && (
            <div className="mb-4">
              <h4 className="text-xs font-semibold text-red-700 mb-2 uppercase tracking-wide">
                High Priority
              </h4>
              <div className="space-y-2">
                {groupedSuggestions.high.map((suggestion, index) => (
                  <div key={index} className="flex items-start p-2 bg-red-50 border border-red-200 rounded-md">
                    {getSuggestionIcon(suggestion)}
                    <p className="ml-2 text-xs text-gray-700">{suggestion}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Medium Priority Suggestions */}
          {groupedSuggestions.medium.length > 0 && (
            <div className="mb-4">
              <h4 className="text-xs font-semibold text-yellow-700 mb-2 uppercase tracking-wide">
                Medium Priority
              </h4>
              <div className="space-y-2">
                {groupedSuggestions.medium.map((suggestion, index) => (
                  <div key={index} className="flex items-start p-2 bg-yellow-50 border border-yellow-200 rounded-md">
                    {getSuggestionIcon(suggestion)}
                    <p className="ml-2 text-xs text-gray-700">{suggestion}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Low Priority Suggestions */}
          {groupedSuggestions.low.length > 0 && (
            <div>
              <h4 className="text-xs font-semibold text-blue-700 mb-2 uppercase tracking-wide">
                Recommendations
              </h4>
              <div className="space-y-2">
                {groupedSuggestions.low.map((suggestion, index) => (
                  <div key={index} className="flex items-start p-2 bg-blue-50 border border-blue-200 rounded-md">
                    {getSuggestionIcon(suggestion)}
                    <p className="ml-2 text-xs text-gray-700">{suggestion}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {analysis.suggestions.length === 0 && (
            <div className="text-center py-4">
              <CheckCircleIcon className="h-8 w-8 text-green-500 mx-auto mb-2" />
              <p className="text-sm text-gray-600">Great job! No immediate suggestions.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default SEOScorePanel;