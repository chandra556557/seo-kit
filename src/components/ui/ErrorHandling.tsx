import React from 'react';
import { 
  ExclamationTriangleIcon,
  XCircleIcon,
  InformationCircleIcon,
  CheckCircleIcon,
  XMarkIcon,
  ArrowPathIcon,
  HomeIcon
} from '@heroicons/react/24/outline';

// Alert Component
export interface AlertProps {
  type: 'success' | 'warning' | 'error' | 'info';
  title?: string;
  message: string;
  dismissible?: boolean;
  onDismiss?: () => void;
  action?: {
    label: string;
    onClick: () => void;
  };
  className?: string;
}

export const Alert: React.FC<AlertProps> = ({
  type,
  title,
  message,
  dismissible = false,
  onDismiss,
  action,
  className = ''
}) => {
  const typeConfig = {
    success: {
      icon: CheckCircleIcon,
      bgColor: 'bg-success-50',
      borderColor: 'border-success-200',
      iconColor: 'text-success-500',
      titleColor: 'text-success-800',
      messageColor: 'text-success-700'
    },
    warning: {
      icon: ExclamationTriangleIcon,
      bgColor: 'bg-warning-50',
      borderColor: 'border-warning-200',
      iconColor: 'text-warning-500',
      titleColor: 'text-warning-800',
      messageColor: 'text-warning-700'
    },
    error: {
      icon: XCircleIcon,
      bgColor: 'bg-danger-50',
      borderColor: 'border-danger-200',
      iconColor: 'text-danger-500',
      titleColor: 'text-danger-800',
      messageColor: 'text-danger-700'
    },
    info: {
      icon: InformationCircleIcon,
      bgColor: 'bg-primary-50',
      borderColor: 'border-primary-200',
      iconColor: 'text-primary-500',
      titleColor: 'text-primary-800',
      messageColor: 'text-primary-700'
    }
  };

  const config = typeConfig[type];
  const Icon = config.icon;

  return (
    <div className={`${config.bgColor} ${config.borderColor} border rounded-xl p-4 ${className}`}>
      <div className="flex items-start">
        <Icon className={`w-5 h-5 ${config.iconColor} flex-shrink-0 mt-0.5`} />
        
        <div className="ml-3 flex-1">
          {title && (
            <h3 className={`text-sm font-semibold ${config.titleColor} mb-1`}>
              {title}
            </h3>
          )}
          <p className={`text-sm ${config.messageColor}`}>
            {message}
          </p>
          
          {action && (
            <div className="mt-3">
              <button
                onClick={action.onClick}
                className={`text-sm font-medium ${config.titleColor} hover:underline`}
              >
                {action.label}
              </button>
            </div>
          )}
        </div>

        {dismissible && onDismiss && (
          <button
            onClick={onDismiss}
            className={`ml-3 flex-shrink-0 ${config.iconColor} hover:opacity-75`}
          >
            <XMarkIcon className="w-5 h-5" />
          </button>
        )}
      </div>
    </div>
  );
};

// Error Boundary Component
interface ErrorBoundaryState {
  hasError: boolean;
  error?: Error;
  errorInfo?: React.ErrorInfo;
}

export class ErrorBoundary extends React.Component<
  { children: React.ReactNode; fallback?: React.ComponentType<ErrorFallbackProps> },
  ErrorBoundaryState
> {
  constructor(props: { children: React.ReactNode; fallback?: React.ComponentType<ErrorFallbackProps> }) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError(error: Error): ErrorBoundaryState {
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, errorInfo: React.ErrorInfo) {
    this.setState({ error, errorInfo });
    console.error('Error caught by boundary:', error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      const FallbackComponent = this.props.fallback || DefaultErrorFallback;
      return (
        <FallbackComponent
          error={this.state.error}
          resetError={() => this.setState({ hasError: false, error: undefined, errorInfo: undefined })}
        />
      );
    }

    return this.props.children;
  }
}

// Error Fallback Props
export interface ErrorFallbackProps {
  error?: Error;
  resetError: () => void;
}

// Default Error Fallback Component
export const DefaultErrorFallback: React.FC<ErrorFallbackProps> = ({ error, resetError }) => (
  <div className="min-h-[400px] flex items-center justify-center p-8">
    <div className="text-center max-w-md">
      <XCircleIcon className="w-16 h-16 text-danger-500 mx-auto mb-4" />
      <h2 className="text-xl font-semibold text-neutral-900 mb-2">
        Something went wrong
      </h2>
      <p className="text-neutral-600 mb-6">
        {error?.message || 'An unexpected error occurred. Please try again.'}
      </p>
      <div className="space-y-3">
        <button
          onClick={resetError}
          className="btn btn-primary w-full"
        >
          <ArrowPathIcon className="w-4 h-4 mr-2" />
          Try Again
        </button>
        <button
          onClick={() => window.location.href = '/'}
          className="btn btn-secondary w-full"
        >
          <HomeIcon className="w-4 h-4 mr-2" />
          Go Home
        </button>
      </div>
      
      {process.env.NODE_ENV === 'development' && error && (
        <details className="mt-6 text-left">
          <summary className="cursor-pointer text-sm text-neutral-500 hover:text-neutral-700">
            Error Details (Development)
          </summary>
          <pre className="mt-2 p-3 bg-neutral-100 rounded text-xs text-neutral-800 overflow-auto">
            {error.stack}
          </pre>
        </details>
      )}
    </div>
  </div>
);

// Network Error Component
export const NetworkError: React.FC<{
  onRetry?: () => void;
  message?: string;
  className?: string;
}> = ({ 
  onRetry, 
  message = 'Unable to connect to the server. Please check your internet connection.',
  className = '' 
}) => (
  <div className={`text-center p-8 ${className}`}>
    <div className="w-16 h-16 mx-auto mb-4 bg-danger-100 rounded-full flex items-center justify-center">
      <ExclamationTriangleIcon className="w-8 h-8 text-danger-600" />
    </div>
    <h3 className="text-lg font-semibold text-neutral-900 mb-2">
      Connection Error
    </h3>
    <p className="text-neutral-600 mb-6 max-w-md mx-auto">
      {message}
    </p>
    {onRetry && (
      <button onClick={onRetry} className="btn btn-primary">
        <ArrowPathIcon className="w-4 h-4 mr-2" />
        Retry
      </button>
    )}
  </div>
);

// Not Found Component
export const NotFound: React.FC<{
  title?: string;
  message?: string;
  showHomeButton?: boolean;
  className?: string;
}> = ({
  title = '404 - Page Not Found',
  message = 'The page you are looking for does not exist or has been moved.',
  showHomeButton = true,
  className = ''
}) => (
  <div className={`text-center p-8 ${className}`}>
    <div className="text-6xl font-bold text-neutral-300 mb-4">404</div>
    <h1 className="text-2xl font-semibold text-neutral-900 mb-2">{title}</h1>
    <p className="text-neutral-600 mb-8 max-w-md mx-auto">{message}</p>
    {showHomeButton && (
      <button
        onClick={() => window.location.href = '/'}
        className="btn btn-primary"
      >
        <HomeIcon className="w-4 h-4 mr-2" />
        Go Home
      </button>
    )}
  </div>
);

// Form Error Component
export const FormError: React.FC<{
  errors: string[];
  className?: string;
}> = ({ errors, className = '' }) => {
  if (errors.length === 0) return null;

  return (
    <div className={`bg-danger-50 border border-danger-200 rounded-xl p-4 ${className}`}>
      <div className="flex items-start">
        <XCircleIcon className="w-5 h-5 text-danger-500 flex-shrink-0 mt-0.5" />
        <div className="ml-3">
          <h3 className="text-sm font-semibold text-danger-800 mb-2">
            Please correct the following errors:
          </h3>
          <ul className="text-sm text-danger-700 space-y-1">
            {errors.map((error, index) => (
              <li key={index} className="flex items-start">
                <span className="inline-block w-1 h-1 bg-danger-500 rounded-full mt-2 mr-2 flex-shrink-0" />
                {error}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
};

// Toast Notification Component
export interface ToastProps {
  id: string;
  type: 'success' | 'warning' | 'error' | 'info';
  title?: string;
  message: string;
  duration?: number;
  onDismiss: (id: string) => void;
}

export const Toast: React.FC<ToastProps> = ({
  id,
  type,
  title,
  message,
  duration = 5000,
  onDismiss
}) => {
  const [isVisible, setIsVisible] = React.useState(true);

  React.useEffect(() => {
    const timer = setTimeout(() => {
      setIsVisible(false);
      setTimeout(() => onDismiss(id), 300);
    }, duration);

    return () => clearTimeout(timer);
  }, [id, duration, onDismiss]);

  const typeConfig = {
    success: {
      icon: CheckCircleIcon,
      bgColor: 'bg-success-600',
      iconColor: 'text-white'
    },
    warning: {
      icon: ExclamationTriangleIcon,
      bgColor: 'bg-warning-600',
      iconColor: 'text-white'
    },
    error: {
      icon: XCircleIcon,
      bgColor: 'bg-danger-600',
      iconColor: 'text-white'
    },
    info: {
      icon: InformationCircleIcon,
      bgColor: 'bg-primary-600',
      iconColor: 'text-white'
    }
  };

  const config = typeConfig[type];
  const Icon = config.icon;

  return (
    <div
      className={`${config.bgColor} text-white rounded-xl shadow-lg p-4 mb-3 transform transition-all duration-300 ${
        isVisible ? 'translate-x-0 opacity-100' : 'translate-x-full opacity-0'
      }`}
    >
      <div className="flex items-start">
        <Icon className={`w-5 h-5 ${config.iconColor} flex-shrink-0 mt-0.5`} />
        <div className="ml-3 flex-1">
          {title && (
            <h4 className="text-sm font-semibold mb-1">{title}</h4>
          )}
          <p className="text-sm opacity-90">{message}</p>
        </div>
        <button
          onClick={() => {
            setIsVisible(false);
            setTimeout(() => onDismiss(id), 300);
          }}
          className="ml-3 flex-shrink-0 text-white hover:opacity-75"
        >
          <XMarkIcon className="w-5 h-5" />
        </button>
      </div>
    </div>
  );
};

// Toast Container Component
export const ToastContainer: React.FC<{
  toasts: ToastProps[];
  onDismiss: (id: string) => void;
  position?: 'top-right' | 'top-left' | 'bottom-right' | 'bottom-left';
}> = ({ 
  toasts, 
  onDismiss, 
  position = 'top-right' 
}) => {
  const positionClasses = {
    'top-right': 'top-4 right-4',
    'top-left': 'top-4 left-4',
    'bottom-right': 'bottom-4 right-4',
    'bottom-left': 'bottom-4 left-4'
  };

  if (toasts.length === 0) return null;

  return (
    <div className={`fixed ${positionClasses[position]} z-50 max-w-sm w-full`}>
      {toasts.map(toast => (
        <Toast key={toast.id} {...toast} onDismiss={onDismiss} />
      ))}
    </div>
  );
};

// Error Hook
export const useError = () => {
  const [error, setError] = React.useState<string | null>(null);

  const showError = (message: string) => {
    setError(message);
  };

  const clearError = () => {
    setError(null);
  };

  return { error, showError, clearError };
};

// Toast Hook
export const useToast = () => {
  const [toasts, setToasts] = React.useState<ToastProps[]>([]);

  const showToast = (
    type: ToastProps['type'],
    message: string,
    title?: string,
    duration?: number
  ) => {
    const id = Math.random().toString(36).substr(2, 9);
    const newToast: ToastProps = {
      id,
      type,
      title,
      message,
      duration,
      onDismiss: dismissToast
    };

    setToasts(prev => [...prev, newToast]);
  };

  const dismissToast = (id: string) => {
    setToasts(prev => prev.filter(toast => toast.id !== id));
  };

  const showSuccess = (message: string, title?: string) => 
    showToast('success', message, title);
  
  const showError = (message: string, title?: string) => 
    showToast('error', message, title);
  
  const showWarning = (message: string, title?: string) => 
    showToast('warning', message, title);
  
  const showInfo = (message: string, title?: string) => 
    showToast('info', message, title);

  return {
    toasts,
    showToast,
    showSuccess,
    showError,
    showWarning,
    showInfo,
    dismissToast
  };
};