import React from 'react';
import { Helmet } from 'react-helmet';
import AIContentGenerator from '../components/ai-content/AIContentGenerator';

const AIContentGenerationPage: React.FC = () => {
  return (
    <>
      <Helmet>
        <title>AI Content Generation - Project Bolt</title>
        <meta name="description" content="Generate SEO-optimized content with AI-powered tools including smart content creation, gap analysis, and real-time SEO scoring" />
      </Helmet>
      <AIContentGenerator />
    </>
  );
};

export default AIContentGenerationPage;