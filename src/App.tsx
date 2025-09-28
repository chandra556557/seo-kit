import React, { Suspense, lazy } from 'react';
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
  return (
    <>
      <SkipLink />
      <Layout>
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