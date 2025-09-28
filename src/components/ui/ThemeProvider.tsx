import React, { createContext, useContext, useEffect, useState } from 'react';

// Theme types
export type Theme = 'light' | 'dark' | 'system';

export interface ThemeColors {
  primary: string;
  secondary: string;
  success: string;
  warning: string;
  danger: string;
  neutral: string;
}

export interface ThemeConfig {
  theme: Theme;
  colors: ThemeColors;
  fontSize: 'sm' | 'md' | 'lg';
  borderRadius: 'none' | 'sm' | 'md' | 'lg' | 'xl';
  animations: boolean;
}

// Default theme configurations
const defaultThemes: Record<string, Partial<ThemeConfig>> = {
  default: {
    colors: {
      primary: 'blue',
      secondary: 'purple',
      success: 'green',
      warning: 'yellow',
      danger: 'red',
      neutral: 'gray'
    },
    fontSize: 'md',
    borderRadius: 'lg',
    animations: true
  },
  corporate: {
    colors: {
      primary: 'slate',
      secondary: 'blue',
      success: 'emerald',
      warning: 'amber',
      danger: 'red',
      neutral: 'gray'
    },
    fontSize: 'md',
    borderRadius: 'md',
    animations: false
  },
  modern: {
    colors: {
      primary: 'indigo',
      secondary: 'pink',
      success: 'teal',
      warning: 'orange',
      danger: 'rose',
      neutral: 'slate'
    },
    fontSize: 'md',
    borderRadius: 'xl',
    animations: true
  }
};

// Theme context
interface ThemeContextType {
  config: ThemeConfig;
  setTheme: (theme: Theme) => void;
  setColors: (colors: Partial<ThemeColors>) => void;
  setFontSize: (size: ThemeConfig['fontSize']) => void;
  setBorderRadius: (radius: ThemeConfig['borderRadius']) => void;
  setAnimations: (enabled: boolean) => void;
  applyPreset: (preset: string) => void;
  resetToDefault: () => void;
  isDark: boolean;
}

const ThemeContext = createContext<ThemeContextType | undefined>(undefined);

// Theme provider component
export const ThemeProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [config, setConfig] = useState<ThemeConfig>(() => {
    // Load from localStorage or use default
    const saved = localStorage.getItem('theme-config');
    if (saved) {
      try {
        return JSON.parse(saved);
      } catch {
        // Fall back to default if parsing fails
      }
    }
    
    return {
      theme: 'system',
      ...defaultThemes.default
    } as ThemeConfig;
  });

  const [isDark, setIsDark] = useState(false);

  // Detect system theme preference
  useEffect(() => {
    const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
    
    const updateSystemTheme = () => {
      if (config.theme === 'system') {
        setIsDark(mediaQuery.matches);
      }
    };

    updateSystemTheme();
    mediaQuery.addEventListener('change', updateSystemTheme);
    
    return () => mediaQuery.removeEventListener('change', updateSystemTheme);
  }, [config.theme]);

  // Update isDark when theme changes
  useEffect(() => {
    switch (config.theme) {
      case 'dark':
        setIsDark(true);
        break;
      case 'light':
        setIsDark(false);
        break;
      case 'system':
        setIsDark(window.matchMedia('(prefers-color-scheme: dark)').matches);
        break;
    }
  }, [config.theme]);

  // Apply theme to document
  useEffect(() => {
    const root = document.documentElement;
    
    // Apply dark/light mode
    if (isDark) {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }

    // Apply CSS custom properties for colors
    const colorMap = {
      primary: config.colors.primary,
      secondary: config.colors.secondary,
      success: config.colors.success,
      warning: config.colors.warning,
      danger: config.colors.danger,
      neutral: config.colors.neutral
    };

    Object.entries(colorMap).forEach(([key, value]) => {
      root.style.setProperty(`--color-${key}`, value);
    });

    // Apply font size
    const fontSizeMap = {
      sm: '14px',
      md: '16px',
      lg: '18px'
    };
    root.style.setProperty('--base-font-size', fontSizeMap[config.fontSize]);

    // Apply border radius
    const borderRadiusMap = {
      none: '0px',
      sm: '4px',
      md: '8px',
      lg: '12px',
      xl: '16px'
    };
    root.style.setProperty('--base-border-radius', borderRadiusMap[config.borderRadius]);

    // Apply animations
    if (!config.animations) {
      root.classList.add('reduce-motion');
    } else {
      root.classList.remove('reduce-motion');
    }

    // Save to localStorage
    localStorage.setItem('theme-config', JSON.stringify(config));
  }, [config, isDark]);

  // Theme context methods
  const setTheme = (theme: Theme) => {
    setConfig(prev => ({ ...prev, theme }));
  };

  const setColors = (colors: Partial<ThemeColors>) => {
    setConfig(prev => ({
      ...prev,
      colors: { ...prev.colors, ...colors }
    }));
  };

  const setFontSize = (fontSize: ThemeConfig['fontSize']) => {
    setConfig(prev => ({ ...prev, fontSize }));
  };

  const setBorderRadius = (borderRadius: ThemeConfig['borderRadius']) => {
    setConfig(prev => ({ ...prev, borderRadius }));
  };

  const setAnimations = (animations: boolean) => {
    setConfig(prev => ({ ...prev, animations }));
  };

  const applyPreset = (preset: string) => {
    const presetConfig = defaultThemes[preset];
    if (presetConfig) {
      setConfig(prev => ({
        ...prev,
        ...presetConfig
      }));
    }
  };

  const resetToDefault = () => {
    setConfig({
      theme: 'system',
      ...defaultThemes.default
    } as ThemeConfig);
  };

  const contextValue: ThemeContextType = {
    config,
    setTheme,
    setColors,
    setFontSize,
    setBorderRadius,
    setAnimations,
    applyPreset,
    resetToDefault,
    isDark
  };

  return (
    <ThemeContext.Provider value={contextValue}>
      {children}
    </ThemeContext.Provider>
  );
};

// Theme hook
export const useTheme = () => {
  const context = useContext(ThemeContext);
  if (context === undefined) {
    throw new Error('useTheme must be used within a ThemeProvider');
  }
  return context;
};

// Theme toggle component
export const ThemeToggle: React.FC<{ className?: string }> = ({ className = '' }) => {
  const { config, setTheme, isDark } = useTheme();

  const toggleTheme = () => {
    if (config.theme === 'system') {
      setTheme(isDark ? 'light' : 'dark');
    } else if (config.theme === 'light') {
      setTheme('dark');
    } else {
      setTheme('light');
    }
  };

  return (
    <button
      onClick={toggleTheme}
      className={`p-2 rounded-lg border border-neutral-200 dark:border-neutral-700 
                 bg-white dark:bg-neutral-800 hover:bg-neutral-50 dark:hover:bg-neutral-700 
                 transition-colors duration-200 ${className}`}
      title={`Switch to ${isDark ? 'light' : 'dark'} mode`}
    >
      {isDark ? (
        <svg className="w-5 h-5 text-yellow-500" fill="currentColor" viewBox="0 0 20 20">
          <path fillRule="evenodd" d="M10 2a1 1 0 011 1v1a1 1 0 11-2 0V3a1 1 0 011-1zm4 8a4 4 0 11-8 0 4 4 0 018 0zm-.464 4.95l.707.707a1 1 0 001.414-1.414l-.707-.707a1 1 0 00-1.414 1.414zm2.12-10.607a1 1 0 010 1.414l-.706.707a1 1 0 11-1.414-1.414l.707-.707a1 1 0 011.414 0zM17 11a1 1 0 100-2h-1a1 1 0 100 2h1zm-7 4a1 1 0 011 1v1a1 1 0 11-2 0v-1a1 1 0 011-1zM5.05 6.464A1 1 0 106.465 5.05l-.708-.707a1 1 0 00-1.414 1.414l.707.707zm1.414 8.486l-.707.707a1 1 0 01-1.414-1.414l.707-.707a1 1 0 011.414 1.414zM4 11a1 1 0 100-2H3a1 1 0 000 2h1z" clipRule="evenodd" />
        </svg>
      ) : (
        <svg className="w-5 h-5 text-neutral-700" fill="currentColor" viewBox="0 0 20 20">
          <path d="M17.293 13.293A8 8 0 016.707 2.707a8.001 8.001 0 1010.586 10.586z" />
        </svg>
      )}
    </button>
  );
};

// Theme customizer component
export const ThemeCustomizer: React.FC<{
  isOpen: boolean;
  onClose: () => void;
}> = ({ isOpen, onClose }) => {
  const {
    config,
    setTheme,
    setColors,
    setFontSize,
    setBorderRadius,
    setAnimations,
    applyPreset,
    resetToDefault
  } = useTheme();

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-50">
      <div className="bg-white dark:bg-neutral-800 rounded-xl shadow-2xl max-w-md w-full mx-4 max-h-[90vh] overflow-y-auto">
        <div className="p-6">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-semibold text-neutral-900 dark:text-white">
              Theme Settings
            </h2>
            <button
              onClick={onClose}
              className="p-2 hover:bg-neutral-100 dark:hover:bg-neutral-700 rounded-lg transition-colors"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>

          <div className="space-y-6">
            {/* Theme Mode */}
            <div>
              <label className="block text-sm font-medium text-neutral-700 dark:text-neutral-300 mb-3">
                Theme Mode
              </label>
              <div className="grid grid-cols-3 gap-2">
                {(['light', 'dark', 'system'] as const).map((theme) => (
                  <button
                    key={theme}
                    onClick={() => setTheme(theme)}
                    className={`p-3 rounded-lg border text-sm font-medium transition-colors ${
                      config.theme === theme
                        ? 'border-primary-500 bg-primary-50 dark:bg-primary-900 text-primary-700 dark:text-primary-300'
                        : 'border-neutral-200 dark:border-neutral-600 hover:bg-neutral-50 dark:hover:bg-neutral-700'
                    }`}
                  >
                    {theme.charAt(0).toUpperCase() + theme.slice(1)}
                  </button>
                ))}
              </div>
            </div>

            {/* Font Size */}
            <div>
              <label className="block text-sm font-medium text-neutral-700 dark:text-neutral-300 mb-3">
                Font Size
              </label>
              <div className="grid grid-cols-3 gap-2">
                {(['sm', 'md', 'lg'] as const).map((size) => (
                  <button
                    key={size}
                    onClick={() => setFontSize(size)}
                    className={`p-3 rounded-lg border text-sm font-medium transition-colors ${
                      config.fontSize === size
                        ? 'border-primary-500 bg-primary-50 dark:bg-primary-900 text-primary-700 dark:text-primary-300'
                        : 'border-neutral-200 dark:border-neutral-600 hover:bg-neutral-50 dark:hover:bg-neutral-700'
                    }`}
                  >
                    {size.toUpperCase()}
                  </button>
                ))}
              </div>
            </div>

            {/* Border Radius */}
            <div>
              <label className="block text-sm font-medium text-neutral-700 dark:text-neutral-300 mb-3">
                Border Radius
              </label>
              <div className="grid grid-cols-5 gap-2">
                {(['none', 'sm', 'md', 'lg', 'xl'] as const).map((radius) => (
                  <button
                    key={radius}
                    onClick={() => setBorderRadius(radius)}
                    className={`p-3 rounded-lg border text-xs font-medium transition-colors ${
                      config.borderRadius === radius
                        ? 'border-primary-500 bg-primary-50 dark:bg-primary-900 text-primary-700 dark:text-primary-300'
                        : 'border-neutral-200 dark:border-neutral-600 hover:bg-neutral-50 dark:hover:bg-neutral-700'
                    }`}
                  >
                    {radius === 'none' ? 'None' : radius.toUpperCase()}
                  </button>
                ))}
              </div>
            </div>

            {/* Animations */}
            <div>
              <label className="flex items-center justify-between">
                <span className="text-sm font-medium text-neutral-700 dark:text-neutral-300">
                  Enable Animations
                </span>
                <button
                  onClick={() => setAnimations(!config.animations)}
                  className={`relative inline-flex h-6 w-11 items-center rounded-full transition-colors ${
                    config.animations ? 'bg-primary-600' : 'bg-neutral-200 dark:bg-neutral-600'
                  }`}
                >
                  <span
                    className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                      config.animations ? 'translate-x-6' : 'translate-x-1'
                    }`}
                  />
                </button>
              </label>
            </div>

            {/* Presets */}
            <div>
              <label className="block text-sm font-medium text-neutral-700 dark:text-neutral-300 mb-3">
                Presets
              </label>
              <div className="space-y-2">
                {Object.keys(defaultThemes).map((preset) => (
                  <button
                    key={preset}
                    onClick={() => applyPreset(preset)}
                    className="w-full p-3 text-left rounded-lg border border-neutral-200 dark:border-neutral-600 
                             hover:bg-neutral-50 dark:hover:bg-neutral-700 transition-colors"
                  >
                    <div className="font-medium text-neutral-900 dark:text-white capitalize">
                      {preset}
                    </div>
                    <div className="text-sm text-neutral-600 dark:text-neutral-400">
                      {preset === 'default' && 'Balanced design with modern colors'}
                      {preset === 'corporate' && 'Professional look with muted tones'}
                      {preset === 'modern' && 'Vibrant colors with rounded corners'}
                    </div>
                  </button>
                ))}
              </div>
            </div>

            {/* Actions */}
            <div className="flex gap-3 pt-4 border-t border-neutral-200 dark:border-neutral-700">
              <button
                onClick={resetToDefault}
                className="flex-1 px-4 py-2 text-sm font-medium text-neutral-700 dark:text-neutral-300 
                         bg-neutral-100 dark:bg-neutral-700 hover:bg-neutral-200 dark:hover:bg-neutral-600 
                         rounded-lg transition-colors"
              >
                Reset
              </button>
              <button
                onClick={onClose}
                className="flex-1 px-4 py-2 text-sm font-medium text-white bg-primary-600 
                         hover:bg-primary-700 rounded-lg transition-colors"
              >
                Done
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};