import React, { useState, useRef, useEffect } from 'react';
import { 
  ExclamationCircleIcon, 
  CheckCircleIcon, 
  EyeIcon, 
  EyeSlashIcon,
  InformationCircleIcon,
  XMarkIcon
} from '@heroicons/react/24/outline';

// Form Field Types
export interface FormFieldProps {
  id?: string;
  name: string;
  label: string;
  value: string | number | boolean;
  onChange: (value: any) => void;
  error?: string;
  required?: boolean;
  disabled?: boolean;
  placeholder?: string;
  helperText?: string;
  className?: string;
}

export interface SelectOption {
  value: string | number;
  label: string;
  disabled?: boolean;
}

export interface ValidationRule {
  required?: boolean;
  minLength?: number;
  maxLength?: number;
  pattern?: RegExp;
  custom?: (value: any) => string | null;
}

// Input Component
export const Input: React.FC<FormFieldProps & {
  type?: 'text' | 'email' | 'password' | 'number' | 'tel' | 'url';
  validation?: ValidationRule;
  showPasswordToggle?: boolean;
}> = ({
  id,
  name,
  label,
  value,
  onChange,
  error,
  required = false,
  disabled = false,
  placeholder,
  helperText,
  className = '',
  type = 'text',
  validation,
  showPasswordToggle = false
}) => {
  const [showPassword, setShowPassword] = useState(false);
  const [isFocused, setIsFocused] = useState(false);
  const [localError, setLocalError] = useState<string>('');

  const validateField = (val: string) => {
    if (!validation) return '';

    if (validation.required && !val.trim()) {
      return `${label} is required`;
    }

    if (validation.minLength && val.length < validation.minLength) {
      return `${label} must be at least ${validation.minLength} characters`;
    }

    if (validation.maxLength && val.length > validation.maxLength) {
      return `${label} must not exceed ${validation.maxLength} characters`;
    }

    if (validation.pattern && !validation.pattern.test(val)) {
      return `${label} format is invalid`;
    }

    if (validation.custom) {
      return validation.custom(val) || '';
    }

    return '';
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const newValue = type === 'number' ? parseFloat(e.target.value) || 0 : e.target.value;
    onChange(newValue);
    
    if (validation) {
      const validationError = validateField(e.target.value);
      setLocalError(validationError);
    }
  };

  const displayError = error || localError;
  const inputType = type === 'password' && showPassword ? 'text' : type;

  return (
    <div className={`form-field ${className}`}>
      <label 
        htmlFor={id || name}
        className="form-label"
      >
        {label}
        {required && <span className="text-danger-500 ml-1">*</span>}
      </label>

      <div className="relative">
        <input
          id={id || name}
          name={name}
          type={inputType}
          value={value}
          onChange={handleChange}
          onFocus={() => setIsFocused(true)}
          onBlur={() => setIsFocused(false)}
          disabled={disabled}
          placeholder={placeholder}
          className={`form-input ${
            displayError 
              ? 'border-danger-300 focus:border-danger-500 focus:ring-danger-500' 
              : isFocused 
                ? 'border-primary-500 focus:border-primary-500 focus:ring-primary-500'
                : 'border-neutral-300 focus:border-primary-500 focus:ring-primary-500'
          } ${disabled ? 'opacity-50 cursor-not-allowed' : ''}`}
        />

        {type === 'password' && showPasswordToggle && (
          <button
            type="button"
            onClick={() => setShowPassword(!showPassword)}
            className="absolute right-3 top-1/2 -translate-y-1/2 text-neutral-500 hover:text-neutral-700 transition-colors"
          >
            {showPassword ? (
              <EyeSlashIcon className="w-5 h-5" />
            ) : (
              <EyeIcon className="w-5 h-5" />
            )}
          </button>
        )}

        {displayError && (
          <ExclamationCircleIcon className="absolute right-3 top-1/2 -translate-y-1/2 w-5 h-5 text-danger-500" />
        )}
      </div>

      {displayError && (
        <div className="form-error">
          <ExclamationCircleIcon className="w-4 h-4 text-danger-500 flex-shrink-0" />
          <span>{displayError}</span>
        </div>
      )}

      {helperText && !displayError && (
        <div className="form-helper">
          <InformationCircleIcon className="w-4 h-4 text-neutral-500 flex-shrink-0" />
          <span>{helperText}</span>
        </div>
      )}
    </div>
  );
};

// Textarea Component
export const Textarea: React.FC<FormFieldProps & {
  rows?: number;
  validation?: ValidationRule;
  maxLength?: number;
  showCharCount?: boolean;
}> = ({
  id,
  name,
  label,
  value,
  onChange,
  error,
  required = false,
  disabled = false,
  placeholder,
  helperText,
  className = '',
  rows = 4,
  validation,
  maxLength,
  showCharCount = false
}) => {
  const [isFocused, setIsFocused] = useState(false);
  const [localError, setLocalError] = useState<string>('');

  const validateField = (val: string) => {
    if (!validation) return '';

    if (validation.required && !val.trim()) {
      return `${label} is required`;
    }

    if (validation.minLength && val.length < validation.minLength) {
      return `${label} must be at least ${validation.minLength} characters`;
    }

    if (validation.maxLength && val.length > validation.maxLength) {
      return `${label} must not exceed ${validation.maxLength} characters`;
    }

    if (validation.custom) {
      return validation.custom(val) || '';
    }

    return '';
  };

  const handleChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    onChange(e.target.value);
    
    if (validation) {
      const validationError = validateField(e.target.value);
      setLocalError(validationError);
    }
  };

  const displayError = error || localError;
  const charCount = typeof value === 'string' ? value.length : 0;

  return (
    <div className={`form-field ${className}`}>
      <label 
        htmlFor={id || name}
        className="form-label"
      >
        {label}
        {required && <span className="text-danger-500 ml-1">*</span>}
      </label>

      <div className="relative">
        <textarea
          id={id || name}
          name={name}
          value={value}
          onChange={handleChange}
          onFocus={() => setIsFocused(true)}
          onBlur={() => setIsFocused(false)}
          disabled={disabled}
          placeholder={placeholder}
          rows={rows}
          maxLength={maxLength}
          className={`form-textarea ${
            displayError 
              ? 'border-danger-300 focus:border-danger-500 focus:ring-danger-500' 
              : isFocused 
                ? 'border-primary-500 focus:border-primary-500 focus:ring-primary-500'
                : 'border-neutral-300 focus:border-primary-500 focus:ring-primary-500'
          } ${disabled ? 'opacity-50 cursor-not-allowed' : ''}`}
        />

        {displayError && (
          <ExclamationCircleIcon className="absolute right-3 top-3 w-5 h-5 text-danger-500" />
        )}
      </div>

      <div className="flex justify-between items-start mt-1">
        <div className="flex-1">
          {displayError && (
            <div className="form-error">
              <ExclamationCircleIcon className="w-4 h-4 text-danger-500 flex-shrink-0" />
              <span>{displayError}</span>
            </div>
          )}

          {helperText && !displayError && (
            <div className="form-helper">
              <InformationCircleIcon className="w-4 h-4 text-neutral-500 flex-shrink-0" />
              <span>{helperText}</span>
            </div>
          )}
        </div>

        {showCharCount && maxLength && (
          <div className={`text-xs mt-1 ${
            charCount > maxLength * 0.9 ? 'text-warning-600' : 'text-neutral-500'
          }`}>
            {charCount}/{maxLength}
          </div>
        )}
      </div>
    </div>
  );
};

// Select Component
export const Select: React.FC<FormFieldProps & {
  options: SelectOption[];
  validation?: ValidationRule;
  searchable?: boolean;
}> = ({
  id,
  name,
  label,
  value,
  onChange,
  error,
  required = false,
  disabled = false,
  placeholder = 'Select an option',
  helperText,
  className = '',
  options,
  validation,
  searchable = false
}) => {
  const [isOpen, setIsOpen] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [localError, setLocalError] = useState<string>('');
  const selectRef = useRef<HTMLDivElement>(null);

  const filteredOptions = searchable 
    ? options.filter(option => 
        option.label.toLowerCase().includes(searchTerm.toLowerCase())
      )
    : options;

  const selectedOption = options.find(option => option.value === value);

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (selectRef.current && !selectRef.current.contains(event.target as Node)) {
        setIsOpen(false);
        setSearchTerm('');
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const validateField = (val: any) => {
    if (!validation) return '';

    if (validation.required && (!val || val === '')) {
      return `${label} is required`;
    }

    if (validation.custom) {
      return validation.custom(val) || '';
    }

    return '';
  };

  const handleSelect = (option: SelectOption) => {
    onChange(option.value);
    setIsOpen(false);
    setSearchTerm('');
    
    if (validation) {
      const validationError = validateField(option.value);
      setLocalError(validationError);
    }
  };

  const displayError = error || localError;

  return (
    <div className={`form-field ${className}`} ref={selectRef}>
      <label 
        htmlFor={id || name}
        className="form-label"
      >
        {label}
        {required && <span className="text-danger-500 ml-1">*</span>}
      </label>

      <div className="relative">
        <button
          type="button"
          onClick={() => !disabled && setIsOpen(!isOpen)}
          disabled={disabled}
          className={`form-select ${
            displayError 
              ? 'border-danger-300 focus:border-danger-500 focus:ring-danger-500' 
              : 'border-neutral-300 focus:border-primary-500 focus:ring-primary-500'
          } ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
        >
          <span className={selectedOption ? 'text-neutral-900' : 'text-neutral-500'}>
            {selectedOption ? selectedOption.label : placeholder}
          </span>
          <svg 
            className={`w-5 h-5 text-neutral-400 transition-transform ${isOpen ? 'rotate-180' : ''}`}
            fill="none" 
            stroke="currentColor" 
            viewBox="0 0 24 24"
          >
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
          </svg>
        </button>

        {isOpen && (
          <div className="absolute z-50 w-full mt-1 bg-white border border-neutral-300 rounded-xl shadow-lg max-h-60 overflow-auto">
            {searchable && (
              <div className="p-2 border-b border-neutral-200">
                <input
                  type="text"
                  placeholder="Search options..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="w-full px-3 py-2 text-sm border border-neutral-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                />
              </div>
            )}
            
            <div className="py-1">
              {filteredOptions.length === 0 ? (
                <div className="px-3 py-2 text-sm text-neutral-500">No options found</div>
              ) : (
                filteredOptions.map((option) => (
                  <button
                    key={option.value}
                    type="button"
                    onClick={() => !option.disabled && handleSelect(option)}
                    disabled={option.disabled}
                    className={`w-full text-left px-3 py-2 text-sm hover:bg-neutral-50 focus:bg-neutral-50 focus:outline-none ${
                      option.value === value ? 'bg-primary-50 text-primary-700' : 'text-neutral-900'
                    } ${option.disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
                  >
                    {option.label}
                    {option.value === value && (
                      <CheckCircleIcon className="w-4 h-4 text-primary-600 float-right mt-0.5" />
                    )}
                  </button>
                ))
              )}
            </div>
          </div>
        )}

        {displayError && (
          <ExclamationCircleIcon className="absolute right-10 top-1/2 -translate-y-1/2 w-5 h-5 text-danger-500" />
        )}
      </div>

      {displayError && (
        <div className="form-error">
          <ExclamationCircleIcon className="w-4 h-4 text-danger-500 flex-shrink-0" />
          <span>{displayError}</span>
        </div>
      )}

      {helperText && !displayError && (
        <div className="form-helper">
          <InformationCircleIcon className="w-4 h-4 text-neutral-500 flex-shrink-0" />
          <span>{helperText}</span>
        </div>
      )}
    </div>
  );
};

// Checkbox Component
export const Checkbox: React.FC<FormFieldProps & {
  validation?: ValidationRule;
}> = ({
  id,
  name,
  label,
  value,
  onChange,
  error,
  required = false,
  disabled = false,
  helperText,
  className = '',
  validation
}) => {
  const [localError, setLocalError] = useState<string>('');

  const validateField = (val: boolean) => {
    if (!validation) return '';

    if (validation.required && !val) {
      return `${label} must be checked`;
    }

    if (validation.custom) {
      return validation.custom(val) || '';
    }

    return '';
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const newValue = e.target.checked;
    onChange(newValue);
    
    if (validation) {
      const validationError = validateField(newValue);
      setLocalError(validationError);
    }
  };

  const displayError = error || localError;

  return (
    <div className={`form-field ${className}`}>
      <div className="flex items-start">
        <div className="flex items-center h-5">
          <input
            id={id || name}
            name={name}
            type="checkbox"
            checked={!!value}
            onChange={handleChange}
            disabled={disabled}
            className={`form-checkbox ${
              displayError 
                ? 'border-danger-300 text-danger-600 focus:ring-danger-500' 
                : 'border-neutral-300 text-primary-600 focus:ring-primary-500'
            } ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
          />
        </div>
        <div className="ml-3 text-sm">
          <label 
            htmlFor={id || name}
            className={`font-medium text-neutral-700 ${disabled ? 'opacity-50' : 'cursor-pointer'}`}
          >
            {label}
            {required && <span className="text-danger-500 ml-1">*</span>}
          </label>
          
          {helperText && !displayError && (
            <p className="text-neutral-500 mt-1">{helperText}</p>
          )}
        </div>
      </div>

      {displayError && (
        <div className="form-error mt-2">
          <ExclamationCircleIcon className="w-4 h-4 text-danger-500 flex-shrink-0" />
          <span>{displayError}</span>
        </div>
      )}
    </div>
  );
};

// File Upload Component
export const FileUpload: React.FC<FormFieldProps & {
  accept?: string;
  multiple?: boolean;
  maxSize?: number; // in MB
  validation?: ValidationRule;
}> = ({
  id,
  name,
  label,
  value,
  onChange,
  error,
  required = false,
  disabled = false,
  helperText,
  className = '',
  accept,
  multiple = false,
  maxSize = 10
}) => {
  const [dragActive, setDragActive] = useState(false);
  const [localError, setLocalError] = useState<string>('');
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFiles = (files: FileList | null) => {
    if (!files) return;

    const fileArray = Array.from(files);
    
    // Validate file size
    const oversizedFiles = fileArray.filter(file => file.size > maxSize * 1024 * 1024);
    if (oversizedFiles.length > 0) {
      setLocalError(`File size must be less than ${maxSize}MB`);
      return;
    }

    setLocalError('');
    onChange(multiple ? fileArray : fileArray[0]);
  };

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (disabled) return;
    handleFiles(e.dataTransfer.files);
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    handleFiles(e.target.files);
  };

  const displayError = error || localError;
  const hasFiles = value && (Array.isArray(value) ? value.length > 0 : true);

  return (
    <div className={`form-field ${className}`}>
      <label className="form-label">
        {label}
        {required && <span className="text-danger-500 ml-1">*</span>}
      </label>

      <div
        className={`relative border-2 border-dashed rounded-xl p-6 text-center transition-colors ${
          dragActive 
            ? 'border-primary-400 bg-primary-50' 
            : displayError
              ? 'border-danger-300 bg-danger-50'
              : 'border-neutral-300 hover:border-neutral-400'
        } ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        onClick={() => !disabled && fileInputRef.current?.click()}
      >
        <input
          ref={fileInputRef}
          id={id || name}
          name={name}
          type="file"
          accept={accept}
          multiple={multiple}
          onChange={handleChange}
          disabled={disabled}
          className="hidden"
        />

        <div className="space-y-2">
          <svg className="mx-auto h-12 w-12 text-neutral-400" stroke="currentColor" fill="none" viewBox="0 0 48 48">
            <path d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28m0 0l4 4m4-24h8m-4-4v8m-12 4h.02" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" />
          </svg>
          
          <div>
            <p className="text-sm text-neutral-600">
              <span className="font-medium text-primary-600">Click to upload</span> or drag and drop
            </p>
            <p className="text-xs text-neutral-500">
              {accept ? `Accepted formats: ${accept}` : 'Any file type'} • Max {maxSize}MB
            </p>
          </div>
        </div>

        {hasFiles && (
          <div className="mt-4 text-left">
            <div className="text-sm font-medium text-neutral-900 mb-2">Selected files:</div>
            {Array.isArray(value) ? (
              value.map((file: File, index: number) => (
                <div key={index} className="flex items-center justify-between py-1">
                  <span className="text-sm text-neutral-600">{file.name}</span>
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      const newFiles = value.filter((_: File, i: number) => i !== index);
                      onChange(newFiles.length > 0 ? newFiles : null);
                    }}
                    className="text-danger-500 hover:text-danger-700"
                  >
                    <XMarkIcon className="w-4 h-4" />
                  </button>
                </div>
              ))
            ) : (
              <div className="flex items-center justify-between py-1">
                <span className="text-sm text-neutral-600">{(value as File).name}</span>
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    onChange(null);
                  }}
                  className="text-danger-500 hover:text-danger-700"
                >
                  <XMarkIcon className="w-4 h-4" />
                </button>
              </div>
            )}
          </div>
        )}
      </div>

      {displayError && (
        <div className="form-error">
          <ExclamationCircleIcon className="w-4 h-4 text-danger-500 flex-shrink-0" />
          <span>{displayError}</span>
        </div>
      )}

      {helperText && !displayError && (
        <div className="form-helper">
          <InformationCircleIcon className="w-4 h-4 text-neutral-500 flex-shrink-0" />
          <span>{helperText}</span>
        </div>
      )}
    </div>
  );
};