import React, { useState, useEffect } from 'react';
import {
  ChartBarIcon,
  ArrowUpIcon,
  ArrowDownIcon,
  EyeIcon,
  CursorArrowRaysIcon,
  UserGroupIcon,
  GlobeAltIcon,
  ArrowTrendingUpIcon,
  ArrowTrendingDownIcon,
  CalendarIcon,
  ClockIcon,
  DevicePhoneMobileIcon,
  ComputerDesktopIcon,
  ChevronRightIcon,
  ArrowTopRightOnSquareIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
  InformationCircleIcon
} from '@heroicons/react/24/outline';

interface MetricCardProps {
  title: string;
  value: string | number;
  change: number;
  changeType: 'increase' | 'decrease' | 'neutral';
  icon: React.ComponentType<any>;
  description?: string;
  trend?: number[];
}

const MetricCard: React.FC<MetricCardProps> = ({ 
  title, 
  value, 
  change, 
  changeType, 
  icon: Icon, 
  description,
  trend = []
}) => {
  const getChangeColor = () => {
    switch (changeType) {
      case 'increase': return 'text-success-600';
      case 'decrease': return 'text-danger-600';
      default: return 'text-secondary-600';
    }
  };

  const getChangeIcon = () => {
    switch (changeType) {
      case 'increase': return ArrowUpIcon;
      case 'decrease': return ArrowDownIcon;
      default: return null;
    }
  };

  const ChangeIcon = getChangeIcon();

  return (
    <div className="card group hover:shadow-hard transition-all duration-300 hover:-translate-y-1">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center space-x-3 mb-3">
            <div className="w-12 h-12 bg-primary-50 rounded-xl flex items-center justify-center group-hover:bg-primary-100 transition-colors duration-200">
              <Icon className="w-6 h-6 text-primary-600" />
            </div>
            <div>
              <h3 className="text-sm font-medium text-secondary-600 uppercase tracking-wide">{title}</h3>
              <p className="text-2xl font-bold text-secondary-900 mt-1">{value}</p>
            </div>
          </div>
          
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              {ChangeIcon && (
                <div className={`flex items-center space-x-1 ${getChangeColor()}`}>
                  <ChangeIcon className="w-4 h-4" />
                  <span className="text-sm font-semibold">{Math.abs(change)}%</span>
                </div>
              )}
              <span className="text-xs text-secondary-500">vs last period</span>
            </div>
            
            {trend.length > 0 && (
              <div className="flex items-center space-x-1">
                {trend.map((point, index) => (
                  <div
                    key={index}
                    className="w-1 bg-primary-300 rounded-full"
                    style={{ height: `${Math.max(4, point * 20)}px` }}
                  />
                ))}
              </div>
            )}
          </div>
          
          {description && (
            <p className="text-xs text-secondary-500 mt-2">{description}</p>
          )}
        </div>
      </div>
    </div>
  );
};

interface AlertCardProps {
  type: 'success' | 'warning' | 'danger' | 'info';
  title: string;
  message: string;
  action?: string;
}

const AlertCard: React.FC<AlertCardProps> = ({ type, title, message, action }) => {
  const getAlertStyles = () => {
    switch (type) {
      case 'success':
        return {
          bg: 'bg-success-50',
          border: 'border-success-200',
          icon: CheckCircleIcon,
          iconColor: 'text-success-600',
          titleColor: 'text-success-800',
          messageColor: 'text-success-700'
        };
      case 'warning':
        return {
          bg: 'bg-warning-50',
          border: 'border-warning-200',
          icon: ExclamationTriangleIcon,
          iconColor: 'text-warning-600',
          titleColor: 'text-warning-800',
          messageColor: 'text-warning-700'
        };
      case 'danger':
        return {
          bg: 'bg-danger-50',
          border: 'border-danger-200',
          icon: ExclamationTriangleIcon,
          iconColor: 'text-danger-600',
          titleColor: 'text-danger-800',
          messageColor: 'text-danger-700'
        };
      default:
        return {
          bg: 'bg-primary-50',
          border: 'border-primary-200',
          icon: InformationCircleIcon,
          iconColor: 'text-primary-600',
          titleColor: 'text-primary-800',
          messageColor: 'text-primary-700'
        };
    }
  };

  const styles = getAlertStyles();
  const Icon = styles.icon;

  return (
    <div className={`${styles.bg} ${styles.border} border rounded-xl p-4`}>
      <div className="flex items-start space-x-3">
        <Icon className={`w-5 h-5 ${styles.iconColor} flex-shrink-0 mt-0.5`} />
        <div className="flex-1">
          <h4 className={`text-sm font-semibold ${styles.titleColor}`}>{title}</h4>
          <p className={`text-sm ${styles.messageColor} mt-1`}>{message}</p>
          {action && (
            <button className="text-sm font-medium text-primary-600 hover:text-primary-700 mt-2 flex items-center space-x-1">
              <span>{action}</span>
              <ArrowTopRightOnSquareIcon className="w-4 h-4" />
            </button>
          )}
        </div>
      </div>
    </div>
  );
};

const Dashboard: React.FC = () => {
  const [timeRange, setTimeRange] = useState('7d');
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Simulate loading
    const timer = setTimeout(() => setIsLoading(false), 1500);
    return () => clearTimeout(timer);
  }, []);

  const metrics = [
    {
      title: 'Total Visitors',
      value: '24,847',
      change: 12.5,
      changeType: 'increase' as const,
      icon: UserGroupIcon,
      description: 'Unique visitors this period',
      trend: [0.3, 0.5, 0.4, 0.8, 0.6, 0.9, 0.7]
    },
    {
      title: 'Page Views',
      value: '89,234',
      change: 8.2,
      changeType: 'increase' as const,
      icon: EyeIcon,
      description: 'Total page views',
      trend: [0.4, 0.6, 0.5, 0.7, 0.8, 0.6, 0.9]
    },
    {
      title: 'Bounce Rate',
      value: '34.2%',
      change: -5.1,
      changeType: 'decrease' as const,
      icon: CursorArrowRaysIcon,
      description: 'Visitors who left after one page',
      trend: [0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2]
    },
    {
      title: 'Avg. Session',
      value: '3m 42s',
      change: 15.3,
      changeType: 'increase' as const,
      icon: ClockIcon,
      description: 'Average session duration',
      trend: [0.2, 0.4, 0.3, 0.6, 0.5, 0.7, 0.8]
    }
  ];

  const topPages = [
    { path: '/home', views: 12847, change: 8.2 },
    { path: '/products', views: 9234, change: -2.1 },
    { path: '/about', views: 7891, change: 15.6 },
    { path: '/contact', views: 5432, change: 3.4 },
    { path: '/blog', views: 4321, change: 22.1 }
  ];

  const deviceStats = [
    { type: 'Desktop', percentage: 58.3, icon: ComputerDesktopIcon },
    { type: 'Mobile', percentage: 35.7, icon: DevicePhoneMobileIcon },
    { type: 'Tablet', percentage: 6.0, icon: DevicePhoneMobileIcon }
  ];

  const alerts = [
    {
      type: 'success' as const,
      title: 'SEO Optimization Complete',
      message: 'Your site audit has been completed with 95% optimization score.',
      action: 'View Report'
    },
    {
      type: 'warning' as const,
      title: 'High Bounce Rate Detected',
      message: 'Landing page bounce rate increased by 15% in the last 24 hours.',
      action: 'Investigate'
    },
    {
      type: 'info' as const,
      title: 'New Integration Available',
      message: 'Google Analytics 4 integration is now available for enhanced tracking.',
      action: 'Set Up'
    }
  ];

  if (isLoading) {
    return (
      <div className="space-y-6">
        {/* Loading skeleton */}
        <div className="flex items-center justify-between">
          <div className="space-y-2">
            <div className="h-8 bg-secondary-200 rounded-lg w-48 animate-pulse"></div>
            <div className="h-4 bg-secondary-200 rounded w-64 animate-pulse"></div>
          </div>
          <div className="h-10 bg-secondary-200 rounded-lg w-32 animate-pulse"></div>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {[...Array(4)].map((_, i) => (
            <div key={i} className="card">
              <div className="animate-pulse">
                <div className="flex items-center space-x-3 mb-4">
                  <div className="w-12 h-12 bg-secondary-200 rounded-xl"></div>
                  <div className="space-y-2">
                    <div className="h-4 bg-secondary-200 rounded w-20"></div>
                    <div className="h-6 bg-secondary-200 rounded w-16"></div>
                  </div>
                </div>
                <div className="h-4 bg-secondary-200 rounded w-24"></div>
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between space-y-4 sm:space-y-0">
        <div>
          <h1 className="text-3xl font-bold text-secondary-900">Analytics Dashboard</h1>
          <p className="text-secondary-600 mt-2">Monitor your website performance and SEO metrics</p>
        </div>
        
        <div className="flex items-center space-x-3">
          <select 
            value={timeRange}
            onChange={(e) => setTimeRange(e.target.value)}
            className="form-select"
          >
            <option value="24h">Last 24 hours</option>
            <option value="7d">Last 7 days</option>
            <option value="30d">Last 30 days</option>
            <option value="90d">Last 90 days</option>
          </select>
          
          <button className="btn-primary">
            <CalendarIcon className="w-4 h-4 mr-2" />
            Custom Range
          </button>
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {metrics.map((metric, index) => (
          <MetricCard key={index} {...metric} />
        ))}
      </div>

      {/* Alerts */}
      <div className="space-y-4">
        <h2 className="text-xl font-semibold text-secondary-900">Recent Alerts</h2>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          {alerts.map((alert, index) => (
            <AlertCard key={index} {...alert} />
          ))}
        </div>
      </div>

      {/* Analytics Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Top Pages */}
        <div className="lg:col-span-2">
          <div className="card">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-lg font-semibold text-secondary-900">Top Pages</h3>
              <button className="text-sm text-primary-600 hover:text-primary-700 font-medium flex items-center space-x-1">
                <span>View All</span>
                <ChevronRightIcon className="w-4 h-4" />
              </button>
            </div>
            
            <div className="space-y-4">
              {topPages.map((page, index) => (
                <div key={index} className="flex items-center justify-between p-4 bg-secondary-50 rounded-lg hover:bg-secondary-100 transition-colors duration-200">
                  <div className="flex items-center space-x-4">
                    <div className="w-8 h-8 bg-primary-100 rounded-lg flex items-center justify-center">
                      <span className="text-sm font-semibold text-primary-700">{index + 1}</span>
                    </div>
                    <div>
                      <p className="font-medium text-secondary-900">{page.path}</p>
                      <p className="text-sm text-secondary-600">{page.views.toLocaleString()} views</p>
                    </div>
                  </div>
                  
                  <div className={`flex items-center space-x-1 ${
                    page.change > 0 ? 'text-success-600' : 'text-danger-600'
                  }`}>
                    {page.change > 0 ? (
                      <ArrowTrendingUpIcon className="w-4 h-4" />
              ) : (
                <ArrowTrendingDownIcon className="w-4 h-4" />
                    )}
                    <span className="text-sm font-semibold">{Math.abs(page.change)}%</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Device Stats */}
        <div className="space-y-6">
          <div className="card">
            <h3 className="text-lg font-semibold text-secondary-900 mb-6">Device Breakdown</h3>
            
            <div className="space-y-4">
              {deviceStats.map((device, index) => (
                <div key={index} className="space-y-2">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-3">
                      <device.icon className="w-5 h-5 text-secondary-600" />
                      <span className="font-medium text-secondary-900">{device.type}</span>
                    </div>
                    <span className="text-sm font-semibold text-secondary-700">{device.percentage}%</span>
                  </div>
                  
                  <div className="w-full bg-secondary-200 rounded-full h-2">
                    <div 
                      className="bg-gradient-to-r from-primary-500 to-primary-600 h-2 rounded-full transition-all duration-500"
                      style={{ width: `${device.percentage}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Quick Actions */}
          <div className="card">
            <h3 className="text-lg font-semibold text-secondary-900 mb-4">Quick Actions</h3>
            
            <div className="space-y-3">
              <button className="w-full btn-ghost justify-start">
                <ChartBarIcon className="w-5 h-5 mr-3" />
                Generate Report
              </button>
              <button className="w-full btn-ghost justify-start">
                <GlobeAltIcon className="w-5 h-5 mr-3" />
                Run Site Audit
              </button>
              <button className="w-full btn-ghost justify-start">
                <UserGroupIcon className="w-5 h-5 mr-3" />
                Analyze Audience
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Performance Summary */}
      <div className="card">
        <div className="flex items-center justify-between mb-6">
          <h3 className="text-lg font-semibold text-secondary-900">Performance Summary</h3>
          <div className="flex items-center space-x-2">
            <span className="text-sm text-secondary-600">Last updated:</span>
            <span className="text-sm font-medium text-secondary-900">2 minutes ago</span>
          </div>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="text-center p-6 bg-success-50 rounded-xl border border-success-200">
            <div className="w-16 h-16 bg-success-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <CheckCircleIcon className="w-8 h-8 text-success-600" />
            </div>
            <h4 className="text-lg font-semibold text-success-800 mb-2">Excellent</h4>
            <p className="text-sm text-success-700">Your site is performing well across all metrics</p>
          </div>
          
          <div className="text-center p-6 bg-warning-50 rounded-xl border border-warning-200">
            <div className="w-16 h-16 bg-warning-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <ExclamationTriangleIcon className="w-8 h-8 text-warning-600" />
            </div>
            <h4 className="text-lg font-semibold text-warning-800 mb-2">Needs Attention</h4>
            <p className="text-sm text-warning-700">Some areas could be optimized for better performance</p>
          </div>
          
          <div className="text-center p-6 bg-primary-50 rounded-xl border border-primary-200">
            <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <ArrowTrendingUpIcon className="w-8 h-8 text-primary-600" />
            </div>
            <h4 className="text-lg font-semibold text-primary-800 mb-2">Growing</h4>
            <p className="text-sm text-primary-700">Traffic and engagement are trending upward</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
