import React, { useState } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { Search, TrendingUp } from 'lucide-react';
import { apiService, KeywordData } from '../services/api';

const KeywordResearch: React.FC = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedKeyword, setSelectedKeyword] = useState<KeywordData | null>(null);
  const [keywords, setKeywords] = useState<KeywordData[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  React.useEffect(() => {
    loadKeywords();
  }, []);

  const loadKeywords = async () => {
    try {
      const response = await apiService.getKeywordsList();
      // Ensure response is an array before setting state
      if (Array.isArray(response)) {
        setKeywords(response);
      } else {
        console.error('Expected an array but got:', response);
        setKeywords([]);
      }
    } catch (err) {
      console.error('Failed to load keywords:', err);
      setError('Failed to load keywords. Please try again later.');
      setKeywords([]);
    }
  };

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;

    console.log('Starting keyword search for:', searchQuery.trim());
    setLoading(true);
    setError(null);

    try {
      console.log('Calling apiService.researchKeyword...');
      const keywordData = await apiService.researchKeyword(searchQuery.trim());
      console.log('Received keyword data:', keywordData);
      
      // Add to keywords list if not already present
      setKeywords(prev => {
        const exists = prev.some(k => k.keyword === keywordData.keyword);
        if (exists) return prev;
        return [keywordData, ...prev];
      });
      
      setSelectedKeyword(keywordData);
      setSearchQuery('');
      console.log('Keyword search completed successfully');
    } catch (err) {
      console.error('Keyword search error:', err);
      setError(err instanceof Error ? err.message : 'Failed to research keyword');
    } finally {
      setLoading(false);
    }
  };

  const getDifficultyColor = (difficulty: number) => {
    if (difficulty >= 80) return 'text-red-600 bg-red-100';
    if (difficulty >= 60) return 'text-amber-600 bg-amber-100';
    if (difficulty >= 40) return 'text-yellow-600 bg-yellow-100';
    return 'text-green-600 bg-green-100';
  };

  const getDifficultyLabel = (difficulty: number) => {
    if (difficulty >= 80) return 'Very Hard';
    if (difficulty >= 60) return 'Hard';
    if (difficulty >= 40) return 'Medium';
    return 'Easy';
  };

  const formatNumber = (num: number) => {
    if (num >= 1000000) return `${(num / 1000000).toFixed(1)}M`;
    if (num >= 1000) return `${(num / 1000).toFixed(1)}K`;
    return num.toString();
  };

  const trendData = selectedKeyword?.trend.map((value, index) => ({
    month: `Month ${index + 1}`,
    value
  })) || [];

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-lg shadow-sm p-6">
        <h2 className="text-2xl font-semibold text-gray-900 mb-6">Keyword Research</h2>
        
        <form onSubmit={handleSearch} className="mb-6">
          {error && (
            <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg text-red-700">
              {error}
            </div>
          )}
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Enter keywords to research..."
              className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
            <button
              type="submit"
              disabled={loading || !searchQuery.trim()}
              className="absolute right-2 top-1/2 transform -translate-y-1/2 bg-blue-600 text-white px-4 py-1.5 rounded-md hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? 'Searching...' : 'Search'}
            </button>
          </div>
        </form>

        {keywords.length === 0 && !loading && (
          <div className="text-center py-8 text-gray-500">
            <Search className="w-12 h-12 mx-auto mb-4 text-gray-300" />
            <p>No keywords researched yet. Start by searching for a keyword above.</p>
          </div>
        )}

        {keywords.length > 0 && (
          <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="text-left py-3 px-4 font-medium text-gray-900">Keyword</th>
                <th className="text-left py-3 px-4 font-medium text-gray-900">Volume</th>
                <th className="text-left py-3 px-4 font-medium text-gray-900">Difficulty</th>
                <th className="text-left py-3 px-4 font-medium text-gray-900">CPC</th>
                <th className="text-left py-3 px-4 font-medium text-gray-900">Trend</th>
              </tr>
            </thead>
            <tbody>
              {keywords.map((keyword, index) => (
                <tr
                  key={index}
                  className={`border-b border-gray-100 hover:bg-gray-50 cursor-pointer transition-colors ${
                    selectedKeyword?.keyword === keyword.keyword ? 'bg-blue-50' : ''
                  }`}
                  onClick={() => setSelectedKeyword(keyword)}
                >
                  <td className="py-4 px-4">
                    <div className="font-medium text-gray-900">{keyword.keyword}</div>
                  </td>
                  <td className="py-4 px-4 text-gray-600">
                    {formatNumber(keyword.volume)}
                  </td>
                  <td className="py-4 px-4">
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getDifficultyColor(keyword.difficulty)}`}>
                      {getDifficultyLabel(keyword.difficulty)} ({keyword.difficulty})
                    </span>
                  </td>
                  <td className="py-4 px-4 text-gray-600">
                    ${keyword.cpc.toFixed(2)}
                  </td>
                  <td className="py-4 px-4">
                    <div className="flex items-center space-x-2">
                      <TrendingUp className="w-4 h-4 text-green-500" />
                      <span className="text-sm text-gray-600">+{keyword.trend[keyword.trend.length - 1] - keyword.trend[0]}%</span>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          </div>
        )}
      </div>

      {selectedKeyword && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="bg-white rounded-lg shadow-sm p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Keyword Details: {selectedKeyword.keyword}</h3>
            <div className="space-y-4">
              <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                <span className="text-gray-600">Search Volume</span>
                <span className="font-semibold">{formatNumber(selectedKeyword.volume)}/month</span>
              </div>
              <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                <span className="text-gray-600">Keyword Difficulty</span>
                <span className={`font-semibold ${getDifficultyColor(selectedKeyword.difficulty).split(' ')[0]}`}>
                  {selectedKeyword.difficulty}/100
                </span>
              </div>
              <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                <span className="text-gray-600">Cost Per Click</span>
                <span className="font-semibold">${selectedKeyword.cpc.toFixed(2)}</span>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-sm p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Search Trend</h3>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={trendData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="month" />
                  <YAxis />
                  <Tooltip />
                  <Line type="monotone" dataKey="value" stroke="#2563eb" strokeWidth={2} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="lg:col-span-2 bg-white rounded-lg shadow-sm p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Related Keywords</h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
              {selectedKeyword.related_keywords.map((relatedKeyword, index) => (
                <div key={index} className="p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors cursor-pointer">
                  <span className="text-sm text-gray-700">{relatedKeyword}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default KeywordResearch;