import React, { useState, useRef } from 'react';
import { 
  PlayIcon, 
  PauseIcon, 
  StopIcon, 
  PlusIcon, 
  TrashIcon,
  DocumentArrowDownIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
  ClockIcon,
  ChartBarIcon
} from '@heroicons/react/24/outline';
import { apiService, BulkAuditResponse, BulkAuditResult } from '../services/api';

interface BulkAuditState {
  urls: string[];
  results: BulkAuditResult[];
  isRunning: boolean;
  isPaused: boolean;
  currentIndex: number;
  batchSize: number;
  delay: number;
  progress: number;
}

const BulkAudit: React.FC = () => {
  const [state, setState] = useState<BulkAuditState>({
    urls: [''],
    results: [],
    isRunning: false,
    isPaused: false,
    currentIndex: 0,
    batchSize: 5,
    delay: 2000,
    progress: 0
  });
  
  const [newUrl, setNewUrl] = useState('');
  const [bulkUrls, setBulkUrls] = useState('');
  const fileInputRef = useRef<HTMLInputElement>(null);
  const abortControllerRef = useRef<AbortController | null>(null);

  const addUrl = () => {
    if (newUrl.trim()) {
      setState(prev => ({
        ...prev,
        urls: [...prev.urls.filter(url => url.trim()), newUrl.trim(), '']
      }));
      setNewUrl('');
    }
  };

  const addBulkUrls = () => {
    if (bulkUrls.trim()) {
      const urls = bulkUrls.split('\n').map(url => url.trim()).filter(url => url);
      setState(prev => ({
        ...prev,
        urls: [...prev.urls.filter(url => url.trim()), ...urls, '']
      }));
      setBulkUrls('');
    }
  };

  const removeUrl = (index: number) => {
    setState(prev => ({
      ...prev,
      urls: prev.urls.filter((_, i) => i !== index)
    }));
  };

  const updateUrl = (index: number, value: string) => {
    setState(prev => ({
      ...prev,
      urls: prev.urls.map((url, i) => i === index ? value : url)
    }));
  };

  const handleFileUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = (e) => {
        const content = e.target?.result as string;
        const urls = content.split('\n').map(url => url.trim()).filter(url => url);
        setState(prev => ({
          ...prev,
          urls: [...prev.urls.filter(url => url.trim()), ...urls, '']
        }));
      };
      reader.readAsText(file);
    }
  };

  const startAudit = async () => {
    const validUrls = state.urls.filter(url => url.trim());
    if (validUrls.length === 0) return;

    setState(prev => ({ ...prev, isRunning: true, isPaused: false, results: [], currentIndex: 0, progress: 0 }));
    abortControllerRef.current = new AbortController();

    try {
      const response = await apiService.bulkAuditSites(validUrls);
      setState(prev => ({
        ...prev,
        results: response.results,
        progress: 100,
        isRunning: false,
        currentIndex: validUrls.length
      }));
    } catch (error) {
      console.error('Bulk audit failed:', error);
      setState(prev => ({ ...prev, isRunning: false }));
    }
  };

  const pauseAudit = () => {
    setState(prev => ({ ...prev, isPaused: !prev.isPaused }));
  };

  const stopAudit = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    setState(prev => ({ ...prev, isRunning: false, isPaused: false }));
  };

  const clearAll = () => {
    setState(prev => ({ ...prev, urls: [''], results: [] }));
  };

  const exportResults = () => {
    const csvContent = [
      ['URL', 'Status', 'Health Score', 'Total Issues', 'Errors', 'Warnings', 'Load Time'],
      ...state.results.map(result => [
        result.url,
        result.status,
        result.data?.health_score || 'N/A',
        result.data?.total_issues || 'N/A',
        result.data?.errors || 'N/A',
        result.data?.warnings || 'N/A',
        result.data?.load_time || 'N/A'
      ])
    ].map(row => row.join(',')).join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `bulk-audit-results-${new Date().toISOString().split('T')[0]}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'success':
        return <CheckCircleIcon className="w-5 h-5 text-green-500" />;
      case 'error':
        return <ExclamationTriangleIcon className="w-5 h-5 text-red-500" />;
      default:
        return <ClockIcon className="w-5 h-5 text-gray-400" />;
    }
  };

  const getHealthScoreColor = (score: number) => {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  const successfulAudits = state.results.filter(r => r.status === 'success');
  const failedAudits = state.results.filter(r => r.status === 'error');
  const averageHealthScore = successfulAudits.length > 0 
    ? successfulAudits.reduce((sum, r) => sum + (r.data?.health_score || 0), 0) / successfulAudits.length 
    : 0;
  const totalErrors = successfulAudits.reduce((sum, r) => sum + (r.data?.errors || 0), 0);

  const validUrls = state.urls.filter(url => url.trim());
  const completedCount = successfulAudits.length;
  const errorCount = failedAudits.length;
  const totalProgress = state.results.length > 0 ? ((completedCount + errorCount) / state.results.length) * 100 : 0;

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-lg shadow-sm p-6">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-2xl font-semibold text-gray-900">Bulk Site Audit</h2>
            <p className="text-sm text-gray-600 mt-1">Audit multiple websites simultaneously with batch processing</p>
          </div>
          <div className="flex items-center space-x-2">
            {state.results.length > 0 && (
              <button
                onClick={exportResults}
                disabled={completedCount === 0}
                className="flex items-center space-x-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <DocumentArrowDownIcon className="w-4 h-4" />
                <span>Export Results</span>
              </button>
            )}
          </div>
        </div>

        {/* URL Input Section */}
        <div className="bg-gray-50 rounded-lg p-6 mb-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Add URLs to Audit</h3>
          
          {/* Single URL Input */}
          <div className="flex space-x-2 mb-4">
            <input
              type="url"
              value={newUrl}
              onChange={(e) => setNewUrl(e.target.value)}
              placeholder="Enter website URL..."
              className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              onKeyPress={(e) => e.key === 'Enter' && addUrl()}
            />
            <button
              onClick={addUrl}
              disabled={!newUrl.trim()}
              className="flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <PlusIcon className="w-4 h-4" />
              <span>Add</span>
            </button>
          </div>

          {/* Bulk URL Input */}
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Or paste multiple URLs (one per line):
            </label>
            <textarea
              value={bulkUrls}
              onChange={(e) => setBulkUrls(e.target.value)}
              placeholder="https://example1.com&#10;https://example2.com&#10;https://example3.com"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              rows={4}
            />
            <button
              onClick={addBulkUrls}
              disabled={!bulkUrls.trim()}
              className="mt-2 flex items-center space-x-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <PlusIcon className="w-4 h-4" />
              <span>Add URLs</span>
            </button>
          </div>

          {/* File Upload */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Or upload a text file with URLs:
            </label>
            <input
              ref={fileInputRef}
              type="file"
              accept=".txt,.csv"
              onChange={handleFileUpload}
              className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
            />
          </div>
        </div>

        {/* URL List */}
        {validUrls.length > 0 && (
          <div className="mb-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">URLs to Audit ({validUrls.length})</h3>
            <div className="space-y-2 max-h-60 overflow-y-auto">
              {state.urls.map((url, index) => (
                <div key={index} className="flex items-center space-x-2">
                  <input
                    type="url"
                    value={url}
                    onChange={(e) => updateUrl(index, e.target.value)}
                    placeholder="Enter website URL..."
                    className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm"
                  />
                  <button
                    onClick={() => removeUrl(index)}
                    className="p-2 text-gray-400 hover:text-red-600 transition-colors"
                  >
                    <TrashIcon className="w-4 h-4" />
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Control Buttons */}
        {validUrls.length > 0 && (
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center space-x-2">
              {!state.isRunning ? (
                <button
                  onClick={startAudit}
                  className="flex items-center space-x-2 px-6 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
                >
                  <PlayIcon className="w-5 h-5" />
                  <span>Start Bulk Audit</span>
                </button>
              ) : (
                <div className="flex items-center space-x-2">
                  <button
                    onClick={pauseAudit}
                    className="flex items-center space-x-2 px-4 py-2 bg-yellow-600 text-white rounded-lg hover:bg-yellow-700 transition-colors"
                  >
                    <PauseIcon className="w-4 h-4" />
                    <span>{state.isPaused ? 'Resume' : 'Pause'}</span>
                  </button>
                  <button
                    onClick={stopAudit}
                    className="flex items-center space-x-2 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors"
                  >
                    <StopIcon className="w-4 h-4" />
                    <span>Stop</span>
                  </button>
                </div>
              )}
              
              <button
                onClick={clearAll}
                disabled={state.isRunning}
                className="flex items-center space-x-2 px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <TrashIcon className="w-4 h-4" />
                <span>Clear All</span>
              </button>
            </div>

            {/* Progress Summary */}
            {state.results.length > 0 && (
              <div className="text-sm text-gray-600">
                <span className="font-medium">{completedCount + errorCount}</span> of <span className="font-medium">{state.results.length}</span> completed
                {errorCount > 0 && <span className="text-red-600 ml-2">({errorCount} errors)</span>}
              </div>
            )}
          </div>
        )}

        {/* Overall Progress Bar */}
        {state.isRunning && (
          <div className="mb-6">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-medium text-gray-700">Overall Progress</span>
              <span className="text-sm text-gray-600">{Math.round(state.progress)}%</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div 
                className="h-2 rounded-full bg-gradient-to-r from-blue-400 to-blue-600 transition-all duration-300"
                style={{ width: `${state.progress}%` }}
              ></div>
            </div>
          </div>
        )}

        {/* Results */}
        {state.results.length > 0 && (
          <div className="space-y-4">
            <h3 className="text-lg font-medium text-gray-900">Audit Results</h3>
            <div className="space-y-3">
              {state.results.map((result, index) => (
                <div key={index} className="border rounded-lg p-4 transition-all">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-3 flex-1">
                      <span className="text-sm font-medium text-gray-500 w-8">#{index + 1}</span>
                      {getStatusIcon(result.status)}
                      <div className="flex-1">
                        <p className="font-medium text-gray-900 truncate">{result.url}</p>
                        {result.status === 'success' && result.data && (
                          <div className="mt-2 flex items-center space-x-4 text-xs text-gray-600">
                            <span>Score: <span className={`font-medium ${getHealthScoreColor(result.data.health_score)}`}>{result.data.health_score}/100</span></span>
                            <span>Errors: <span className="font-medium text-red-600">{result.data.errors}</span></span>
                            <span>Warnings: <span className="font-medium text-amber-600">{result.data.warnings}</span></span>
                            {result.data.load_time && (
                              <span>Load: <span className="font-medium">{result.data.load_time}s</span></span>
                            )}
                          </div>
                        )}
                        {result.status === 'error' && result.error && (
                          <p className="mt-1 text-xs text-red-600">{result.error}</p>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Results Summary */}
        {state.results.length > 0 && (
          <div className="mt-8 bg-gradient-to-r from-green-50 to-blue-50 rounded-lg p-6 border border-green-200">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Audit Summary</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="text-center">
                <p className="text-2xl font-bold text-green-600">{completedCount}</p>
                <p className="text-sm text-gray-600">Completed</p>
              </div>
              <div className="text-center">
                <p className="text-2xl font-bold text-red-600">{errorCount}</p>
                <p className="text-sm text-gray-600">Errors</p>
              </div>
              <div className="text-center">
                <p className="text-2xl font-bold text-blue-600">
                  {Math.round(averageHealthScore)}
                </p>
                <p className="text-sm text-gray-600">Avg Score</p>
              </div>
              <div className="text-center">
                <p className="text-2xl font-bold text-purple-600">
                  {totalErrors}
                </p>
                <p className="text-sm text-gray-600">Total Errors</p>
              </div>
            </div>
          </div>
        )}

        {/* Empty State */}
        {validUrls.length === 0 && (
          <div className="text-center py-12 text-gray-500">
            <ChartBarIcon className="w-16 h-16 mx-auto mb-4 text-gray-300" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No URLs added yet</h3>
            <p>Add website URLs above to start bulk auditing.</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default BulkAudit;