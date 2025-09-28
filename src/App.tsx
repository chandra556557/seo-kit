import React, { Suspense, lazy, useEffect, useState } from 'react';
import { BrowserRouter as Router, Routes, Route, useLocation, useNavigate } from 'react-router-dom';
import { ThemeProvider } from './components/ui/ThemeProvider';
import { AccessibilityProvider, SkipLink } from './components/ui/AccessibilityProvider';
import Layout from './components/Layout';
import Dashboard from './components/Dashboard';
import { LoadingSpinner } from './components/ui/LoadingStates';

// Lazy load components for better performance
const SiteAudit = lazy(() => import('./components/SiteAudit'));
const KeywordResearch = lazy(() => import('./components/KeywordResearch'));
const CompetitorAnalysis = lazy(() => import('./components/CompetitorAnalysis'));
const LocalSEO = lazy(() => import('./components/LocalSEO'));
const ContentEditor = lazy(() => import('./components/ai-content/ContentEditor'));
const BulkAudit = lazy(() => import('./components/BulkAudit'));
const AISEO = lazy(() => import('./components/AISEO'));
const EmailMarketing = lazy(() => import('./components/EmailMarketing'));
const SocialListening = lazy(() => import('./components/SocialListening'));
const ContentMarketing = lazy(() => import('./components/ContentMarketing'));
const MarketingAutomation = lazy(() => import('./components/MarketingAutomation'));
const LeadGeneration = lazy(() => import('./components/LeadGeneration'));
const TranslationService = lazy(() => import('./components/ai-content/TranslationService'));
const IntegrationManagement = lazy(() => import('./components/IntegrationManagement'));

// Loading fallback component
const PageLoader = () => (
  <div className="flex items-center justify-center min-h-[400px]" role="status" aria-label="Loading page content">
    <LoadingSpinner size="lg" />
    <span className="sr-only">Loading page content...</span>
  </div>
);

function AppContent() {
  const location = useLocation();
  const navigate = useNavigate();
  const [currentTab, setCurrentTab] = useState('dashboard');

  // Map routes to tab IDs
  const routeToTabMap: { [key: string]: string } = {
    '/': 'dashboard',
    '/site-audit': 'site-audit',
    '/keyword-research': 'keywords',
    '/competitor-analysis': 'competitors',
    '/local-seo': 'local-seo',
    '/content-editor': 'ai-content-generation',
    '/bulk-audit': 'bulk-audit',
    '/ai-seo': 'ai-seo',
    '/email-marketing': 'email-marketing',
    '/social-listening': 'social-listening',
    '/content-marketing': 'content-marketing',
    '/marketing-automation': 'marketing-automation',
    '/lead-generation': 'lead-generation',
    '/translation': 'translation',
    '/integrations': 'integration-management'
  };

  // Map tab IDs to routes
  const tabToRouteMap: { [key: string]: string } = {
    'dashboard': '/',
    'site-audit': '/site-audit',
    'keywords': '/keyword-research',
    'competitors': '/competitor-analysis',
    'local-seo': '/local-seo',
    'ai-content-generation': '/content-editor',
    'bulk-audit': '/bulk-audit',
    'ai-seo': '/ai-seo',
    'email-marketing': '/email-marketing',
    'social-listening': '/social-listening',
    'content-marketing': '/content-marketing',
    'marketing-automation': '/marketing-automation',
    'lead-generation': '/lead-generation',
    'translation': '/translation',
    'integration-management': '/integrations'
  };

  // Update currentTab when route changes
  useEffect(() => {
    const tabId = routeToTabMap[location.pathname] || 'dashboard';
    setCurrentTab(tabId);
  }, [location.pathname]);

  // Handle tab change from Layout component
  const handleTabChange = (tabId: string) => {
    const route = tabToRouteMap[tabId] || '/';
    navigate(route);
  };

  return (
    <>
      <SkipLink />
      <Layout currentTab={currentTab} onTabChange={handleTabChange}>
        <main id="main-content" tabIndex={-1}>
          <Suspense fallback={<PageLoader />}>
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/site-audit" element={<SiteAudit />} />
              <Route path="/keyword-research" element={<KeywordResearch />} />
              <Route path="/competitor-analysis" element={<CompetitorAnalysis />} />
              <Route path="/local-seo" element={<LocalSEO />} />
              <Route path="/content-editor" element={<ContentEditor />} />
              <Route path="/bulk-audit" element={<BulkAudit />} />
              <Route path="/ai-seo" element={<AISEO />} />
              <Route path="/email-marketing" element={<EmailMarketing />} />
              <Route path="/social-listening" element={<SocialListening />} />
              <Route path="/content-marketing" element={<ContentMarketing />} />
              <Route path="/marketing-automation" element={<MarketingAutomation />} />
              <Route path="/lead-generation" element={<LeadGeneration />} />
              <Route path="/translation" element={<TranslationService />} />
              <Route path="/integrations" element={<IntegrationManagement />} />
            </Routes>
          </Suspense>
        </main>
      </Layout>
    </>
  );
}

function App() {
  return (
    <AccessibilityProvider>
      <ThemeProvider>
        <Router>
          <AppContent />
        </Router>
      </ThemeProvider>
    </AccessibilityProvider>
  );
}

export default App;