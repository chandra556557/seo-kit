import React, { useState, useEffect, useCallback, useRef } from 'react';
import { 
  PencilIcon, 
  EyeIcon, 
  DocumentDuplicateIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon
} from '@heroicons/react/24/outline';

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

interface ContentEditorProps {
  content: ContentItem;
  onContentUpdate: (content: string, title?: string, metaDescription?: string) => void;
  isAnalyzing: boolean;
}

interface LiveSuggestion {
  type: 'keyword' | 'length' | 'readability' | 'structure';
  message: string;
  severity: 'info' | 'warning' | 'error';
  position?: number;
}

const ContentEditor: React.FC<ContentEditorProps> = ({ 
  content, 
  onContentUpdate, 
  isAnalyzing 
}) => {
  const [editMode, setEditMode] = useState<'edit' | 'preview'>('edit');
  const [title, setTitle] = useState(content?.title || '');
  const [contentText, setContentText] = useState(content?.content || '');
  const [metaDescription, setMetaDescription] = useState(content?.meta_description || '');
  const [liveSuggestions, setLiveSuggestions] = useState<LiveSuggestion[]>([]);
  const [wordCount, setWordCount] = useState(0);
  const [characterCount, setCharacterCount] = useState(0);
  const [readingTime, setReadingTime] = useState(0);
  
  const contentRef = useRef<HTMLTextAreaElement>(null);
  const debounceRef = useRef<NodeJS.Timeout>();

  // Update local state when content prop changes
  useEffect(() => {
    setTitle(content?.title || '');
    setContentText(content?.content || '');
    setMetaDescription(content?.meta_description || '');
  }, [content]);

  // Calculate content statistics
  useEffect(() => {
    const words = contentText.trim().split(/\s+/).filter(word => word.length > 0);
    setWordCount(words.length);
    setCharacterCount(contentText.length);
    setReadingTime(Math.ceil(words.length / 200)); // Average reading speed: 200 words/minute
  }, [contentText]);

  // Live content analysis with debouncing
  const analyzeLiveContent = useCallback(async (text: string, titleText: string, metaText: string) => {
    if (!text.trim()) {
      setLiveSuggestions([]);
      return;
    }

    const suggestions: LiveSuggestion[] = [];
    const words = text.trim().split(/\s+/).filter(word => word.length > 0);
    const wordCount = words.length;

    // Word count suggestions
    if (wordCount < 300) {
      suggestions.push({
        type: 'length',
        message: `Content is short (${wordCount} words). Consider adding more detail for better SEO.`,
        severity: 'warning'
      });
    } else if (wordCount > 2000) {
      suggestions.push({
        type: 'length',
        message: `Content is very long (${wordCount} words). Consider breaking into sections.`,
        severity: 'info'
      });
    }

    // Keyword density analysis
    if (content.target_keywords.length > 0) {
      const primaryKeyword = content.target_keywords[0].toLowerCase();
      const textLower = text.toLowerCase();
      const keywordCount = (textLower.match(new RegExp(primaryKeyword, 'g')) || []).length;
      const density = (keywordCount / wordCount) * 100;

      if (density < 0.5) {
        suggestions.push({
          type: 'keyword',
          message: `Primary keyword "${primaryKeyword}" appears only ${keywordCount} times (${density.toFixed(1)}%). Consider using it more frequently.`,
          severity: 'warning'
        });
      } else if (density > 3) {
        suggestions.push({
          type: 'keyword',
          message: `Primary keyword "${primaryKeyword}" density is high (${density.toFixed(1)}%). Avoid keyword stuffing.`,
          severity: 'error'
        });
      }

      // Check if keyword is in title
      if (!titleText.toLowerCase().includes(primaryKeyword)) {
        suggestions.push({
          type: 'keyword',
          message: `Consider including the primary keyword "${primaryKeyword}" in the title.`,
          severity: 'warning'
        });
      }
    }

    // Readability suggestions
    const sentences = text.split(/[.!?]+/).filter(s => s.trim().length > 0);
    const avgWordsPerSentence = wordCount / sentences.length;
    
    if (avgWordsPerSentence > 25) {
      suggestions.push({
        type: 'readability',
        message: `Average sentence length is ${avgWordsPerSentence.toFixed(1)} words. Consider shorter sentences for better readability.`,
        severity: 'warning'
      });
    }

    // Structure suggestions
    const headings = (text.match(/<h[1-6][^>]*>.*?<\/h[1-6]>/gi) || []).length;
    if (wordCount > 500 && headings === 0) {
      suggestions.push({
        type: 'structure',
        message: 'Add headings (H2, H3) to improve content structure and readability.',
        severity: 'warning'
      });
    }

    // Meta description check
    if (!metaText.trim()) {
      suggestions.push({
        type: 'structure',
        message: 'Add a meta description to improve search result click-through rates.',
        severity: 'warning'
      });
    } else if (metaText.length < 120 || metaText.length > 160) {
      suggestions.push({
        type: 'structure',
        message: `Meta description is ${metaText.length} characters. Optimal length is 120-160 characters.`,
        severity: metaText.length < 120 ? 'warning' : 'info'
      });
    }

    setLiveSuggestions(suggestions);
  }, [content.target_keywords]);

  // Debounced content update
  const handleContentChange = useCallback((newContent: string) => {
    setContentText(newContent);
    
    // Clear existing timeout
    if (debounceRef.current) {
      clearTimeout(debounceRef.current);
    }

    // Set new timeout for analysis and update
    debounceRef.current = setTimeout(() => {
      onContentUpdate(newContent, title, metaDescription);
      analyzeLiveContent(newContent, title, metaDescription);
    }, 1000); // 1 second debounce
  }, [title, metaDescription, onContentUpdate, analyzeLiveContent]);

  const handleTitleChange = (newTitle: string) => {
    setTitle(newTitle);
    onContentUpdate(contentText, newTitle, metaDescription);
    analyzeLiveContent(contentText, newTitle, metaDescription);
  };

  const handleMetaDescriptionChange = (newMeta: string) => {
    setMetaDescription(newMeta);
    onContentUpdate(contentText, title, newMeta);
    analyzeLiveContent(contentText, title, newMeta);
  };

  const insertHeading = (level: number) => {
    const textarea = contentRef.current;
    if (!textarea) return;

    const start = textarea.selectionStart;
    const end = textarea.selectionEnd;
    const selectedText = contentText.substring(start, end) || 'Heading Text';
    const headingTag = `<h${level}>${selectedText}</h${level}>`;
    
    const newContent = contentText.substring(0, start) + headingTag + contentText.substring(end);
    handleContentChange(newContent);
    
    // Set cursor position after the inserted heading
    setTimeout(() => {
      textarea.focus();
      textarea.setSelectionRange(start + headingTag.length, start + headingTag.length);
    }, 0);
  };

  const insertKeyword = (keyword: string) => {
    const textarea = contentRef.current;
    if (!textarea) return;

    const start = textarea.selectionStart;
    const end = textarea.selectionEnd;
    
    const newContent = contentText.substring(0, start) + keyword + contentText.substring(end);
    handleContentChange(newContent);
    
    // Set cursor position after the inserted keyword
    setTimeout(() => {
      textarea.focus();
      textarea.setSelectionRange(start + keyword.length, start + keyword.length);
    }, 0);
  };

  const getSuggestionIcon = (severity: string) => {
    switch (severity) {
      case 'error':
        return <ExclamationTriangleIcon className="h-4 w-4 text-red-500" />;
      case 'warning':
        return <ExclamationTriangleIcon className="h-4 w-4 text-yellow-500" />;
      default:
        return <CheckCircleIcon className="h-4 w-4 text-blue-500" />;
    }
  };

  const getSuggestionBg = (severity: string) => {
    switch (severity) {
      case 'error':
        return 'bg-red-50 border-red-200';
      case 'warning':
        return 'bg-yellow-50 border-yellow-200';
      default:
        return 'bg-blue-50 border-blue-200';
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200">
      {/* Header */}
      <div className="border-b border-gray-200 p-4">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold text-gray-900">Content Editor</h2>
          <div className="flex items-center space-x-2">
            <button
              onClick={() => setEditMode('edit')}
              className={`px-3 py-1 rounded-md text-sm font-medium ${
                editMode === 'edit'
                  ? 'bg-blue-100 text-blue-700'
                  : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              <PencilIcon className="h-4 w-4 inline mr-1" />
              Edit
            </button>
            <button
              onClick={() => setEditMode('preview')}
              className={`px-3 py-1 rounded-md text-sm font-medium ${
                editMode === 'preview'
                  ? 'bg-blue-100 text-blue-700'
                  : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              <EyeIcon className="h-4 w-4 inline mr-1" />
              Preview
            </button>
          </div>
        </div>

        {/* Content Stats */}
        <div className="flex items-center space-x-6 mt-3 text-sm text-gray-500">
          <span>{wordCount} words</span>
          <span>{characterCount} characters</span>
          <span>{readingTime} min read</span>
          {isAnalyzing && (
            <span className="flex items-center text-blue-600">
              <div className="animate-spin rounded-full h-3 w-3 border-b-2 border-blue-600 mr-1"></div>
              Analyzing SEO...
            </span>
          )}
        </div>
      </div>

      <div className="p-4">
        {editMode === 'edit' ? (
          <div className="space-y-4">
            {/* Title Editor */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Title
              </label>
              <input
                type="text"
                value={title}
                onChange={(e) => handleTitleChange(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="Enter content title..."
              />
              <p className="text-xs text-gray-500 mt-1">
                {(title || '').length} characters (optimal: 30-60)
              </p>
            </div>

            {/* Meta Description Editor */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Meta Description
              </label>
              <textarea
                value={metaDescription}
                onChange={(e) => handleMetaDescriptionChange(e.target.value)}
                rows={2}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="Enter meta description..."
              />
              <p className="text-xs text-gray-500 mt-1">
                {(metaDescription || '').length} characters (optimal: 120-160)
              </p>
            </div>

            {/* Toolbar */}
            <div className="flex items-center space-x-2 py-2 border-t border-b border-gray-200">
              <button
                onClick={() => insertHeading(2)}
                className="px-2 py-1 text-sm bg-gray-100 hover:bg-gray-200 rounded"
              >
                H2
              </button>
              <button
                onClick={() => insertHeading(3)}
                className="px-2 py-1 text-sm bg-gray-100 hover:bg-gray-200 rounded"
              >
                H3
              </button>
              <div className="border-l border-gray-300 h-6 mx-2"></div>
              {content.target_keywords.map((keyword, index) => (
                <button
                  key={index}
                  onClick={() => insertKeyword(keyword)}
                  className="px-2 py-1 text-xs bg-blue-100 hover:bg-blue-200 text-blue-700 rounded"
                  title={`Insert keyword: ${keyword}`}
                >
                  {keyword}
                </button>
              ))}
            </div>

            {/* Content Editor */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Content
              </label>
              <textarea
                ref={contentRef}
                value={contentText}
                onChange={(e) => handleContentChange(e.target.value)}
                rows={20}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 font-mono text-sm"
                placeholder="Start writing your content..."
              />
            </div>

            {/* Live Suggestions */}
            {liveSuggestions.length > 0 && (
              <div className="space-y-2">
                <h4 className="text-sm font-medium text-gray-700">Live SEO Suggestions</h4>
                {liveSuggestions.map((suggestion, index) => (
                  <div
                    key={index}
                    className={`p-3 rounded-md border ${getSuggestionBg(suggestion.severity)}`}
                  >
                    <div className="flex items-start">
                      {getSuggestionIcon(suggestion.severity)}
                      <p className="ml-2 text-sm text-gray-700">{suggestion.message}</p>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        ) : (
          /* Preview Mode */
          <div className="prose max-w-none">
            <h1 className="text-2xl font-bold text-gray-900 mb-4">{title}</h1>
            {metaDescription && (
              <p className="text-gray-600 italic mb-6">{metaDescription}</p>
            )}
            <div 
              className="content-preview"
              dangerouslySetInnerHTML={{ __html: contentText }}
            />
          </div>
        )}
      </div>
    </div>
  );
};

export default ContentEditor;