import React, { useState, useEffect } from 'react';
import {
  LanguageIcon,
  GlobeAltIcon,
  ArrowPathIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon,
  DocumentDuplicateIcon,
  ChartBarIcon,
  TagIcon,
  ClockIcon
} from '@heroicons/react/24/outline';

interface Translation {
  id: string;
  original_content: string;
  translated_content: string;
  source_language: string;
  target_language: string;
  seo_optimized: boolean;
  localized_keywords: string[];
  cultural_adaptations: string[];
  quality_score: number;
  created_at: string;
}

interface Language {
  code: string;
  name: string;
  flag: string;
  market_size?: string;
  seo_difficulty?: string;
}

interface TranslationServiceProps {
  content?: string;
  onTranslationComplete?: (translation: Translation) => void;
}

const TranslationService: React.FC<TranslationServiceProps> = ({
  content = '',
  onTranslationComplete
}) => {
  const [translations, setTranslations] = useState<Translation[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedLanguages, setSelectedLanguages] = useState<string[]>([]);
  const [sourceLanguage, setSourceLanguage] = useState('en');
  const [seoOptimization, setSeoOptimization] = useState(true);
  const [culturalAdaptation, setCulturalAdaptation] = useState(true);

  const supportedLanguages: Language[] = [
    { code: 'en', name: 'English', flag: '🇮🇳', market_size: 'Large', seo_difficulty: 'High' },
    { code: 'hi', name: 'Hindi (हिंदी)', flag: '🇮🇳', market_size: 'Very Large', seo_difficulty: 'Medium' },
    { code: 'ta', name: 'Tamil (தமிழ்)', flag: '🇮🇳', market_size: 'Large', seo_difficulty: 'Low' },
    { code: 'te', name: 'Telugu (తెలుగు)', flag: '🇮🇳', market_size: 'Large', seo_difficulty: 'Low' },
    { code: 'bn', name: 'Bengali (বাংলা)', flag: '🇮🇳', market_size: 'Large', seo_difficulty: 'Medium' },
    { code: 'mr', name: 'Marathi (मराठी)', flag: '🇮🇳', market_size: 'Medium', seo_difficulty: 'Low' },
    { code: 'gu', name: 'Gujarati (ગુજરાતી)', flag: '🇮🇳', market_size: 'Medium', seo_difficulty: 'Low' },
    { code: 'kn', name: 'Kannada (ಕನ್ನಡ)', flag: '🇮🇳', market_size: 'Medium', seo_difficulty: 'Low' },
    { code: 'ml', name: 'Malayalam (മലയാളം)', flag: '🇮🇳', market_size: 'Medium', seo_difficulty: 'Low' },
    { code: 'pa', name: 'Punjabi (ਪੰਜਾਬੀ)', flag: '🇮🇳', market_size: 'Medium', seo_difficulty: 'Low' },
    { code: 'ur', name: 'Urdu (اردو)', flag: '🇮🇳', market_size: 'Medium', seo_difficulty: 'Medium' },
    { code: 'or', name: 'Odia (ଓଡ଼ିଆ)', flag: '🇮🇳', market_size: 'Small', seo_difficulty: 'Low' },
    { code: 'as', name: 'Assamese (অসমীয়া)', flag: '🇮🇳', market_size: 'Small', seo_difficulty: 'Low' }
  ];

  const translateContent = async () => {
    if (!content.trim() || selectedLanguages.length === 0) {
      setError('Please provide content and select target languages');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/content-generation/translate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          content,
          source_language: sourceLanguage,
          target_languages: selectedLanguages,
          seo_optimized: seoOptimization,
          cultural_adaptation: culturalAdaptation
        }),
      });

      if (!response.ok) {
        throw new Error('Translation failed');
      }

      const data = await response.json();
      const newTranslations = data.translations || [];
      setTranslations(prev => [...prev, ...newTranslations]);
      
      // Notify parent component
      newTranslations.forEach((translation: Translation) => {
        onTranslationComplete?.(translation);
      });

    } catch (err) {
      setError(err instanceof Error ? err.message : 'Translation failed');
    } finally {
      setLoading(false);
    }
  };

  const toggleLanguage = (languageCode: string) => {
    setSelectedLanguages(prev => 
      prev.includes(languageCode)
        ? prev.filter(code => code !== languageCode)
        : [...prev, languageCode]
    );
  };

  const getQualityColor = (score: number) => {
    if (score >= 90) return 'text-green-600 bg-green-100';
    if (score >= 80) return 'text-blue-600 bg-blue-100';
    if (score >= 70) return 'text-yellow-600 bg-yellow-100';
    return 'text-red-600 bg-red-100';
  };

  const getQualityLabel = (score: number) => {
    if (score >= 90) return 'Excellent';
    if (score >= 80) return 'Good';
    if (score >= 70) return 'Fair';
    return 'Needs Review';
  };

  const getDifficultyColor = (difficulty: string) => {
    switch (difficulty?.toLowerCase()) {
      case 'low': return 'text-green-600 bg-green-100';
      case 'medium': return 'text-yellow-600 bg-yellow-100';
      case 'high': return 'text-red-600 bg-red-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  const copyToClipboard = async (text: string) => {
    try {
      await navigator.clipboard.writeText(text);
      // You could add a toast notification here
    } catch (err) {
      console.error('Failed to copy text:', err);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200">
      {/* Header */}
      <div className="border-b border-gray-200 p-4">
        <h2 className="text-lg font-semibold text-gray-900 flex items-center">
          <LanguageIcon className="h-5 w-5 mr-2 text-blue-500" />
          Multi-Language Translation
        </h2>
        <p className="text-sm text-gray-600 mt-1">
          AI-powered translation with SEO localization and cultural adaptation
        </p>
      </div>

      <div className="p-4 space-y-6">
        {/* Translation Settings */}
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Source Language
            </label>
            <select
              value={sourceLanguage}
              onChange={(e) => setSourceLanguage(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {supportedLanguages.map(lang => (
                <option key={lang.code} value={lang.code}>
                  {lang.flag} {lang.name}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Target Languages ({selectedLanguages.length} selected)
            </label>
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-2">
              {supportedLanguages
                .filter(lang => lang.code !== sourceLanguage)
                .map(lang => (
                <button
                  key={lang.code}
                  onClick={() => toggleLanguage(lang.code)}
                  className={`p-2 text-sm rounded-md border transition-colors ${
                    selectedLanguages.includes(lang.code)
                      ? 'bg-blue-100 border-blue-300 text-blue-800'
                      : 'bg-white border-gray-300 text-gray-700 hover:bg-gray-50'
                  }`}
                >
                  <div className="flex items-center space-x-2">
                    <span>{lang.flag}</span>
                    <span className="font-medium">{lang.name}</span>
                  </div>
                  <div className="flex items-center justify-between mt-1 text-xs">
                    <span className="text-gray-500">{lang.market_size}</span>
                    <span className={`px-1 py-0.5 rounded ${getDifficultyColor(lang.seo_difficulty)}`}>
                      {lang.seo_difficulty}
                    </span>
                  </div>
                </button>
              ))}
            </div>
          </div>

          <div className="flex items-center space-x-6">
            <label className="flex items-center">
              <input
                type="checkbox"
                checked={seoOptimization}
                onChange={(e) => setSeoOptimization(e.target.checked)}
                className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
              />
              <span className="ml-2 text-sm text-gray-700">SEO Optimization</span>
            </label>
            <label className="flex items-center">
              <input
                type="checkbox"
                checked={culturalAdaptation}
                onChange={(e) => setCulturalAdaptation(e.target.checked)}
                className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
              />
              <span className="ml-2 text-sm text-gray-700">Cultural Adaptation</span>
            </label>
          </div>

          <button
            onClick={translateContent}
            disabled={loading || !content.trim() || selectedLanguages.length === 0}
            className="w-full px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed flex items-center justify-center"
          >
            {loading ? (
              <>
                <ArrowPathIcon className="h-4 w-4 mr-2 animate-spin" />
                Translating...
              </>
            ) : (
              <>
                <GlobeAltIcon className="h-4 w-4 mr-2" />
                Translate Content
              </>
            )}
          </button>

          {error && (
            <div className="flex items-center p-3 bg-red-50 border border-red-200 rounded-md">
              <ExclamationTriangleIcon className="h-5 w-5 text-red-500 mr-2" />
              <span className="text-sm text-red-700">{error}</span>
            </div>
          )}
        </div>

        {/* Translation Results */}
        {translations.length > 0 && (
          <div>
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Translation Results</h3>
            <div className="space-y-4">
              {translations.map((translation) => {
                const targetLang = supportedLanguages.find(lang => lang.code === translation.target_language);
                return (
                  <div key={translation.id} className="border border-gray-200 rounded-lg p-4">
                    <div className="flex items-center justify-between mb-3">
                      <div className="flex items-center space-x-2">
                        <span className="text-2xl">{targetLang?.flag}</span>
                        <div>
                          <h4 className="font-semibold text-gray-900">{targetLang?.name}</h4>
                          <div className="flex items-center space-x-2 text-xs text-gray-500">
                            <span className="flex items-center">
                              <ClockIcon className="h-3 w-3 mr-1" />
                              {new Date(translation.created_at).toLocaleString()}
                            </span>
                            {translation.seo_optimized && (
                              <span className="flex items-center text-green-600">
                                <ChartBarIcon className="h-3 w-3 mr-1" />
                                SEO Optimized
                              </span>
                            )}
                          </div>
                        </div>
                      </div>
                      
                      <div className="flex items-center space-x-2">
                        <span className={`px-2 py-1 text-xs font-medium rounded-full ${getQualityColor(translation.quality_score)}`}>
                          {getQualityLabel(translation.quality_score)} ({translation.quality_score}%)
                        </span>
                        <button
                          onClick={() => copyToClipboard(translation.translated_content)}
                          className="p-1 text-gray-400 hover:text-gray-600 rounded"
                          title="Copy translation"
                        >
                          <DocumentDuplicateIcon className="h-4 w-4" />
                        </button>
                      </div>
                    </div>

                    <div className="bg-gray-50 p-3 rounded-md mb-3">
                      <p className="text-sm text-gray-800 whitespace-pre-wrap">
                        {translation.translated_content}
                      </p>
                    </div>

                    {/* Localized Keywords */}
                    {translation.localized_keywords.length > 0 && (
                      <div className="mb-3">
                        <h5 className="text-sm font-medium text-gray-700 mb-2 flex items-center">
                          <TagIcon className="h-4 w-4 mr-1" />
                          Localized Keywords
                        </h5>
                        <div className="flex flex-wrap gap-1">
                          {translation.localized_keywords.map((keyword, index) => (
                            <span
                              key={index}
                              className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-md"
                            >
                              {keyword}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Cultural Adaptations */}
                    {translation.cultural_adaptations.length > 0 && (
                      <div>
                        <h5 className="text-sm font-medium text-gray-700 mb-2">Cultural Adaptations</h5>
                        <ul className="text-xs text-gray-600 space-y-1">
                          {translation.cultural_adaptations.map((adaptation, index) => (
                            <li key={index} className="flex items-start">
                              <CheckCircleIcon className="h-3 w-3 text-green-500 mr-1 mt-0.5 flex-shrink-0" />
                              {adaptation}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {/* Quality Score Bar */}
                    <div className="mt-3">
                      <div className="flex items-center justify-between text-xs text-gray-500 mb-1">
                        <span>Translation Quality</span>
                        <span>{translation.quality_score}%</span>
                      </div>
                      <div className="w-full bg-gray-200 rounded-full h-1.5">
                        <div
                          className={`h-1.5 rounded-full ${
                            translation.quality_score >= 90 ? 'bg-green-500' :
                            translation.quality_score >= 80 ? 'bg-blue-500' :
                            translation.quality_score >= 70 ? 'bg-yellow-500' : 'bg-red-500'
                          }`}
                          style={{ width: `${translation.quality_score}%` }}
                        ></div>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* Empty State */}
        {translations.length === 0 && !loading && (
          <div className="text-center py-12">
            <GlobeAltIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">Ready to Translate</h3>
            <p className="text-gray-500">
              Select target languages and click "Translate Content" to generate localized versions.
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default TranslationService;