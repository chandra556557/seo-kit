import React, { useState } from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, BarChart, Bar, XAxis, YAxis, CartesianGrid, Legend } from 'recharts';
import { 
  ExclamationTriangleIcon, 
  ExclamationCircleIcon, 
  InformationCircleIcon,
  MagnifyingGlassIcon,
  CheckCircleIcon,
  ClockIcon,
  ShieldCheckIcon,
  DevicePhoneMobileIcon,
  ChartBarIcon,
  LightBulbIcon,
  ArrowTrendingUpIcon
} from '@heroicons/react/24/outline';
import { apiService, SiteAuditData } from '../services/api';

const SiteAudit: React.FC = () => {
  const [siteUrl, setSiteUrl] = useState('');
  const [auditData, setAuditData] = useState<SiteAuditData | null>(null);
  const [auditHistory, setAuditHistory] = useState<SiteAuditData[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string>('all');
  const [selectedPriority, setSelectedPriority] = useState<string>('all');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'overview' | 'issues' | 'recommendations' | 'history'>('overview');
  const [selectedHistoryItems, setSelectedHistoryItems] = useState<SiteAuditData[]>([]);
  const [showComparison, setShowComparison] = useState(false);

  React.useEffect(() => {
    loadAuditHistory();
  }, []);

  const loadAuditHistory = async () => {
    try {
      const history = await apiService.getAuditHistory();
      setAuditHistory(history);
      if (history.length > 0) {
        setAuditData(history[0]);
      }
    } catch (err) {
      console.error('Failed to load audit history:', err);
    }
  };

  const handleAudit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!siteUrl.trim()) return;

    setLoading(true);
    setError(null);

    try {
      const auditResult = await apiService.auditSite(siteUrl.trim());
      setAuditData(auditResult);
      setAuditHistory(prev => [auditResult, ...prev]);
      setSiteUrl('');
      setActiveTab('overview');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to audit site');
    } finally {
      setLoading(false);
    }
  };

  const handleCompareAudits = (audits: SiteAuditData[]) => {
    setSelectedHistoryItems(audits);
    setShowComparison(true);
    setActiveTab('history');
  };

  const getScoreTrend = (audits: SiteAuditData[]) => {
    return audits.map((audit, index) => ({
      audit: `Audit ${audits.length - index}`,
      score: audit.health_score,
      date: new Date().toLocaleDateString(), // In real app, use audit.created_at
      errors: audit.errors,
      warnings: audit.warnings,
      notices: audit.notices
    }));
  };

  const getIssueIcon = (type: 'error' | 'warning' | 'notice') => {
    switch (type) {
      case 'error':
        return <ExclamationCircleIcon className="w-5 h-5 text-red-500" />;
      case 'warning':
        return <ExclamationTriangleIcon className="w-5 h-5 text-amber-500" />;
      case 'notice':
        return <InformationCircleIcon className="w-5 h-5 text-blue-500" />;
      default:
        return null;
    }
  };

  const getPriorityIcon = (priority: string) => {
    switch (priority) {
      case 'high':
        return <ExclamationCircleIcon className="w-4 h-4 text-red-500" />;
      case 'medium':
        return <ExclamationTriangleIcon className="w-4 h-4 text-amber-500" />;
      case 'low':
        return <InformationCircleIcon className="w-4 h-4 text-blue-500" />;
      default:
        return null;
    }
  };

  const getIssueColor = (type: 'error' | 'warning' | 'notice') => {
    switch (type) {
      case 'error':
        return 'border-red-200 bg-red-50';
      case 'warning':
        return 'border-amber-200 bg-amber-50';
      case 'notice':
        return 'border-blue-200 bg-blue-50';
      default:
        return 'border-gray-200 bg-gray-50';
    }
  };

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high':
        return 'bg-red-100 text-red-800 border-red-200';
      case 'medium':
        return 'bg-amber-100 text-amber-800 border-amber-200';
      case 'low':
        return 'bg-blue-100 text-blue-800 border-blue-200';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  const getHealthScoreColor = (score: number) => {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getHealthScoreGradient = (score: number) => {
    if (score >= 80) return 'from-green-400 to-green-600';
    if (score >= 60) return 'from-yellow-400 to-yellow-600';
    return 'from-red-400 to-red-600';
  };

  const pieData = auditData ? [
    { name: 'Errors', value: auditData.errors, color: '#dc2626' },
    { name: 'Warnings', value: auditData.warnings, color: '#d97706' },
    { name: 'Notices', value: auditData.notices, color: '#2563eb' },
  ] : [];

  const categoryData = auditData ? 
    Object.entries(
      auditData.issues.reduce((acc, issue) => {
        acc[issue.category] = (acc[issue.category] || 0) + 1;
        return acc;
      }, {} as Record<string, number>)
    ).map(([category, count]) => ({ category, count }))
    : [];

  const categories = auditData ? ['all', ...Array.from(new Set(auditData.issues.map(issue => issue.category)))] : ['all'];
  const priorities = ['all', 'high', 'medium', 'low'];

  const filteredIssues = auditData?.issues.filter(issue => {
    const categoryMatch = selectedCategory === 'all' || issue.category === selectedCategory;
    const priorityMatch = selectedPriority === 'all' || issue.priority === selectedPriority;
    return categoryMatch && priorityMatch;
  }) || [];

  const getCategoryIcon = (category: string) => {
    switch (category.toLowerCase()) {
      case 'performance':
        return <ChartBarIcon className="w-5 h-5" />;
      case 'security':
        return <ShieldCheckIcon className="w-5 h-5" />;
      case 'mobile':
        return <DevicePhoneMobileIcon className="w-5 h-5" />;
      case 'technical seo':
        return <MagnifyingGlassIcon className="w-5 h-5" />;
      default:
        return <InformationCircleIcon className="w-5 h-5" />;
    }
  };

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-lg shadow-sm p-6">
        <h2 className="text-2xl font-semibold text-gray-900 mb-6">Site Audit</h2>
        
        <form onSubmit={handleAudit} className="mb-6">
          {error && (
            <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg text-red-700">
              {error}
            </div>
          )}
          <div className="relative">
            <MagnifyingGlassIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="url"
              value={siteUrl}
              onChange={(e) => setSiteUrl(e.target.value)}
              placeholder="Enter website URL to audit..."
              className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
            <button
              type="submit"
              disabled={loading || !siteUrl.trim()}
              className="absolute right-2 top-1/2 transform -translate-y-1/2 bg-blue-600 text-white px-4 py-1.5 rounded-md hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? (
                <div className="flex items-center space-x-2">
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                  <span>Auditing...</span>
                </div>
              ) : (
                'Start Audit'
              )}
            </button>
          </div>
        </form>

        {!auditData && !loading && (
          <div className="text-center py-12 text-gray-500">
            <MagnifyingGlassIcon className="w-16 h-16 mx-auto mb-4 text-gray-300" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No site audits performed yet</h3>
            <p>Enter a URL above to start auditing and get comprehensive SEO insights.</p>
          </div>
        )}

        {auditData && (
          <>
            {/* Enhanced Overview Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4 mb-8">
              <div className="lg:col-span-2 bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg p-6 border border-blue-100">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-blue-600 font-medium mb-1">Overall Health Score</p>
                    <p className={`text-4xl font-bold ${getHealthScoreColor(auditData.health_score)}`}>
                      {auditData.health_score}/100
                    </p>
                    <div className="mt-3 w-full bg-gray-200 rounded-full h-2">
                      <div 
                        className={`h-2 rounded-full bg-gradient-to-r ${getHealthScoreGradient(auditData.health_score)}`}
                        style={{ width: `${auditData.health_score}%` }}
                      ></div>
                    </div>
                  </div>
                  <CheckCircleIcon className={`w-12 h-12 ${getHealthScoreColor(auditData.health_score)}`} />
                </div>
              </div>

              <div className="bg-gray-50 rounded-lg p-4 border border-gray-200">
                <div className="flex items-center space-x-3">
                  <MagnifyingGlassIcon className="w-8 h-8 text-gray-600" />
                  <div>
                    <p className="text-sm text-gray-600 font-medium">Pages Crawled</p>
                    <p className="text-2xl font-bold text-gray-900">{auditData.crawled_pages}</p>
                  </div>
                </div>
              </div>

              <div className="bg-red-50 rounded-lg p-4 border border-red-200">
                <div className="flex items-center space-x-3">
                  <ExclamationCircleIcon className="w-8 h-8 text-red-600" />
                  <div>
                    <p className="text-sm text-red-600 font-medium">Errors</p>
                    <p className="text-2xl font-bold text-red-700">{auditData.errors}</p>
                  </div>
                </div>
              </div>

              <div className="bg-amber-50 rounded-lg p-4 border border-amber-200">
                <div className="flex items-center space-x-3">
                  <ExclamationTriangleIcon className="w-8 h-8 text-amber-600" />
                  <div>
                    <p className="text-sm text-amber-600 font-medium">Warnings</p>
                    <p className="text-2xl font-bold text-amber-700">{auditData.warnings}</p>
                  </div>
                </div>
              </div>
            </div>

            {/* Performance Metrics */}
            {auditData.load_time && (
              <div className="bg-gradient-to-r from-purple-50 to-pink-50 rounded-lg p-6 mb-8 border border-purple-100">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-4">
                    <ClockIcon className="w-8 h-8 text-purple-600" />
                    <div>
                      <h3 className="text-lg font-semibold text-gray-900">Performance Metrics</h3>
                      <p className="text-sm text-gray-600">Page load time and performance indicators</p>
                    </div>
                  </div>
                  <div className="text-right">
                    <p className="text-sm text-purple-600 font-medium">Load Time</p>
                    <p className={`text-2xl font-bold ${auditData.load_time > 3 ? 'text-red-600' : auditData.load_time > 2 ? 'text-amber-600' : 'text-green-600'}`}>
                      {auditData.load_time}s
                    </p>
                  </div>
                </div>
              </div>
            )}

            {/* Tab Navigation */}
            <div className="border-b border-gray-200 mb-6">
              <nav className="-mb-px flex space-x-8">
                {[
                  { id: 'overview', label: 'Overview', icon: ChartBarIcon },
                  { id: 'issues', label: 'Issues', icon: ExclamationTriangleIcon },
                  { id: 'recommendations', label: 'Recommendations', icon: LightBulbIcon },
                  { id: 'history', label: 'History & Comparison', icon: ArrowTrendingUpIcon }
                ].map((tab) => (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id as any)}
                    className={`flex items-center space-x-2 py-2 px-1 border-b-2 font-medium text-sm ${
                      activeTab === tab.id
                        ? 'border-blue-500 text-blue-600'
                        : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                    }`}
                  >
                    <tab.icon className="w-4 h-4" />
                    <span>{tab.label}</span>
                  </button>
                ))}
              </nav>
            </div>

            {/* Tab Content */}
            {activeTab === 'overview' && (
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Issues Breakdown Pie Chart */}
                <div className="bg-white rounded-lg border border-gray-200 p-6">
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">Issues Breakdown</h3>
                  <div className="h-64">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={pieData}
                          cx="50%"
                          cy="50%"
                          labelLine={false}
                          outerRadius={80}
                          fill="#8884d8"
                          dataKey="value"
                          label={({ name, value }) => value > 0 ? `${name}: ${value}` : ''}
                        >
                          {pieData.map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={entry.color} />
                          ))}
                        </Pie>
                        <Tooltip />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                  
                  <div className="mt-6 space-y-3">
                    {pieData.map((item) => (
                      <div key={item.name} className="flex items-center justify-between">
                        <div className="flex items-center space-x-2">
                          <div 
                            className="w-3 h-3 rounded-full" 
                            style={{ backgroundColor: item.color }}
                          />
                          <span className="text-sm text-gray-600">{item.name}</span>
                        </div>
                        <span className="font-medium">{item.value}</span>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Category Breakdown Bar Chart */}
                <div className="bg-white rounded-lg border border-gray-200 p-6">
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">Issues by Category</h3>
                  <div className="h-64">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={categoryData}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis 
                          dataKey="category" 
                          angle={-45}
                          textAnchor="end"
                          height={80}
                          fontSize={12}
                        />
                        <YAxis />
                        <Tooltip />
                        <Bar dataKey="count" fill="#3b82f6" />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              </div>
            )}

            {activeTab === 'issues' && (
              <div>
                {/* Filters */}
                <div className="mb-6 flex flex-wrap gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Filter by Category</label>
                    <div className="flex flex-wrap gap-2">
                      {categories.map((category) => (
                        <button
                          key={category}
                          onClick={() => setSelectedCategory(category)}
                          className={`flex items-center space-x-2 px-3 py-1.5 text-sm font-medium rounded-full transition-colors ${
                            selectedCategory === category
                              ? 'bg-blue-100 text-blue-700 border border-blue-200'
                              : 'bg-gray-100 text-gray-600 hover:bg-gray-200 border border-gray-200'
                          }`}
                        >
                          {category !== 'all' && getCategoryIcon(category)}
                          <span>{category === 'all' ? 'All Categories' : category}</span>
                        </button>
                      ))}
                    </div>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Filter by Priority</label>
                    <div className="flex flex-wrap gap-2">
                      {priorities.map((priority) => (
                        <button
                          key={priority}
                          onClick={() => setSelectedPriority(priority)}
                          className={`flex items-center space-x-2 px-3 py-1.5 text-sm font-medium rounded-full transition-colors ${
                            selectedPriority === priority
                              ? 'bg-blue-100 text-blue-700 border border-blue-200'
                              : 'bg-gray-100 text-gray-600 hover:bg-gray-200 border border-gray-200'
                          }`}
                        >
                          {priority !== 'all' && getPriorityIcon(priority)}
                          <span>{priority === 'all' ? 'All Priorities' : priority.charAt(0).toUpperCase() + priority.slice(1)}</span>
                        </button>
                      ))}
                    </div>
                  </div>
                </div>

                {/* Issues List */}
                <div className="space-y-4">
                  {filteredIssues.length === 0 ? (
                    <div className="text-center py-8 text-gray-500">
                      <CheckCircleIcon className="w-12 h-12 mx-auto mb-4 text-green-400" />
                      <p>No issues found with the current filters.</p>
                    </div>
                  ) : (
                    filteredIssues.map((issue, index) => (
                      <div key={index} className={`border rounded-lg p-6 ${getIssueColor(issue.type)} transition-all hover:shadow-md`}>
                        <div className="flex items-start space-x-4">
                          {getIssueIcon(issue.type)}
                          <div className="flex-1">
                            <div className="flex items-center justify-between mb-2">
                              <h4 className="font-semibold text-gray-900">{issue.title}</h4>
                              <div className="flex items-center space-x-2">
                                {issue.priority && (
                                  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${getPriorityColor(issue.priority)}`}>
                                    {getPriorityIcon(issue.priority)}
                                    <span className="ml-1">{issue.priority.charAt(0).toUpperCase() + issue.priority.slice(1)}</span>
                                  </span>
                                )}
                                {issue.count && (
                                  <span className="bg-white px-2 py-1 rounded-full text-sm font-medium text-gray-700 border">
                                    {issue.count} instances
                                  </span>
                                )}
                              </div>
                            </div>
                            <p className="text-sm text-gray-700 mb-3">{issue.description}</p>
                            {issue.recommendation && (
                              <div className="bg-white bg-opacity-50 rounded-md p-3 border border-white border-opacity-50">
                                <div className="flex items-start space-x-2">
                                  <LightBulbIcon className="w-4 h-4 text-blue-600 mt-0.5 flex-shrink-0" />
                                  <p className="text-sm text-gray-800 font-medium">{issue.recommendation}</p>
                                </div>
                              </div>
                            )}
                            {issue.url && (
                              <p className="text-xs text-gray-500 mt-3 font-mono bg-white bg-opacity-50 p-2 rounded border border-white border-opacity-50">
                                {issue.url}
                              </p>
                            )}
                          </div>
                        </div>
                      </div>
                    ))
                  )}
                </div>
              </div>
            )}

            {activeTab === 'recommendations' && auditData.recommendations && (
              <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg p-6 border border-blue-100">
                <div className="flex items-center space-x-3 mb-6">
                  <LightBulbIcon className="w-8 h-8 text-blue-600" />
                  <div>
                    <h3 className="text-xl font-semibold text-gray-900">SEO Recommendations</h3>
                    <p className="text-sm text-gray-600">Actionable insights to improve your site's SEO performance</p>
                  </div>
                </div>
                
                <div className="space-y-4">
                  {auditData.recommendations.map((recommendation, index) => (
                    <div key={index} className="bg-white rounded-lg p-4 border border-blue-200">
                      {recommendation.startsWith('🔴') || recommendation.startsWith('🟡') || recommendation.startsWith('📈') ? (
                        <h4 className="font-semibold text-gray-900 mb-2">{recommendation}</h4>
                      ) : (
                        <div className="flex items-start space-x-3">
                          <ArrowTrendingUpIcon className="w-5 h-5 text-blue-600 mt-0.5 flex-shrink-0" />
                          <p className="text-gray-700">{recommendation}</p>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {activeTab === 'history' && (
              <div className="space-y-6">
                {/* Audit History List */}
                <div className="bg-white rounded-lg border border-gray-200 p-6">
                  <div className="flex items-center justify-between mb-6">
                    <h3 className="text-lg font-semibold text-gray-900">Audit History</h3>
                    {auditHistory.length > 1 && (
                      <button
                        onClick={() => handleCompareAudits(auditHistory.slice(0, 3))}
                        className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors"
                      >
                        Compare Recent Audits
                      </button>
                    )}
                  </div>

                  {auditHistory.length === 0 ? (
                    <div className="text-center py-8 text-gray-500">
                      <ClockIcon className="w-12 h-12 mx-auto mb-4 text-gray-300" />
                      <p>No audit history available yet.</p>
                    </div>
                  ) : (
                    <div className="space-y-4">
                      {auditHistory.map((audit, index) => (
                        <div key={index} className="border rounded-lg p-4 hover:bg-gray-50 transition-colors">
                          <div className="flex items-center justify-between">
                            <div className="flex items-center space-x-4">
                              <div className={`w-12 h-12 rounded-full flex items-center justify-center ${
                                audit.health_score >= 80 ? 'bg-green-100' : 
                                audit.health_score >= 60 ? 'bg-yellow-100' : 'bg-red-100'
                              }`}>
                                <span className={`text-lg font-bold ${getHealthScoreColor(audit.health_score)}`}>
                                  {audit.health_score}
                                </span>
                              </div>
                              <div>
                                <h4 className="font-medium text-gray-900">{audit.url}</h4>
                                <p className="text-sm text-gray-500">
                                  {audit.crawled_pages} pages • {audit.errors} errors • {audit.warnings} warnings
                                </p>
                              </div>
                            </div>
                            <div className="flex items-center space-x-2">
                              <button
                                onClick={() => setAuditData(audit)}
                                className="text-blue-600 hover:text-blue-700 text-sm font-medium"
                              >
                                View Details
                              </button>
                              <input
                                type="checkbox"
                                checked={selectedHistoryItems.includes(audit)}
                                onChange={(e) => {
                                  if (e.target.checked) {
                                    setSelectedHistoryItems(prev => [...prev, audit]);
                                  } else {
                                    setSelectedHistoryItems(prev => prev.filter(item => item !== audit));
                                  }
                                }}
                                className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                              />
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>

                {/* Comparison View */}
                {showComparison && selectedHistoryItems.length > 1 && (
                  <div className="bg-gradient-to-r from-indigo-50 to-purple-50 rounded-lg p-6 border border-indigo-100">
                    <div className="flex items-center justify-between mb-6">
                      <div className="flex items-center space-x-3">
                        <ArrowTrendingUpIcon className="w-8 h-8 text-indigo-600" />
                        <div>
                          <h3 className="text-xl font-semibold text-gray-900">Audit Comparison</h3>
                          <p className="text-sm text-gray-600">Comparing {selectedHistoryItems.length} audit results</p>
                        </div>
                      </div>
                      <button
                        onClick={() => setShowComparison(false)}
                        className="text-gray-400 hover:text-gray-600"
                      >
                        <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                        </svg>
                      </button>
                    </div>

                    {/* Score Trend Chart */}
                    <div className="bg-white rounded-lg p-6 mb-6 border border-indigo-200">
                      <h4 className="text-lg font-semibold text-gray-900 mb-4">Health Score Trend</h4>
                      <div className="h-64">
                        <ResponsiveContainer width="100%" height="100%">
                          <BarChart data={getScoreTrend(selectedHistoryItems)}>
                            <CartesianGrid strokeDasharray="3 3" />
                            <XAxis dataKey="audit" />
                            <YAxis domain={[0, 100]} />
                            <Tooltip />
                            <Legend />
                            <Bar dataKey="score" fill="#3b82f6" name="Health Score" />
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    </div>

                    {/* Issues Comparison */}
                    <div className="bg-white rounded-lg p-6 border border-indigo-200">
                      <h4 className="text-lg font-semibold text-gray-900 mb-4">Issues Comparison</h4>
                      <div className="h-64">
                        <ResponsiveContainer width="100%" height="100%">
                          <BarChart data={getScoreTrend(selectedHistoryItems)}>
                            <CartesianGrid strokeDasharray="3 3" />
                            <XAxis dataKey="audit" />
                            <YAxis />
                            <Tooltip />
                            <Legend />
                            <Bar dataKey="errors" fill="#dc2626" name="Errors" />
                            <Bar dataKey="warnings" fill="#d97706" name="Warnings" />
                            <Bar dataKey="notices" fill="#2563eb" name="Notices" />
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    </div>

                    {/* Improvement Insights */}
                    <div className="mt-6 grid grid-cols-1 md:grid-cols-3 gap-4">
                      {selectedHistoryItems.length >= 2 && (
                        <>
                          <div className="bg-white rounded-lg p-4 border border-indigo-200">
                            <div className="flex items-center space-x-2 mb-2">
                              <ArrowTrendingUpIcon className="w-5 h-5 text-green-600" />
                              <h5 className="font-medium text-gray-900">Score Change</h5>
                            </div>
                            <p className={`text-2xl font-bold ${
                              selectedHistoryItems[0].health_score > selectedHistoryItems[selectedHistoryItems.length - 1].health_score
                                ? 'text-green-600' : 'text-red-600'
                            }`}>
                              {selectedHistoryItems[0].health_score > selectedHistoryItems[selectedHistoryItems.length - 1].health_score ? '+' : ''}
                              {selectedHistoryItems[0].health_score - selectedHistoryItems[selectedHistoryItems.length - 1].health_score}
                            </p>
                            <p className="text-sm text-gray-600">points from first to latest</p>
                          </div>

                          <div className="bg-white rounded-lg p-4 border border-indigo-200">
                            <div className="flex items-center space-x-2 mb-2">
                              <ExclamationCircleIcon className="w-5 h-5 text-red-600" />
                              <h5 className="font-medium text-gray-900">Error Reduction</h5>
                            </div>
                            <p className={`text-2xl font-bold ${
                              selectedHistoryItems[0].errors < selectedHistoryItems[selectedHistoryItems.length - 1].errors
                                ? 'text-green-600' : 'text-red-600'
                            }`}>
                              {selectedHistoryItems[selectedHistoryItems.length - 1].errors - selectedHistoryItems[0].errors > 0 ? '+' : ''}
                              {selectedHistoryItems[selectedHistoryItems.length - 1].errors - selectedHistoryItems[0].errors}
                            </p>
                            <p className="text-sm text-gray-600">error change</p>
                          </div>

                          <div className="bg-white rounded-lg p-4 border border-indigo-200">
                            <div className="flex items-center space-x-2 mb-2">
                              <CheckCircleIcon className="w-5 h-5 text-blue-600" />
                              <h5 className="font-medium text-gray-900">Overall Trend</h5>
                            </div>
                            <p className={`text-lg font-bold ${
                              selectedHistoryItems[0].health_score > selectedHistoryItems[selectedHistoryItems.length - 1].health_score
                                ? 'text-green-600' : 'text-red-600'
                            }`}>
                              {selectedHistoryItems[0].health_score > selectedHistoryItems[selectedHistoryItems.length - 1].health_score
                                ? 'Improving' : 'Declining'}
                            </p>
                            <p className="text-sm text-gray-600">site health trend</p>
                          </div>
                        </>
                      )}
                    </div>
                  </div>
                )}
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
};

export default SiteAudit;