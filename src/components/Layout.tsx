import React, { useState } from 'react';
import { 
  MagnifyingGlassIcon, 
  ChartBarIcon, 
  DocumentMagnifyingGlassIcon, 
  DocumentDuplicateIcon,
  SparklesIcon,
  Bars3Icon,
  XMarkIcon,
  BellIcon,
  UserCircleIcon,
  Cog6ToothIcon,
  HomeIcon,
  CpuChipIcon,
  ShareIcon,
  EyeIcon,
  EnvelopeIcon,
  UserGroupIcon,
  CurrencyDollarIcon,
  DocumentTextIcon,
  CogIcon,
  PuzzlePieceIcon,
  MapPinIcon,
  ChevronDownIcon,
  ChevronRightIcon,
  ArrowRightOnRectangleIcon,
  QuestionMarkCircleIcon
} from '@heroicons/react/24/outline';
import Breadcrumbs from './Breadcrumbs';
import { ThemeToggle, useTheme } from './ui/ThemeProvider';
import { useAccessibility } from './ui/AccessibilityProvider';

interface LayoutProps {
  children: React.ReactNode;
  currentTab: string;
  onTabChange: (tab: string) => void;
}

const Layout: React.FC<LayoutProps> = ({ children, currentTab, onTabChange }) => {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [expandedCategories, setExpandedCategories] = useState<string[]>(['main', 'seo']);

  const toggleCategory = (categoryId: string) => {
    setExpandedCategories(prev => 
      prev.includes(categoryId) 
        ? prev.filter(id => id !== categoryId)
        : [...prev, categoryId]
    );
  };

  const navigationCategories = [
    {
      id: 'main',
      name: 'Main',
      items: [
        { 
          id: 'dashboard', 
          name: 'Dashboard', 
          icon: HomeIcon,
          description: 'Overview and analytics'
        }
      ]
    },
    {
      id: 'seo',
      name: 'SEO Tools',
      icon: MagnifyingGlassIcon,
      items: [
        { 
          id: 'keywords', 
          name: 'Keyword Research', 
          icon: MagnifyingGlassIcon,
          description: 'Research and analyze keywords'
        },
        { 
          id: 'competitors', 
          name: 'Competitor Analysis', 
          icon: ChartBarIcon,
          description: 'Analyze competitor performance'
        },
        { 
          id: 'site-audit', 
          name: 'Site Audit', 
          icon: DocumentMagnifyingGlassIcon,
          description: 'Technical SEO audit'
        },
        { 
          id: 'bulk-audit', 
          name: 'Bulk Site Audit', 
          icon: DocumentDuplicateIcon,
          description: 'Audit multiple sites at once'
        },
        { 
          id: 'advanced-seo', 
          name: 'Advanced SEO', 
          icon: SparklesIcon,
          description: 'Advanced SEO tools'
        },
        { 
          id: 'ai-seo', 
          name: 'AI SEO Learning', 
          icon: CpuChipIcon,
          description: 'AI-powered SEO insights'
        },
        { 
          id: 'local-seo', 
          name: 'Local SEO', 
          icon: MapPinIcon,
          description: 'Local search optimization and geo-targeting'
        },
        { 
          id: 'ai-content-generation', 
          name: 'AI Content Generation', 
          icon: SparklesIcon,
          description: 'AI-powered content creation with SEO optimization'
        }
      ]
    },
    {
      id: 'marketing',
      name: 'Marketing',
      icon: ShareIcon,
      items: [
        { 
          id: 'social-media', 
          name: 'Social Media', 
          icon: ShareIcon,
          description: 'Social media management'
        },
        { 
          id: 'social-listening', 
          name: 'Social Listening', 
          icon: EyeIcon,
          description: 'Monitor social conversations'
        },
        { 
          id: 'email-marketing', 
          name: 'Email Marketing', 
          icon: EnvelopeIcon,
          description: 'Email campaigns and analytics'
        },
        { 
          id: 'content-marketing', 
          name: 'Content Marketing', 
          icon: DocumentTextIcon,
          description: 'Content calendar and performance tracking'
        },
        { 
          id: 'marketing-automation', 
          name: 'Marketing Automation', 
          icon: CogIcon,
          description: 'Automated workflows and campaigns'
        },
        { 
          id: 'paid-advertising', 
          name: 'Paid Advertising', 
          icon: CurrencyDollarIcon,
          description: 'Google Ads and Facebook Ads management'
        }
      ]
    },
    {
      id: 'analytics',
      name: 'Analytics & Tools',
      icon: ChartBarIcon,
      items: [
        { 
          id: 'lead-generation', 
          name: 'Lead Generation', 
          icon: UserGroupIcon,
          description: 'Lead capture forms and management'
        },
        { 
          id: 'analytics-reporting', 
          name: 'Analytics & Reporting', 
          icon: ChartBarIcon,
          description: 'Advanced analytics and custom reports'
        },
        { 
          id: 'integration-management', 
          name: 'Integration Management', 
          icon: PuzzlePieceIcon,
          description: 'Manage third-party integrations and APIs'
        }
      ]
    }
  ];

  // Generate breadcrumbs based on current tab
  const getBreadcrumbs = () => {
    const breadcrumbs = [{ label: 'Dashboard', href: '#dashboard' }];
    
    for (const category of navigationCategories) {
      const item = category.items.find(item => item.id === currentTab);
      if (item && item.id !== 'dashboard') {
        if (category.id !== 'main') {
          breadcrumbs.push({ label: category.name });
        }
        breadcrumbs.push({ label: item.name, current: true });
        break;
      }
    }
    
    return breadcrumbs;
  };

  return (
    <div className="min-h-screen bg-neutral-50 dark:bg-neutral-900 flex">
      {/* Mobile sidebar overlay */}
      {sidebarOpen && (
        <div className="fixed inset-0 z-40 lg:hidden">
          <div className="fixed inset-0 bg-secondary-900/50 backdrop-blur-sm" onClick={() => setSidebarOpen(false)} />
        </div>
      )}

      {/* Sidebar */}
      <div className={`fixed inset-y-0 left-0 z-50 w-72 bg-white dark:bg-neutral-800 shadow-hard transform transition-transform duration-300 ease-in-out lg:translate-x-0 lg:static lg:inset-0 lg:z-auto lg:flex-shrink-0 flex flex-col border-r border-secondary-200/50 dark:border-neutral-700 ${
        sidebarOpen ? 'translate-x-0' : '-translate-x-full'
      }`}>
        {/* Sidebar Header */}
        <div className="flex items-center justify-between h-20 px-6 border-b border-secondary-200/50 dark:border-neutral-700 bg-gradient-to-r from-primary-600 to-primary-700 flex-shrink-0">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 bg-white/20 backdrop-blur-sm rounded-xl flex items-center justify-center border border-white/30">
              <MagnifyingGlassIcon className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-white">SEO Analytics</h1>
              <p className="text-xs text-primary-100">Enterprise Platform</p>
            </div>
          </div>
          <button
            onClick={() => setSidebarOpen(false)}
            className="lg:hidden p-2 rounded-lg text-white/80 hover:text-white hover:bg-white/10 transition-colors duration-200"
          >
            <XMarkIcon className="w-5 h-5" />
          </button>
        </div>

        {/* Navigation */}
        <nav className="flex-1 px-4 py-6 space-y-2 overflow-y-auto scrollbar-thin">
          {navigationCategories.map((category) => (
            <div key={category.id} className="space-y-1">
              {category.id === 'main' ? (
                // Render main items directly without category header
                category.items.map((item) => {
                  const isActive = currentTab === item.id;
                  return (
                    <button
                      key={item.id}
                      onClick={() => {
                        onTabChange(item.id);
                        setSidebarOpen(false);
                      }}
                      className={`w-full group flex items-center px-4 py-3 text-sm font-medium rounded-xl transition-all duration-200 ${
                        isActive
                          ? 'bg-primary-50 dark:bg-primary-900/50 text-primary-700 dark:text-primary-300 shadow-soft border border-primary-200/50'
                          : 'text-secondary-700 dark:text-neutral-300 hover:bg-secondary-50 dark:hover:bg-neutral-700 hover:text-secondary-900 dark:hover:text-neutral-200'
                      }`}
                    >
                      <item.icon className={`w-5 h-5 mr-3 ${
                        isActive ? 'text-primary-600 dark:text-primary-400' : 'text-secondary-500 dark:text-neutral-400 group-hover:text-secondary-700 dark:group-hover:text-neutral-300'
                      }`} />
                      <div className="flex-1 text-left">
                        <div className="font-medium">{item.name}</div>
                        <div className={`text-xs ${
                          isActive ? 'text-primary-600 dark:text-primary-400' : 'text-secondary-500 dark:text-neutral-400'
                        }`}>
                          {item.description}
                        </div>
                      </div>
                    </button>
                  );
                })
              ) : (
                // Render category with collapsible items
                <>
                  <button
                    onClick={() => toggleCategory(category.id)}
                    className="w-full flex items-center justify-between px-4 py-3 text-sm font-semibold text-secondary-800 dark:text-neutral-200 hover:bg-secondary-50 dark:hover:bg-neutral-700 rounded-xl transition-all duration-200 group"
                  >
                    <div className="flex items-center">
                      <category.icon className="w-5 h-5 mr-3 text-secondary-600 dark:text-neutral-400 group-hover:text-secondary-800 dark:group-hover:text-neutral-200" />
                      {category.name}
                    </div>
                    <ChevronRightIcon className={`w-4 h-4 text-secondary-500 dark:text-neutral-400 transition-transform duration-200 ${
                      expandedCategories.includes(category.id) ? 'rotate-90' : ''
                    }`} />
                  </button>
                  
                  {expandedCategories.includes(category.id) && (
                    <div className="ml-4 space-y-1 animate-slide-down">
                      {category.items.map((item) => {
                        const isActive = currentTab === item.id;
                        return (
                          <button
                            key={item.id}
                            onClick={() => {
                              onTabChange(item.id);
                              setSidebarOpen(false);
                            }}
                            className={`w-full group flex items-center px-4 py-2.5 text-sm font-medium rounded-lg transition-all duration-200 ${
                              isActive
                                ? 'bg-primary-50 dark:bg-primary-900/50 text-primary-700 dark:text-primary-300 shadow-soft border border-primary-200/50'
                                : 'text-secondary-600 dark:text-neutral-400 hover:bg-secondary-50 dark:hover:bg-neutral-700 hover:text-secondary-800 dark:hover:text-neutral-200'
                            }`}
                          >
                            <item.icon className={`w-4 h-4 mr-3 ${
                              isActive ? 'text-primary-600 dark:text-primary-400' : 'text-secondary-500 dark:text-neutral-500 group-hover:text-secondary-700 dark:group-hover:text-neutral-300'
                            }`} />
                            <div className="flex-1 text-left">
                              <div className="font-medium">{item.name}</div>
                              <div className={`text-xs ${
                                isActive ? 'text-primary-600 dark:text-primary-400' : 'text-secondary-500 dark:text-neutral-400'
                              }`}>
                                {item.description}
                              </div>
                            </div>
                          </button>
                        );
                      })}
                    </div>
                  )}
                </>
              )}
            </div>
          ))}
        </nav>

        {/* Sidebar Footer */}
        <div className="p-4 border-t border-secondary-200/50 dark:border-neutral-700 bg-secondary-50/50 dark:bg-neutral-800/50">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-gradient-to-r from-primary-600 to-primary-700 rounded-xl flex items-center justify-center">
                <span className="text-sm font-semibold text-white">A</span>
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-semibold text-secondary-900 dark:text-white truncate">Admin User</p>
                <p className="text-xs text-secondary-500 dark:text-neutral-400">admin@company.com</p>
              </div>
            </div>
            <ThemeToggle />
          </div>
          
          <div className="flex space-x-2">
            <button className="flex-1 btn-ghost btn-sm">
              <Cog6ToothIcon className="w-4 h-4 mr-2" />
              Settings
            </button>
            <button className="flex-1 btn-ghost btn-sm">
              <QuestionMarkCircleIcon className="w-4 h-4 mr-2" />
              Help
            </button>
          </div>
        </div>
      </div>

      {/* Main content */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top header */}
        <header className="bg-white dark:bg-neutral-800 shadow-soft border-b border-secondary-200/50 dark:border-neutral-700 flex-shrink-0 sticky top-0 z-30">
          <div className="flex items-center justify-between h-16 px-4 sm:px-6 lg:px-8">
            <div className="flex items-center space-x-4">
              <button
                onClick={() => setSidebarOpen(true)}
                className="lg:hidden p-2 rounded-lg text-secondary-500 dark:text-neutral-400 hover:text-secondary-700 dark:hover:text-neutral-200 hover:bg-secondary-100 dark:hover:bg-neutral-700 transition-colors duration-200"
              >
                <Bars3Icon className="w-6 h-6" />
              </button>

              {/* Breadcrumbs */}
              <Breadcrumbs items={getBreadcrumbs()} className="hidden sm:flex" />
            </div>

            <div className="flex items-center space-x-4">
              {/* Search */}
              <div className="hidden md:block relative">
                <div className="relative">
                  <input
                    type="text"
                    placeholder="Search..."
                    className="w-80 pl-10 pr-4 py-2.5 border border-secondary-300 dark:border-neutral-600 rounded-xl focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 text-sm bg-white dark:bg-neutral-700 dark:text-white dark:placeholder-neutral-400 transition-all duration-200"
                  />
                  <MagnifyingGlassIcon className="absolute left-3 top-3 w-4 h-4 text-secondary-400 dark:text-neutral-500" />
                </div>
              </div>

              {/* Notifications */}
              <button className="relative p-2.5 text-secondary-500 dark:text-neutral-400 hover:text-secondary-700 dark:hover:text-neutral-200 hover:bg-secondary-100 dark:hover:bg-neutral-700 rounded-xl transition-colors duration-200">
                <BellIcon className="w-5 h-5" />
                <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-danger-500 rounded-full animate-pulse"></span>
              </button>

              {/* User menu */}
              <div className="flex items-center space-x-3">
                <div className="hidden md:block text-right">
                  <p className="text-sm font-semibold text-secondary-900 dark:text-white">Admin User</p>
                  <p className="text-xs text-secondary-500 dark:text-neutral-400">Administrator</p>
                </div>
                <div className="w-10 h-10 bg-gradient-to-r from-primary-600 to-primary-700 rounded-xl flex items-center justify-center shadow-soft">
                  <span className="text-sm font-semibold text-white">A</span>
                </div>
              </div>
            </div>
          </div>
        </header>

        {/* Page content */}
        <main className="flex-1 p-4 sm:p-6 lg:p-8 bg-neutral-50 dark:bg-neutral-900">
          <div className="max-w-7xl mx-auto">
            {children}
          </div>
        </main>
      </div>
    </div>
  );
};

export default Layout;