import React from 'react';
import {
  DocumentTextIcon,
  TagIcon,
  GlobeAltIcon,
  ShoppingBagIcon,
  ChatBubbleLeftRightIcon,
  NewspaperIcon,
  MegaphoneIcon,
  EnvelopeIcon
} from '@heroicons/react/24/outline';

interface ContentTemplate {
  id: string;
  name: string;
  description: string;
  icon: React.ComponentType<any>;
  category: string;
  fields: {
    name: string;
    label: string;
    type: 'text' | 'textarea' | 'select' | 'number';
    required: boolean;
    placeholder?: string;
    options?: string[];
  }[];
  example?: string;
}

interface ContentTemplatesProps {
  onSelectTemplate: (template: ContentTemplate) => void;
  selectedTemplate?: ContentTemplate | null;
}

const ContentTemplates: React.FC<ContentTemplatesProps> = ({
  onSelectTemplate,
  selectedTemplate
}) => {
  const templates: ContentTemplate[] = [
    {
      id: 'blog-post',
      name: 'Blog Post',
      description: 'SEO-optimized blog articles with engaging content',
      icon: DocumentTextIcon,
      category: 'Content',
      fields: [
        { name: 'topic', label: 'Topic', type: 'text', required: true, placeholder: 'Enter blog post topic' },
        { name: 'keywords', label: 'Target Keywords', type: 'text', required: true, placeholder: 'keyword1, keyword2, keyword3' },
        { name: 'tone', label: 'Tone', type: 'select', required: true, options: ['Professional', 'Casual', 'Friendly', 'Authoritative', 'Conversational'] },
        { name: 'length', label: 'Word Count', type: 'select', required: true, options: ['500-800', '800-1200', '1200-1500', '1500+'] },
        { name: 'audience', label: 'Target Audience', type: 'text', required: false, placeholder: 'Describe your target audience' }
      ],
      example: 'Generate a comprehensive blog post about sustainable living tips for beginners...'
    },
    {
      id: 'meta-description',
      name: 'Meta Description',
      description: 'Compelling meta descriptions for better click-through rates',
      icon: TagIcon,
      category: 'SEO',
      fields: [
        { name: 'page_title', label: 'Page Title', type: 'text', required: true, placeholder: 'Enter page title' },
        { name: 'keywords', label: 'Target Keywords', type: 'text', required: true, placeholder: 'primary keyword, secondary keyword' },
        { name: 'page_type', label: 'Page Type', type: 'select', required: true, options: ['Homepage', 'Product Page', 'Blog Post', 'Service Page', 'About Page', 'Contact Page'] },
        { name: 'unique_value', label: 'Unique Value Proposition', type: 'text', required: false, placeholder: 'What makes this page special?' }
      ],
      example: 'Create an engaging meta description for a sustainable fashion blog post...'
    },
    {
      id: 'product-description',
      name: 'Product Description',
      description: 'Persuasive product descriptions that convert',
      icon: ShoppingBagIcon,
      category: 'E-commerce',
      fields: [
        { name: 'product_name', label: 'Product Name', type: 'text', required: true, placeholder: 'Enter product name' },
        { name: 'features', label: 'Key Features', type: 'textarea', required: true, placeholder: 'List main features (one per line)' },
        { name: 'benefits', label: 'Benefits', type: 'textarea', required: true, placeholder: 'List key benefits (one per line)' },
        { name: 'target_audience', label: 'Target Audience', type: 'text', required: true, placeholder: 'Who is this product for?' },
        { name: 'keywords', label: 'SEO Keywords', type: 'text', required: false, placeholder: 'product keywords, category terms' }
      ],
      example: 'Write a compelling product description for an eco-friendly water bottle...'
    },
    {
      id: 'social-media-post',
      name: 'Social Media Post',
      description: 'Engaging social media content for various platforms',
      icon: ChatBubbleLeftRightIcon,
      category: 'Social Media',
      fields: [
        { name: 'platform', label: 'Platform', type: 'select', required: true, options: ['Facebook', 'Twitter', 'Instagram', 'LinkedIn', 'TikTok'] },
        { name: 'topic', label: 'Topic/Theme', type: 'text', required: true, placeholder: 'What is the post about?' },
        { name: 'call_to_action', label: 'Call to Action', type: 'select', required: true, options: ['Like & Share', 'Visit Website', 'Buy Now', 'Learn More', 'Sign Up', 'Comment'] },
        { name: 'hashtags', label: 'Hashtags', type: 'text', required: false, placeholder: '#hashtag1 #hashtag2 #hashtag3' },
        { name: 'tone', label: 'Tone', type: 'select', required: true, options: ['Fun', 'Professional', 'Inspirational', 'Educational', 'Promotional'] }
      ],
      example: 'Create an engaging Instagram post about healthy morning routines...'
    },
    {
      id: 'press-release',
      name: 'Press Release',
      description: 'Professional press releases for news and announcements',
      icon: NewspaperIcon,
      category: 'PR',
      fields: [
        { name: 'headline', label: 'Headline', type: 'text', required: true, placeholder: 'Enter press release headline' },
        { name: 'company_name', label: 'Company Name', type: 'text', required: true, placeholder: 'Your company name' },
        { name: 'announcement', label: 'Announcement', type: 'textarea', required: true, placeholder: 'What are you announcing?' },
        { name: 'location', label: 'Location', type: 'text', required: true, placeholder: 'City, State' },
        { name: 'contact_info', label: 'Contact Information', type: 'text', required: false, placeholder: 'Media contact details' }
      ],
      example: 'Write a press release announcing a new product launch...'
    },
    {
      id: 'ad-copy',
      name: 'Ad Copy',
      description: 'High-converting ad copy for paid campaigns',
      icon: MegaphoneIcon,
      category: 'Advertising',
      fields: [
        { name: 'platform', label: 'Ad Platform', type: 'select', required: true, options: ['Google Ads', 'Facebook Ads', 'Instagram Ads', 'LinkedIn Ads', 'Twitter Ads'] },
        { name: 'product_service', label: 'Product/Service', type: 'text', required: true, placeholder: 'What are you advertising?' },
        { name: 'target_audience', label: 'Target Audience', type: 'text', required: true, placeholder: 'Who is your ideal customer?' },
        { name: 'objective', label: 'Campaign Objective', type: 'select', required: true, options: ['Brand Awareness', 'Lead Generation', 'Sales', 'Traffic', 'App Downloads'] },
        { name: 'unique_selling_point', label: 'Unique Selling Point', type: 'text', required: true, placeholder: 'What makes you different?' }
      ],
      example: 'Create compelling ad copy for a fitness app targeting busy professionals...'
    },
    {
      id: 'email-subject',
      name: 'Email Subject Lines',
      description: 'Attention-grabbing email subject lines',
      icon: EnvelopeIcon,
      category: 'Email Marketing',
      fields: [
        { name: 'email_type', label: 'Email Type', type: 'select', required: true, options: ['Newsletter', 'Promotional', 'Welcome', 'Abandoned Cart', 'Re-engagement', 'Event Invitation'] },
        { name: 'content_theme', label: 'Content Theme', type: 'text', required: true, placeholder: 'What is the email about?' },
        { name: 'urgency_level', label: 'Urgency Level', type: 'select', required: true, options: ['Low', 'Medium', 'High'] },
        { name: 'personalization', label: 'Personalization', type: 'select', required: false, options: ['None', 'First Name', 'Location', 'Purchase History'] },
        { name: 'brand_tone', label: 'Brand Tone', type: 'select', required: true, options: ['Professional', 'Friendly', 'Playful', 'Urgent', 'Exclusive'] }
      ],
      example: 'Generate compelling subject lines for a summer sale email campaign...'
    },
    {
      id: 'landing-page-copy',
      name: 'Landing Page Copy',
      description: 'Conversion-focused landing page content',
      icon: GlobeAltIcon,
      category: 'Web Copy',
      fields: [
        { name: 'offer', label: 'Main Offer', type: 'text', required: true, placeholder: 'What are you offering?' },
        { name: 'target_audience', label: 'Target Audience', type: 'text', required: true, placeholder: 'Who is this for?' },
        { name: 'pain_points', label: 'Pain Points', type: 'textarea', required: true, placeholder: 'What problems does your offer solve?' },
        { name: 'benefits', label: 'Key Benefits', type: 'textarea', required: true, placeholder: 'List main benefits (one per line)' },
        { name: 'call_to_action', label: 'Call to Action', type: 'text', required: true, placeholder: 'What action should visitors take?' },
        { name: 'urgency', label: 'Urgency/Scarcity', type: 'text', required: false, placeholder: 'Limited time offer, limited quantity, etc.' }
      ],
      example: 'Write compelling landing page copy for an online course about digital marketing...'
    }
  ];

  const categories = [...new Set(templates.map(t => t.category))];

  const getIconComponent = (IconComponent: React.ComponentType<any>) => {
    return <IconComponent className="h-6 w-6" />;
  };

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200">
      <div className="border-b border-gray-200 p-4">
        <h2 className="text-lg font-semibold text-gray-900">Content Templates</h2>
        <p className="text-sm text-gray-600 mt-1">
          Choose a template to get started with AI-powered content generation
        </p>
      </div>

      <div className="p-4">
        {categories.map(category => (
          <div key={category} className="mb-6">
            <h3 className="text-sm font-semibold text-gray-700 mb-3 uppercase tracking-wide">
              {category}
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
              {templates
                .filter(template => template.category === category)
                .map(template => (
                  <button
                    key={template.id}
                    onClick={() => onSelectTemplate(template)}
                    className={`p-4 text-left rounded-lg border-2 transition-all hover:shadow-md ${
                      selectedTemplate?.id === template.id
                        ? 'border-blue-500 bg-blue-50'
                        : 'border-gray-200 hover:border-gray-300'
                    }`}
                  >
                    <div className="flex items-start space-x-3">
                      <div className={`flex-shrink-0 p-2 rounded-lg ${
                        selectedTemplate?.id === template.id
                          ? 'bg-blue-100 text-blue-600'
                          : 'bg-gray-100 text-gray-600'
                      }`}>
                        {getIconComponent(template.icon)}
                      </div>
                      <div className="flex-1 min-w-0">
                        <h4 className="text-sm font-semibold text-gray-900 mb-1">
                          {template.name}
                        </h4>
                        <p className="text-xs text-gray-600 mb-2">
                          {template.description}
                        </p>
                        <div className="text-xs text-gray-500">
                          {template.fields.length} fields
                        </div>
                      </div>
                    </div>
                  </button>
                ))}
            </div>
          </div>
        ))}
      </div>

      {selectedTemplate && (
        <div className="border-t border-gray-200 p-4 bg-gray-50">
          <h4 className="text-sm font-semibold text-gray-900 mb-2">
            Selected: {selectedTemplate.name}
          </h4>
          <p className="text-xs text-gray-600 mb-3">
            {selectedTemplate.description}
          </p>
          {selectedTemplate.example && (
            <div className="bg-white p-3 rounded border">
              <p className="text-xs text-gray-500 mb-1">Example:</p>
              <p className="text-xs text-gray-700">{selectedTemplate.example}</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default ContentTemplates;
export type { ContentTemplate };