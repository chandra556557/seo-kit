import React, { useState, useEffect } from 'react';
import { 
  CpuChipIcon as BrainIcon, 
  ChartBarIcon, 
  LightBulbIcon,
  CogIcon,
  DocumentTextIcon,
  LinkIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
  InformationCircleIcon,
  ArrowTrendingUpIcon,
  ArrowTrendingDownIcon,
  SparklesIcon,
  AcademicCapIcon,
  BeakerIcon,
  BookOpenIcon,
  CircleStackIcon,
  ClockIcon,
  RocketLaunchIcon
} from '@heroicons/react/24/outline';
import { apiService } from '../services/api';

interface AIModelPerformance {
  model_name: string;
  model_type: string;
  accuracy: number;
  mse: number;
  training_date: string;
  last_updated: string;
  training_samples: number;
  version: string;
}

interface LearningProgress {
  total_data_points: number;
  data_distribution: {
    keywords: number;
    content: number;
    backlinks: number;
    technical: number;
  };
  prediction_accuracy: number;
  learning_stage: string;
}

interface PredictionResult {
  predicted_ranking?: number;
  confidence?: number;
  recommendations?: string[];
  predicted_ranking_change?: number;
  optimization_suggestions?: string[];
}

interface ContentAnalysisResult {
  seo_score?: number;
  readability?: any;
  sentiment?: any;
  keyword_analysis?: any;
  structure?: any;
  optimization_suggestions?: string[];
}

interface NeuralNetworkPrediction {
  ranking_prediction?: number;
  confidence_score?: number;
  feature_importance?: any;
  model_explanation?: string[];
}

interface RealTimeLearning {
  learning_rate?: number;
  model_updates?: number;
  performance_trend?: string;
  next_training?: string;
}

const AISEO: React.FC = () => {
  const [activeTab, setActiveTab] = useState('predictions');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Prediction State
  const [predictionType, setPredictionType] = useState('keyword');
  const [keywordData, setKeywordData] = useState({
    keyword: '',
    search_volume: 1000,
    difficulty: 50,
    cpc: 1.5,
    organic_traffic: 500,
    conversion_rate: 0.02,
    domain: ''
  });
  const [contentData, setContentData] = useState({
    content_score: 75,
    word_count: 1500,
    keyword_density: 2.1,
    title_optimization: true,
    h1_optimization: true,
    meta_optimization: false,
    internal_links: 5,
    external_links: 2,
    page_speed: 85,
    mobile_friendly: true
  });
  const [predictionResult, setPredictionResult] = useState<PredictionResult | null>(null);

  // Advanced AI Features State
  const [contentAnalysisText, setContentAnalysisText] = useState('');
  const [contentAnalysisKeyword, setContentAnalysisKeyword] = useState('');
  const [contentAnalysisResult, setContentAnalysisResult] = useState<ContentAnalysisResult | null>(null);
  
  const [neuralNetworkData, setNeuralNetworkData] = useState({
    domain: '',
    target_keyword: '',
    content_features: {
      word_count: 1500,
      keyword_density: 2.1,
      readability_score: 65,
      backlink_count: 25,
      domain_authority: 45,
      page_speed: 85,
      mobile_score: 90
    }
  });
  const [neuralNetworkResult, setNeuralNetworkResult] = useState<NeuralNetworkPrediction | null>(null);
  
  const [realTimeLearning, setRealTimeLearning] = useState<RealTimeLearning | null>(null);
  const [ensembleResults, setEnsembleResults] = useState<any>(null);

  // Pattern Analysis State
  const [patternDomain, setPatternDomain] = useState('');
  const [patternResults, setPatternResults] = useState<any>(null);

  // Learning Insights State
  const [learningInsights, setLearningInsights] = useState<any>(null);
  const [modelPerformance, setModelPerformance] = useState<AIModelPerformance[]>([]);
  const [learningProgress, setLearningProgress] = useState<LearningProgress | null>(null);

  // Predictive Insights State
  const [insightDomain, setInsightDomain] = useState('');
  const [insightKeyword, setInsightKeyword] = useState('');
  const [predictiveInsights, setPredictiveInsights] = useState<any>(null);

  const tabs = [
    { id: 'predictions', name: 'AI Predictions', icon: BrainIcon },
    { id: 'nlp-analysis', name: 'NLP Content Analysis', icon: BookOpenIcon },
    { id: 'neural-networks', name: 'Neural Networks', icon: CircleStackIcon },
    { id: 'real-time-learning', name: 'Real-Time Learning', icon: ClockIcon },
    { id: 'ensemble-models', name: 'Ensemble Models', icon: RocketLaunchIcon },
    { id: 'patterns', name: 'Pattern Analysis', icon: ChartBarIcon },
    { id: 'insights', name: 'Predictive Insights', icon: LightBulbIcon },
    { id: 'learning', name: 'Learning Progress', icon: AcademicCapIcon },
    { id: 'models', name: 'Model Performance', icon: CogIcon },
  ];

  useEffect(() => {
    loadModelPerformance();
    loadLearningInsights();
    loadRealTimeLearningStatus();
  }, []);

  const loadModelPerformance = async () => {
    try {
      const performance = await apiService.getAIModelPerformance();
      setModelPerformance(performance.models || []);
    } catch (err) {
      console.error('Error loading model performance:', err);
    }
  };

  const loadLearningInsights = async () => {
    try {
      const insights = await apiService.getAILearningInsights();
      setLearningInsights(insights);
      setLearningProgress(insights.learning_progress);
    } catch (err) {
      console.error('Error loading learning insights:', err);
    }
  };

  const loadRealTimeLearningStatus = async () => {
    try {
      // This would be a new API endpoint for real-time learning status
      const response = await fetch('/api/ai/real-time-learning-status');
      if (response.ok) {
        const data = await response.json();
        setRealTimeLearning(data);
      }
    } catch (err) {
      console.error('Error loading real-time learning status:', err);
    }
  };

  const handlePrediction = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      let result;
      if (predictionType === 'keyword') {
        result = await apiService.predictKeywordRanking(keywordData);
      } else {
        result = await apiService.predictContentOptimizationImpact(contentData);
      }
      
      setPredictionResult(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to make prediction');
    } finally {
      setLoading(false);
    }
  };

  const handleContentAnalysis = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!contentAnalysisText.trim()) return;

    setLoading(true);
    setError(null);

    try {
      // This would call the new NLP service
      const response = await fetch('/api/ai/analyze-content', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          content: contentAnalysisText,
          target_keyword: contentAnalysisKeyword || null
        })
      });

      if (!response.ok) throw new Error('Failed to analyze content');
      
      const result = await response.json();
      setContentAnalysisResult(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to analyze content');
    } finally {
      setLoading(false);
    }
  };

  const handleNeuralNetworkPrediction = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!neuralNetworkData.domain.trim()) return;

    setLoading(true);
    setError(null);

    try {
      // This would call the advanced AI engine
      const response = await fetch('/api/ai/neural-network-prediction', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(neuralNetworkData)
      });

      if (!response.ok) throw new Error('Failed to get neural network prediction');
      
      const result = await response.json();
      setNeuralNetworkResult(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to get neural network prediction');
    } finally {
      setLoading(false);
    }
  };

  const handleEnsemblePrediction = async () => {
    setLoading(true);
    setError(null);

    try {
      // This would call the ensemble model endpoint
      const response = await fetch('/api/ai/ensemble-prediction', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          domain: neuralNetworkData.domain,
          keyword: neuralNetworkData.target_keyword,
          features: neuralNetworkData.content_features
        })
      });

      if (!response.ok) throw new Error('Failed to get ensemble prediction');
      
      const result = await response.json();
      setEnsembleResults(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to get ensemble prediction');
    } finally {
      setLoading(false);
    }
  };

  const handlePatternAnalysis = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!patternDomain.trim()) return;

    setLoading(true);
    setError(null);

    try {
      const result = await apiService.analyzeSEOPatterns(patternDomain.trim());
      setPatternResults(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to analyze patterns');
    } finally {
      setLoading(false);
    }
  };

  const handlePredictiveInsights = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!insightDomain.trim()) return;

    setLoading(true);
    setError(null);

    try {
      const result = await apiService.getPredictiveInsights(insightDomain.trim(), insightKeyword.trim());
      setPredictiveInsights(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to get predictive insights');
    } finally {
      setLoading(false);
    }
  };

  const handleModelRetrain = async () => {
    setLoading(true);
    setError(null);

    try {
      const result = await apiService.retrainAIModels();
      await loadModelPerformance();
      await loadLearningInsights();
      await loadRealTimeLearningStatus();
      alert('Models retrained successfully!');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to retrain models');
    } finally {
      setLoading(false);
    }
  };

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 80) return 'text-green-600';
    if (confidence >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-green-600 bg-green-50';
    if (score >= 60) return 'text-yellow-600 bg-yellow-50';
    return 'text-red-600 bg-red-50';
  };

  const renderNLPAnalysisTab = () => (
    <div className="space-y-6">
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center space-x-2 mb-4">
          <BookOpenIcon className="h-5 w-5 text-blue-600" />
          <h3 className="text-lg font-semibold text-gray-900">Advanced Content Analysis</h3>
        </div>
        
        <form onSubmit={handleContentAnalysis} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Content to Analyze
            </label>
            <textarea
              value={contentAnalysisText}
              onChange={(e) => setContentAnalysisText(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              rows={8}
              placeholder="Paste your content here for comprehensive NLP analysis..."
              required
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Target Keyword (Optional)
            </label>
            <input
              type="text"
              value={contentAnalysisKeyword}
              onChange={(e) => setContentAnalysisKeyword(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="e.g., digital marketing"
            />
          </div>
          
          <button
            type="submit"
            disabled={loading}
            className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
          >
            {loading ? (
              <>
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                <span>Analyzing...</span>
              </>
            ) : (
              <>
                <MagnifyingGlassIcon className="h-4 w-4" />
                <span>Analyze Content</span>
              </>
            )}
          </button>
        </form>
      </div>

      {contentAnalysisResult && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h4 className="text-lg font-semibold text-gray-900 mb-4">Analysis Results</h4>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mb-6">
            {contentAnalysisResult.seo_score && (
              <div className={`p-4 rounded-lg ${getScoreColor(contentAnalysisResult.seo_score)}`}>
                <div className="text-2xl font-bold">{contentAnalysisResult.seo_score}%</div>
                <div className="text-sm">SEO Score</div>
              </div>
            )}
            
            {contentAnalysisResult.readability?.flesch_reading_ease && (
              <div className={`p-4 rounded-lg ${getScoreColor(contentAnalysisResult.readability.flesch_reading_ease)}`}>
                <div className="text-2xl font-bold">{Math.round(contentAnalysisResult.readability.flesch_reading_ease)}</div>
                <div className="text-sm">Readability Score</div>
              </div>
            )}
            
            {contentAnalysisResult.sentiment?.overall_sentiment?.compound && (
              <div className={`p-4 rounded-lg ${contentAnalysisResult.sentiment.overall_sentiment.compound > 0 ? 'text-green-600 bg-green-50' : 'text-red-600 bg-red-50'}`}>
                <div className="text-2xl font-bold">{(contentAnalysisResult.sentiment.overall_sentiment.compound * 100).toFixed(1)}%</div>
                <div className="text-sm">Sentiment Score</div>
              </div>
            )}
          </div>

          {contentAnalysisResult.optimization_suggestions && (
            <div className="mt-4">
              <h5 className="font-semibold text-gray-900 mb-2">Optimization Suggestions</h5>
              <ul className="space-y-2">
                {contentAnalysisResult.optimization_suggestions.map((suggestion, index) => (
                  <li key={index} className="flex items-start space-x-2">
                    <LightBulbIcon className="h-4 w-4 text-yellow-500 mt-0.5 flex-shrink-0" />
                    <span className="text-sm text-gray-700">{suggestion}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );

  const renderNeuralNetworkTab = () => (
    <div className="space-y-6">
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center space-x-2 mb-4">
          <CircleStackIcon className="h-5 w-5 text-purple-600" />
          <h3 className="text-lg font-semibold text-gray-900">Neural Network Predictions</h3>
        </div>
        
        <form onSubmit={handleNeuralNetworkPrediction} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Domain</label>
              <input
                type="text"
                value={neuralNetworkData.domain}
                onChange={(e) => setNeuralNetworkData({...neuralNetworkData, domain: e.target.value})}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                placeholder="example.com"
                required
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Target Keyword</label>
              <input
                type="text"
                value={neuralNetworkData.target_keyword}
                onChange={(e) => setNeuralNetworkData({...neuralNetworkData, target_keyword: e.target.value})}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                placeholder="digital marketing"
                required
              />
            </div>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Word Count</label>
              <input
                type="number"
                value={neuralNetworkData.content_features.word_count}
                onChange={(e) => setNeuralNetworkData({
                  ...neuralNetworkData, 
                  content_features: {...neuralNetworkData.content_features, word_count: parseInt(e.target.value)}
                })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Keyword Density (%)</label>
              <input
                type="number"
                step="0.1"
                value={neuralNetworkData.content_features.keyword_density}
                onChange={(e) => setNeuralNetworkData({
                  ...neuralNetworkData, 
                  content_features: {...neuralNetworkData.content_features, keyword_density: parseFloat(e.target.value)}
                })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Backlinks</label>
              <input
                type="number"
                value={neuralNetworkData.content_features.backlink_count}
                onChange={(e) => setNeuralNetworkData({
                  ...neuralNetworkData, 
                  content_features: {...neuralNetworkData.content_features, backlink_count: parseInt(e.target.value)}
                })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Domain Authority</label>
              <input
                type="number"
                value={neuralNetworkData.content_features.domain_authority}
                onChange={(e) => setNeuralNetworkData({
                  ...neuralNetworkData, 
                  content_features: {...neuralNetworkData.content_features, domain_authority: parseInt(e.target.value)}
                })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
              />
            </div>
          </div>
          
          <div className="flex space-x-4">
            <button
              type="submit"
              disabled={loading}
              className="flex-1 bg-purple-600 text-white py-2 px-4 rounded-md hover:bg-purple-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
            >
              {loading ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                  <span>Processing...</span>
                </>
              ) : (
                <>
                  <BrainIcon className="h-4 w-4" />
                  <span>Neural Network Prediction</span>
                </>
              )}
            </button>
            
            <button
              type="button"
              onClick={handleEnsemblePrediction}
              disabled={loading}
              className="flex-1 bg-indigo-600 text-white py-2 px-4 rounded-md hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
            >
              <RocketLaunchIcon className="h-4 w-4" />
              <span>Ensemble Prediction</span>
            </button>
          </div>
        </form>
      </div>

      {neuralNetworkResult && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h4 className="text-lg font-semibold text-gray-900 mb-4">Neural Network Results</h4>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
            {neuralNetworkResult.ranking_prediction && (
              <div className="p-4 bg-purple-50 rounded-lg">
                <div className="text-2xl font-bold text-purple-600">#{neuralNetworkResult.ranking_prediction}</div>
                <div className="text-sm text-gray-600">Predicted Ranking</div>
              </div>
            )}
            
            {neuralNetworkResult.confidence_score && (
              <div className={`p-4 rounded-lg ${getScoreColor(neuralNetworkResult.confidence_score * 100)}`}>
                <div className="text-2xl font-bold">{(neuralNetworkResult.confidence_score * 100).toFixed(1)}%</div>
                <div className="text-sm">Confidence Score</div>
              </div>
            )}
          </div>

          {neuralNetworkResult.model_explanation && (
            <div className="mt-4">
              <h5 className="font-semibold text-gray-900 mb-2">Model Explanation</h5>
              <ul className="space-y-2">
                {neuralNetworkResult.model_explanation.map((explanation, index) => (
                  <li key={index} className="flex items-start space-x-2">
                    <InformationCircleIcon className="h-4 w-4 text-blue-500 mt-0.5 flex-shrink-0" />
                    <span className="text-sm text-gray-700">{explanation}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {ensembleResults && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h4 className="text-lg font-semibold text-gray-900 mb-4">Ensemble Model Results</h4>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {ensembleResults.models && ensembleResults.models.map((model: any, index: number) => (
              <div key={index} className="p-4 bg-indigo-50 rounded-lg">
                <div className="font-semibold text-indigo-900">{model.name}</div>
                <div className="text-2xl font-bold text-indigo-600">#{model.prediction}</div>
                <div className="text-sm text-gray-600">Confidence: {(model.confidence * 100).toFixed(1)}%</div>
              </div>
            ))}
          </div>
          
          {ensembleResults.final_prediction && (
            <div className="mt-4 p-4 bg-gradient-to-r from-indigo-500 to-purple-600 text-white rounded-lg">
              <div className="text-lg font-semibold">Final Ensemble Prediction</div>
              <div className="text-3xl font-bold">#{ensembleResults.final_prediction}</div>
              <div className="text-sm opacity-90">Weighted average from all models</div>
            </div>
          )}
        </div>
      )}
    </div>
  );

  const renderRealTimeLearningTab = () => (
    <div className="space-y-6">
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-2">
            <ClockIcon className="h-5 w-5 text-green-600" />
            <h3 className="text-lg font-semibold text-gray-900">Real-Time Learning Status</h3>
          </div>
          <div className="flex items-center space-x-2">
            <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
            <span className="text-sm text-green-600">Active</span>
          </div>
        </div>
        
        {realTimeLearning && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
            <div className="p-4 bg-green-50 rounded-lg">
              <div className="text-2xl font-bold text-green-600">{(realTimeLearning.learning_rate * 100).toFixed(2)}%</div>
              <div className="text-sm text-gray-600">Learning Rate</div>
            </div>
            
            <div className="p-4 bg-blue-50 rounded-lg">
              <div className="text-2xl font-bold text-blue-600">{realTimeLearning.model_updates}</div>
              <div className="text-sm text-gray-600">Model Updates Today</div>
            </div>
            
            <div className="p-4 bg-purple-50 rounded-lg">
              <div className="text-2xl font-bold text-purple-600">{realTimeLearning.performance_trend}</div>
              <div className="text-sm text-gray-600">Performance Trend</div>
            </div>
            
            <div className="p-4 bg-orange-50 rounded-lg">
              <div className="text-sm font-bold text-orange-600">{realTimeLearning.next_training}</div>
              <div className="text-sm text-gray-600">Next Training</div>
            </div>
          </div>
        )}
        
        <div className="space-y-4">
          <div className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
            <div>
              <div className="font-semibold text-gray-900">Continuous Model Improvement</div>
              <div className="text-sm text-gray-600">Models automatically learn from new data</div>
            </div>
            <CheckCircleIcon className="h-6 w-6 text-green-500" />
          </div>
          
          <div className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
            <div>
              <div className="font-semibold text-gray-900">Performance Monitoring</div>
              <div className="text-sm text-gray-600">Real-time tracking of model accuracy</div>
            </div>
            <PresentationChartLineIcon className="h-6 w-6 text-blue-500" />
          </div>
          
          <div className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
            <div>
              <div className="font-semibold text-gray-900">Adaptive Learning</div>
              <div className="text-sm text-gray-600">Learning rate adjusts based on performance</div>
            </div>
            <FireIcon className="h-6 w-6 text-red-500" />
          </div>
        </div>
        
        <button
          onClick={handleModelRetrain}
          disabled={loading}
          className="w-full mt-6 bg-green-600 text-white py-2 px-4 rounded-md hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
        >
          {loading ? (
            <>
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
              <span>Retraining...</span>
            </>
          ) : (
            <>
              <BeakerIcon className="h-4 w-4" />
              <span>Force Model Retrain</span>
            </>
          )}
        </button>
      </div>
    </div>
  );

  const getLearningStageColor = (stage: string) => {
    switch (stage) {
      case 'advanced': return 'text-green-600';
      case 'intermediate': return 'text-yellow-600';
      case 'beginner': return 'text-blue-600';
      default: return 'text-gray-600';
    }
  };

  return (
    <div className="space-y-8">
      {/* Page Header */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">AI-Powered SEO Learning</h1>
            <p className="mt-2 text-lg text-gray-600">Machine learning insights and predictive analytics for SEO optimization</p>
          </div>
          <div className="hidden md:flex items-center space-x-4">
            <div className="text-right">
              <p className="text-sm font-medium text-gray-900">AI Version</p>
              <p className="text-sm text-gray-500">3.0.0</p>
            </div>
            <div className="w-12 h-12 bg-gradient-to-r from-purple-600 to-pink-600 rounded-xl flex items-center justify-center">
              <BrainIcon className="w-6 h-6 text-white" />
            </div>
          </div>
        </div>
      </div>

      {error && (
        <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-xl text-red-700 flex items-center space-x-3">
          <ExclamationTriangleIcon className="w-5 h-5 text-red-500" />
          <span>{error}</span>
        </div>
      )}

      {/* Tab Navigation */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
        <div className="border-b border-gray-200 mb-6">
          <nav className="-mb-px flex space-x-8">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`py-3 px-4 border-b-2 font-medium text-sm rounded-t-lg transition-all duration-200 ${
                  activeTab === tab.id
                    ? 'border-purple-500 text-purple-600 bg-purple-50'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300 hover:bg-gray-50'
                }`}
              >
                <tab.icon className="w-5 h-5 inline mr-2" />
                {tab.name}
              </button>
            ))}
          </nav>
        </div>

        {/* AI Predictions Tab */}
        {activeTab === 'predictions' && (
          <div>
            <div className="bg-gradient-to-r from-purple-50 to-pink-50 rounded-xl p-6 mb-6">
              <h3 className="text-xl font-semibold text-gray-900 mb-4">AI-Powered Predictions</h3>
              <p className="text-gray-600 mb-6">Get AI predictions for keyword rankings and content optimization impact.</p>
              
              <div className="mb-6">
                <label className="block text-sm font-medium text-gray-700 mb-2">Prediction Type</label>
                <select
                  value={predictionType}
                  onChange={(e) => setPredictionType(e.target.value)}
                  className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-purple-500 focus:border-transparent transition-all duration-200"
                >
                  <option value="keyword">Keyword Ranking Prediction</option>
                  <option value="content">Content Optimization Impact</option>
                </select>
              </div>

              <form onSubmit={handlePrediction}>
                {predictionType === 'keyword' ? (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">Keyword</label>
                      <input
                        type="text"
                        value={keywordData.keyword}
                        onChange={(e) => setKeywordData({...keywordData, keyword: e.target.value})}
                        placeholder="Enter keyword"
                        className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-purple-500 focus:border-transparent transition-all duration-200"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">Domain</label>
                      <input
                        type="text"
                        value={keywordData.domain}
                        onChange={(e) => setKeywordData({...keywordData, domain: e.target.value})}
                        placeholder="Enter domain"
                        className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-purple-500 focus:border-transparent transition-all duration-200"
                      />
                    </div>
                  </div>
                ) : (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">Content Score</label>
                      <input
                        type="number"
                        value={contentData.content_score}
                        onChange={(e) => setContentData({...contentData, content_score: parseInt(e.target.value)})}
                        className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-purple-500 focus:border-transparent transition-all duration-200"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">Word Count</label>
                      <input
                        type="number"
                        value={contentData.word_count}
                        onChange={(e) => setContentData({...contentData, word_count: parseInt(e.target.value)})}
                        className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-purple-500 focus:border-transparent transition-all duration-200"
                      />
                    </div>
                  </div>
                )}

                <button
                  type="submit"
                  disabled={loading}
                  className="bg-gradient-to-r from-purple-600 to-pink-600 text-white px-8 py-3 rounded-xl hover:from-purple-700 hover:to-pink-700 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed font-medium shadow-lg hover:shadow-xl"
                >
                  {loading ? (
                    <div className="flex items-center space-x-2">
                      <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                      <span>Analyzing...</span>
                    </div>
                  ) : (
                    'Get AI Prediction'
                  )}
                </button>
              </form>
            </div>

            {predictionResult && (
              <div className="space-y-8">
                <div className="bg-gradient-to-br from-purple-50 to-purple-100 rounded-xl p-6 border border-purple-200">
                  <h3 className="text-xl font-semibold text-purple-900 mb-4">AI Prediction Results</h3>
                  
                  {predictionResult.predicted_ranking && (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                      <div className="bg-white rounded-lg p-4">
                        <h4 className="font-semibold text-gray-900 mb-2">Predicted Ranking</h4>
                        <p className="text-3xl font-bold text-purple-700">{predictionResult.predicted_ranking}</p>
                      </div>
                      <div className="bg-white rounded-lg p-4">
                        <h4 className="font-semibold text-gray-900 mb-2">Confidence</h4>
                        <p className={`text-3xl font-bold ${getConfidenceColor(predictionResult.confidence || 0)}`}>
                          {predictionResult.confidence?.toFixed(1)}%
                        </p>
                      </div>
                    </div>
                  )}

                  {predictionResult.recommendations && (
                    <div className="bg-white rounded-lg p-4 mt-6">
                      <h4 className="font-semibold text-gray-900 mb-3">AI Recommendations</h4>
                      <ul className="space-y-2">
                        {predictionResult.recommendations.map((rec, index) => (
                          <li key={index} className="flex items-start space-x-2">
                            <LightBulbIcon className="w-4 h-4 text-yellow-500 mt-0.5 flex-shrink-0" />
                            <span className="text-gray-700">{rec}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Pattern Analysis Tab */}
        {activeTab === 'patterns' && (
          <div>
            <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-xl p-6 mb-6">
              <h3 className="text-xl font-semibold text-gray-900 mb-4">SEO Pattern Analysis</h3>
              <p className="text-gray-600 mb-6">Analyze SEO patterns and trends using AI to identify optimization opportunities.</p>
              
              <form onSubmit={handlePatternAnalysis}>
                <div className="mb-6">
                  <label className="block text-sm font-medium text-gray-700 mb-2">Domain</label>
                  <input
                    type="text"
                    value={patternDomain}
                    onChange={(e) => setPatternDomain(e.target.value)}
                    placeholder="Enter domain to analyze"
                    className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200"
                  />
                </div>
                <button
                  type="submit"
                  disabled={loading || !patternDomain.trim()}
                  className="bg-gradient-to-r from-blue-600 to-indigo-600 text-white px-8 py-3 rounded-xl hover:from-blue-700 hover:to-indigo-700 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed font-medium shadow-lg hover:shadow-xl"
                >
                  {loading ? (
                    <div className="flex items-center space-x-2">
                      <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                      <span>Analyzing Patterns...</span>
                    </div>
                  ) : (
                    'Analyze Patterns'
                  )}
                </button>
              </form>
            </div>

            {patternResults && (
              <div className="space-y-8">
                <div className="bg-gradient-to-br from-blue-50 to-blue-100 rounded-xl p-6 border border-blue-200">
                  <h3 className="text-xl font-semibold text-blue-900 mb-4">Pattern Analysis Results</h3>
                  
                  {patternResults.keyword_performance_trends && (
                    <div className="bg-white rounded-lg p-4 mb-6">
                      <h4 className="font-semibold text-gray-900 mb-3 flex items-center">
                        <ChartBarIcon className="w-5 h-5 mr-2 text-blue-600" />
                        Keyword Performance Trends
                      </h4>
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        <div className="text-center">
                          <p className="text-2xl font-bold text-blue-700">{patternResults.keyword_performance_trends.total_keywords}</p>
                          <p className="text-sm text-gray-600">Total Keywords</p>
                        </div>
                        <div className="text-center">
                          <p className="text-2xl font-bold text-blue-700">{patternResults.keyword_performance_trends.average_ranking?.toFixed(1)}</p>
                          <p className="text-sm text-gray-600">Average Ranking</p>
                        </div>
                        <div className="text-center">
                          <p className="text-2xl font-bold text-blue-700">{patternResults.keyword_performance_trends.top_performing_keywords?.length || 0}</p>
                          <p className="text-sm text-gray-600">Top Performers</p>
                        </div>
                      </div>
                    </div>
                  )}

                  {patternResults.content_optimization_effectiveness && (
                    <div className="bg-white rounded-lg p-4 mb-6">
                      <h4 className="font-semibold text-gray-900 mb-3 flex items-center">
                        <DocumentTextIcon className="w-5 h-5 mr-2 text-green-600" />
                        Content Optimization Effectiveness
                      </h4>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div className="text-center">
                          <p className="text-2xl font-bold text-green-700">{patternResults.content_optimization_effectiveness.average_content_score?.toFixed(1)}</p>
                          <p className="text-sm text-gray-600">Average Content Score</p>
                        </div>
                        <div className="text-center">
                          <p className="text-2xl font-bold text-green-700">{patternResults.content_optimization_effectiveness.optimization_success_rate?.toFixed(1)}%</p>
                          <p className="text-sm text-gray-600">Success Rate</p>
                        </div>
                      </div>
                    </div>
                  )}

                  {patternResults.recommended_actions && (
                    <div className="bg-white rounded-lg p-4">
                      <h4 className="font-semibold text-gray-900 mb-3 flex items-center">
                        <LightBulbIcon className="w-5 h-5 mr-2 text-yellow-600" />
                        Recommended Actions
                      </h4>
                      <ul className="space-y-2">
                        {patternResults.recommended_actions.map((action: string, index: number) => (
                          <li key={index} className="flex items-start space-x-2">
                            <CheckCircleIcon className="w-4 h-4 text-green-500 mt-0.5 flex-shrink-0" />
                            <span className="text-gray-700">{action}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Predictive Insights Tab */}
        {activeTab === 'insights' && (
          <div>
            <div className="bg-gradient-to-r from-green-50 to-emerald-50 rounded-xl p-6 mb-6">
              <h3 className="text-xl font-semibold text-gray-900 mb-4">Predictive Insights</h3>
              <p className="text-gray-600 mb-6">Get comprehensive AI-powered insights for SEO optimization strategies.</p>
              
              <form onSubmit={handlePredictiveInsights}>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Domain</label>
                    <input
                      type="text"
                      value={insightDomain}
                      onChange={(e) => setInsightDomain(e.target.value)}
                      placeholder="Enter domain"
                      className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-green-500 focus:border-transparent transition-all duration-200"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Keyword (Optional)</label>
                    <input
                      type="text"
                      value={insightKeyword}
                      onChange={(e) => setInsightKeyword(e.target.value)}
                      placeholder="Enter keyword for specific insights"
                      className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-green-500 focus:border-transparent transition-all duration-200"
                    />
                  </div>
                </div>
                <button
                  type="submit"
                  disabled={loading || !insightDomain.trim()}
                  className="bg-gradient-to-r from-green-600 to-emerald-600 text-white px-8 py-3 rounded-xl hover:from-green-700 hover:to-emerald-700 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed font-medium shadow-lg hover:shadow-xl"
                >
                  {loading ? (
                    <div className="flex items-center space-x-2">
                      <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                      <span>Generating Insights...</span>
                    </div>
                  ) : (
                    'Get Predictive Insights'
                  )}
                </button>
              </form>
            </div>

            {predictiveInsights && (
              <div className="space-y-8">
                <div className="bg-gradient-to-br from-green-50 to-green-100 rounded-xl p-6 border border-green-200">
                  <h3 className="text-xl font-semibold text-green-900 mb-4">Predictive Insights Results</h3>
                  
                  {predictiveInsights.keyword_ranking_prediction && (
                    <div className="bg-white rounded-lg p-4 mb-6">
                      <h4 className="font-semibold text-gray-900 mb-3 flex items-center">
                        <BrainIcon className="w-5 h-5 mr-2 text-purple-600" />
                        Keyword Ranking Prediction
                      </h4>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div className="text-center">
                          <p className="text-2xl font-bold text-purple-700">{predictiveInsights.keyword_ranking_prediction.predicted_ranking}</p>
                          <p className="text-sm text-gray-600">Predicted Ranking</p>
                        </div>
                        <div className="text-center">
                          <p className={`text-2xl font-bold ${getConfidenceColor(predictiveInsights.keyword_ranking_prediction.confidence || 0)}`}>
                            {predictiveInsights.keyword_ranking_prediction.confidence?.toFixed(1)}%
                          </p>
                          <p className="text-sm text-gray-600">Confidence</p>
                        </div>
                      </div>
                    </div>
                  )}

                  {predictiveInsights.content_optimization_prediction && (
                    <div className="bg-white rounded-lg p-4 mb-6">
                      <h4 className="font-semibold text-gray-900 mb-3 flex items-center">
                        <DocumentTextIcon className="w-5 h-5 mr-2 text-blue-600" />
                        Content Optimization Prediction
                      </h4>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div className="text-center">
                          <p className={`text-2xl font-bold ${predictiveInsights.content_optimization_prediction.predicted_ranking_change > 0 ? 'text-green-600' : 'text-red-600'}`}>
                            {predictiveInsights.content_optimization_prediction.predicted_ranking_change > 0 ? '+' : ''}{predictiveInsights.content_optimization_prediction.predicted_ranking_change}
                          </p>
                          <p className="text-sm text-gray-600">Predicted Ranking Change</p>
                        </div>
                        <div className="text-center">
                          <p className={`text-2xl font-bold ${getConfidenceColor(predictiveInsights.content_optimization_prediction.confidence || 0)}`}>
                            {predictiveInsights.content_optimization_prediction.confidence?.toFixed(1)}%
                          </p>
                          <p className="text-sm text-gray-600">Confidence</p>
                        </div>
                      </div>
                    </div>
                  )}

                  {predictiveInsights.learning_recommendations && (
                    <div className="bg-white rounded-lg p-4">
                      <h4 className="font-semibold text-gray-900 mb-3 flex items-center">
                        <AcademicCapIcon className="w-5 h-5 mr-2 text-indigo-600" />
                        Learning-Based Recommendations
                      </h4>
                      <ul className="space-y-2">
                        {predictiveInsights.learning_recommendations.map((rec: string, index: number) => (
                          <li key={index} className="flex items-start space-x-2">
                            <SparklesIcon className="w-4 h-4 text-indigo-500 mt-0.5 flex-shrink-0" />
                            <span className="text-gray-700">{rec}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Learning Progress Tab */}
        {activeTab === 'learning' && (
          <div>
            <div className="bg-gradient-to-r from-indigo-50 to-purple-50 rounded-xl p-6 mb-6">
              <h3 className="text-xl font-semibold text-gray-900 mb-4">AI Learning Progress</h3>
              <p className="text-gray-600 mb-6">Monitor the AI system's learning progress and model performance.</p>
              
              <button
                onClick={handleModelRetrain}
                disabled={loading}
                className="bg-gradient-to-r from-indigo-600 to-purple-600 text-white px-6 py-3 rounded-xl hover:from-indigo-700 hover:to-purple-700 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed font-medium"
              >
                {loading ? 'Retraining...' : 'Retrain Models'}
              </button>
            </div>

            {learningProgress && (
              <div className="space-y-8">
                <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
                  <div className="bg-gradient-to-br from-indigo-50 to-indigo-100 rounded-xl p-6 border border-indigo-200">
                    <h3 className="font-semibold text-indigo-900 mb-2">Total Data Points</h3>
                    <p className="text-3xl font-bold text-indigo-700">{learningProgress.total_data_points}</p>
                  </div>
                  <div className="bg-gradient-to-br from-purple-50 to-purple-100 rounded-xl p-6 border border-purple-200">
                    <h3 className="font-semibold text-purple-900 mb-2">Prediction Accuracy</h3>
                    <p className="text-3xl font-bold text-purple-700">{(learningProgress.prediction_accuracy * 100).toFixed(1)}%</p>
                  </div>
                  <div className="bg-gradient-to-br from-pink-50 to-pink-100 rounded-xl p-6 border border-pink-200">
                    <h3 className="font-semibold text-pink-900 mb-2">Learning Stage</h3>
                    <p className={`text-2xl font-bold ${getLearningStageColor(learningProgress.learning_stage)}`}>
                      {learningProgress.learning_stage}
                    </p>
                  </div>
                  <div className="bg-gradient-to-br from-blue-50 to-blue-100 rounded-xl p-6 border border-blue-200">
                    <h3 className="font-semibold text-blue-900 mb-2">Active Models</h3>
                    <p className="text-3xl font-bold text-blue-700">{modelPerformance.length}</p>
                  </div>
                </div>

                <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
                  <h4 className="font-semibold text-gray-900 mb-4 flex items-center">
                    <ChartBarIcon className="w-5 h-5 mr-2 text-indigo-600" />
                    Data Distribution
                  </h4>
                  <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                    <div className="text-center">
                      <p className="text-2xl font-bold text-blue-600">{learningProgress.data_distribution.keywords}</p>
                      <p className="text-sm text-gray-600">Keywords</p>
                    </div>
                    <div className="text-center">
                      <p className="text-2xl font-bold text-green-600">{learningProgress.data_distribution.content}</p>
                      <p className="text-sm text-gray-600">Content</p>
                    </div>
                    <div className="text-center">
                      <p className="text-2xl font-bold text-purple-600">{learningProgress.data_distribution.backlinks}</p>
                      <p className="text-sm text-gray-600">Backlinks</p>
                    </div>
                    <div className="text-center">
                      <p className="text-2xl font-bold text-orange-600">{learningProgress.data_distribution.technical}</p>
                      <p className="text-sm text-gray-600">Technical</p>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}

        {/* Model Performance Tab */}
        {activeTab === 'models' && (
          <div>
            <div className="bg-gradient-to-r from-gray-50 to-slate-50 rounded-xl p-6 mb-6">
              <h3 className="text-xl font-semibold text-gray-900 mb-4">AI Model Performance</h3>
              <p className="text-gray-600 mb-6">Monitor the performance and accuracy of all AI models.</p>
            </div>

            <div className="space-y-6">
              {modelPerformance.map((model, index) => (
                <div key={index} className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
                  <div className="flex items-center justify-between mb-4">
                    <h4 className="text-lg font-semibold text-gray-900">{model.model_name}</h4>
                    <span className="px-3 py-1 bg-indigo-100 text-indigo-800 rounded-full text-sm font-medium">
                      {model.model_type}
                    </span>
                  </div>
                  
                  <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                    <div className="text-center">
                      <p className="text-2xl font-bold text-green-600">{(model.accuracy * 100).toFixed(1)}%</p>
                      <p className="text-sm text-gray-600">Accuracy</p>
                    </div>
                    <div className="text-center">
                      <p className="text-2xl font-bold text-blue-600">{model.mse.toFixed(3)}</p>
                      <p className="text-sm text-gray-600">MSE</p>
                    </div>
                    <div className="text-center">
                      <p className="text-2xl font-bold text-purple-600">{model.training_samples}</p>
                      <p className="text-sm text-gray-600">Training Samples</p>
                    </div>
                    <div className="text-center">
                      <p className="text-lg font-bold text-gray-600">v{model.version}</p>
                      <p className="text-sm text-gray-600">Version</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>

            {modelPerformance.length === 0 && (
              <div className="bg-gray-50 rounded-xl p-8 text-center">
                <BeakerIcon className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                <h3 className="text-lg font-medium text-gray-900 mb-2">No Models Trained Yet</h3>
                <p className="text-gray-600">Start using the AI features to collect data and train models.</p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default AISEO;
