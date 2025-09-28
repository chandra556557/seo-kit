import React, { useState, useEffect, useCallback } from 'react';
import { 
  PlusIcon, 
  SparklesIcon, 
  DocumentTextIcon, 
  ChartBarIcon,
  GlobeAltIcon,
  EyeIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon,
  InformationCircleIcon
} from '@heroicons/react/24/outline';
import ContentEditor from './ContentEditor';
import SEOScorePanel from './SEOScorePanel';
import ContentGapAnalysis from './ContentGapAnalysis';
import ContentTemplates from './ContentTemplates';
import TranslationService from './TranslationService';

interface ContentItem {
  id: number;
  title: string;
  content_type: string;
  content: string;
  meta_description: string;
  target_keywords: string[];
  seo_score?: number;
  created_at: string;
  status: 'draft' | 'published' | 'optimizing';
}

interface SEOAnalysis {
  overall_score: number;
  scores: Record<string, number>;
  suggestions: string[];
  keyword_analysis: Record<string, any>;
  content_stats: Record<string, any>;
}

const AIContentGenerator: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'generator' | 'gaps' | 'templates' | 'translations'>('generator');
  const [contentItems, setContentItems] = useState<ContentItem[]>([]);
  const [selectedContent, setSelectedContent] = useState<ContentItem | null>(null);
  const [isGenerating, setIsGenerating] = useState(false);
  const [seoAnalysis, setSeoAnalysis] = useState<SEOAnalysis | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  // Form state for new content generation
  const [contentForm, setContentForm] = useState({
    content_type: 'blog_post',
    topic: '',
    target_keywords: '',
    tone: 'professional',
    length: 'medium',
    language: 'en'
  });

  const tabs = [
    { id: 'generator', name: 'Content Generator', icon: SparklesIcon },
    { id: 'gaps', name: 'Gap Analysis', icon: ChartBarIcon },
    { id: 'templates', name: 'Templates', icon: DocumentTextIcon },
    { id: 'translations', name: 'Translations', icon: GlobeAltIcon }
  ];

  const contentTypes = [
    { value: 'blog_post', label: 'Blog Post' },
    { value: 'meta_description', label: 'Meta Description' },
    { value: 'product_description', label: 'Product Description' },
    { value: 'landing_page', label: 'Landing Page' },
    { value: 'social_post', label: 'Social Media Post' },
    { value: 'email_subject', label: 'Email Subject' },
    { value: 'ad_copy', label: 'Ad Copy' }
  ];

  const toneOptions = [
    { value: 'professional', label: 'Professional' },
    { value: 'casual', label: 'Casual' },
    { value: 'friendly', label: 'Friendly' },
    { value: 'authoritative', label: 'Authoritative' },
    { value: 'conversational', label: 'Conversational' }
  ];

  const lengthOptions = [
    { value: 'short', label: 'Short (100-300 words)' },
    { value: 'medium', label: 'Medium (300-800 words)' },
    { value: 'long', label: 'Long (800-1500 words)' },
    { value: 'very_long', label: 'Very Long (1500+ words)' }
  ];

  // Load existing content on component mount
  useEffect(() => {
    loadContentHistory();
  }, []);

  const loadContentHistory = async () => {
    try {
      const response = await fetch('/api/content/history');
      if (response.ok) {
        const data = await response.json();
        setContentItems(data.content || []);
      }
    } catch (error) {
      console.error('Error loading content history:', error);
    }
  };

  const generateContent = async () => {
    if (!contentForm.topic.trim()) {
      alert('Please enter a topic for content generation');
      return;
    }

    setIsGenerating(true);
    try {
      const keywords = contentForm.target_keywords.split(',').map(k => k.trim()).filter(k => k);
      
      const response = await fetch('/api/content/generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          content_type: contentForm.content_type,
          topic: contentForm.topic,
          target_keywords: keywords,
          tone: contentForm.tone,
          length: contentForm.length,
          language: contentForm.language,
          domain: window.location.hostname
        }),
      });

      if (response.ok) {
        const data = await response.json();
        const newContent: ContentItem = {
          id: data.content_id,
          title: data.title,
          content_type: contentForm.content_type,
          content: data.content,
          meta_description: data.meta_description,
          target_keywords: keywords,
          created_at: new Date().toISOString(),
          status: 'draft'
        };
        
        setContentItems(prev => [newContent, ...prev]);
        setSelectedContent(newContent);
        
        // Reset form
        setContentForm({
          content_type: 'blog_post',
          topic: '',
          target_keywords: '',
          tone: 'professional',
          length: 'medium',
          language: 'en'
        });
        
        // Automatically analyze SEO
        analyzeSEO(newContent);
      } else {
        const error = await response.json();
        alert(`Error generating content: ${error.error}`);
      }
    } catch (error) {
      console.error('Error generating content:', error);
      alert('Error generating content. Please try again.');
    } finally {
      setIsGenerating(false);
    }
  };

  const analyzeSEO = useCallback(async (content: ContentItem) => {
    setIsAnalyzing(true);
    try {
      // Ensure target_keywords is always an array
      const targetKeywords = Array.isArray(content.target_keywords) 
        ? content.target_keywords 
        : (content.target_keywords ? [content.target_keywords] : []);

      const response = await fetch('/api/content/seo-score', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          content_id: content.id,
          title: content.title || '',
          content: content.content || '',
          meta_description: content.meta_description || '',
          target_keywords: targetKeywords
        }),
      });

      if (response.ok) {
        const analysis = await response.json();
        setSeoAnalysis(analysis);
        
        // Update content item with SEO score
        setContentItems(prev => 
          prev.map(item => 
            item.id === content.id 
              ? { ...item, seo_score: analysis.seo_analysis?.overall_score || analysis.overall_score }
              : item
          )
        );
      } else {
        console.error('SEO analysis failed:', response.status, response.statusText);
        const errorData = await response.json().catch(() => ({}));
        console.error('Error details:', errorData);
      }
    } catch (error) {
      console.error('Error analyzing SEO:', error);
    } finally {
      setIsAnalyzing(false);
    }
  }, []);

  const handleContentUpdate = (updatedContent: string, updatedTitle?: string, updatedMetaDescription?: string) => {
    if (selectedContent) {
      const updated = {
        ...selectedContent,
        content: updatedContent,
        ...(updatedTitle && { title: updatedTitle }),
        ...(updatedMetaDescription && { meta_description: updatedMetaDescription })
      };
      
      setSelectedContent(updated);
      setContentItems(prev => 
        prev.map(item => item.id === updated.id ? updated : item)
      );
      
      // Re-analyze SEO after content update
      analyzeSEO(updated);
    }
  };

  const getSEOScoreColor = (score: number) => {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getSEOScoreBg = (score: number) => {
    if (score >= 80) return 'bg-green-100';
    if (score >= 60) return 'bg-yellow-100';
    return 'bg-red-100';
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">AI Content Generation</h1>
          <p className="text-gray-600">
            Generate SEO-optimized content with AI-powered tools, real-time scoring, and gap analysis
          </p>
        </div>

        {/* Tab Navigation */}
        <div className="border-b border-gray-200 mb-8">
          <nav className="-mb-px flex space-x-8">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id as any)}
                  className={`${
                    activeTab === tab.id
                      ? 'border-blue-500 text-blue-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  } whitespace-nowrap py-2 px-1 border-b-2 font-medium text-sm flex items-center space-x-2`}
                >
                  <Icon className="h-5 w-5" />
                  <span>{tab.name}</span>
                </button>
              );
            })}
          </nav>
        </div>

        {/* Content Generator Tab */}
        {activeTab === 'generator' && (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            {/* Content Generation Form */}
            <div className="lg:col-span-1">
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
                  <SparklesIcon className="h-5 w-5 mr-2 text-blue-500" />
                  Generate New Content
                </h2>

                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Content Type
                    </label>
                    <select
                      value={contentForm.content_type}
                      onChange={(e) => setContentForm(prev => ({ ...prev, content_type: e.target.value }))}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    >
                      {contentTypes.map(type => (
                        <option key={type.value} value={type.value}>{type.label}</option>
                      ))}
                    </select>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Topic/Subject
                    </label>
                    <input
                      type="text"
                      value={contentForm.topic}
                      onChange={(e) => setContentForm(prev => ({ ...prev, topic: e.target.value }))}
                      placeholder="Enter the main topic or subject"
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Target Keywords
                    </label>
                    <input
                      type="text"
                      value={contentForm.target_keywords}
                      onChange={(e) => setContentForm(prev => ({ ...prev, target_keywords: e.target.value }))}
                      placeholder="keyword1, keyword2, keyword3"
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                    <p className="text-xs text-gray-500 mt-1">Separate keywords with commas</p>
                  </div>

                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Tone
                      </label>
                      <select
                        value={contentForm.tone}
                        onChange={(e) => setContentForm(prev => ({ ...prev, tone: e.target.value }))}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      >
                        {toneOptions.map(tone => (
                          <option key={tone.value} value={tone.value}>{tone.label}</option>
                        ))}
                      </select>
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Length
                      </label>
                      <select
                        value={contentForm.length}
                        onChange={(e) => setContentForm(prev => ({ ...prev, length: e.target.value }))}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      >
                        {lengthOptions.map(length => (
                          <option key={length.value} value={length.value}>{length.label}</option>
                        ))}
                      </select>
                    </div>
                  </div>

                  <button
                    onClick={generateContent}
                    disabled={isGenerating || !contentForm.topic.trim()}
                    className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center"
                  >
                    {isGenerating ? (
                      <>
                        <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                        Generating...
                      </>
                    ) : (
                      <>
                        <PlusIcon className="h-4 w-4 mr-2" />
                        Generate Content
                      </>
                    )}
                  </button>
                </div>
              </div>

              {/* Content History */}
              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 mt-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Content</h3>
                <div className="space-y-3 max-h-96 overflow-y-auto">
                  {contentItems.map((item) => (
                    <div
                      key={item.id}
                      onClick={() => setSelectedContent(item)}
                      className={`p-3 rounded-lg border cursor-pointer transition-colors ${
                        selectedContent?.id === item.id
                          ? 'border-blue-500 bg-blue-50'
                          : 'border-gray-200 hover:border-gray-300'
                      }`}
                    >
                      <div className="flex items-start justify-between">
                        <div className="flex-1 min-w-0">
                          <h4 className="text-sm font-medium text-gray-900 truncate">
                            {item.title}
                          </h4>
                          <p className="text-xs text-gray-500 mt-1">
                            {item.content_type.replace('_', ' ')} • {new Date(item.created_at).toLocaleDateString()}
                          </p>
                        </div>
                        {item.seo_score && (
                          <div className={`ml-2 px-2 py-1 rounded text-xs font-medium ${getSEOScoreBg(item.seo_score)} ${getSEOScoreColor(item.seo_score)}`}>
                            {item.seo_score}
                          </div>
                        )}
                      </div>
                    </div>
                  ))}
                  {contentItems.length === 0 && (
                    <p className="text-gray-500 text-sm text-center py-4">
                      No content generated yet. Create your first piece of content!
                    </p>
                  )}
                </div>
              </div>
            </div>

            {/* Content Editor and SEO Panel */}
            <div className="lg:col-span-2">
              {selectedContent ? (
                <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
                  <div className="xl:col-span-2">
                    <ContentEditor
                      content={selectedContent}
                      onContentUpdate={handleContentUpdate}
                      isAnalyzing={isAnalyzing}
                    />
                  </div>
                  <div className="xl:col-span-1">
                    <SEOScorePanel
                      analysis={seoAnalysis}
                      isAnalyzing={isAnalyzing}
                      onReanalyze={() => selectedContent && analyzeSEO(selectedContent)}
                    />
                  </div>
                </div>
              ) : (
                <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-12 text-center">
                  <DocumentTextIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                  <h3 className="text-lg font-medium text-gray-900 mb-2">No Content Selected</h3>
                  <p className="text-gray-500">
                    Generate new content or select an existing item from the sidebar to start editing and optimizing.
                  </p>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Gap Analysis Tab */}
        {activeTab === 'gaps' && (
          <ContentGapAnalysis />
        )}

        {/* Templates Tab */}
        {activeTab === 'templates' && (
          <ContentTemplates onUseTemplate={(template) => {
            setContentForm(prev => ({
              ...prev,
              content_type: template.content_type,
              topic: template.title
            }));
            setActiveTab('generator');
          }} />
        )}

        {/* Translations Tab */}
        {activeTab === 'translations' && (
          <TranslationService contentItems={contentItems} />
        )}
      </div>
    </div>
  );
};

export default AIContentGenerator;