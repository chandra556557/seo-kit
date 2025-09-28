import React, { useState, useCallback } from 'react';
import { 
  CheckCircleIcon, 
  ExclamationTriangleIcon,
  ArrowPathIcon
} from '@heroicons/react/24/outline';
import { Input, Textarea, Select, Checkbox, FileUpload, ValidationRule, SelectOption } from './FormComponents';

export interface FormField {
  name: string;
  type: 'text' | 'email' | 'password' | 'number' | 'tel' | 'url' | 'textarea' | 'select' | 'checkbox' | 'file';
  label: string;
  placeholder?: string;
  helperText?: string;
  required?: boolean;
  validation?: ValidationRule;
  options?: SelectOption[]; // For select fields
  accept?: string; // For file fields
  multiple?: boolean; // For file fields
  maxSize?: number; // For file fields in MB
  rows?: number; // For textarea fields
  showPasswordToggle?: boolean; // For password fields
  searchable?: boolean; // For select fields
  showCharCount?: boolean; // For textarea fields
  maxLength?: number; // For textarea fields
  disabled?: boolean;
  className?: string;
}

export interface FormConfig {
  fields: FormField[];
  submitButtonText?: string;
  resetButtonText?: string;
  showResetButton?: boolean;
  className?: string;
  onSubmit: (data: Record<string, any>) => Promise<void> | void;
  onReset?: () => void;
  validateOnChange?: boolean;
  validateOnBlur?: boolean;
}

export interface FormState {
  values: Record<string, any>;
  errors: Record<string, string>;
  touched: Record<string, boolean>;
  isSubmitting: boolean;
  isValid: boolean;
  submitCount: number;
}

export const FormBuilder: React.FC<FormConfig> = ({
  fields,
  submitButtonText = 'Submit',
  resetButtonText = 'Reset',
  showResetButton = false,
  className = '',
  onSubmit,
  onReset,
  validateOnChange = true,
  validateOnBlur = true
}) => {
  // Initialize form state
  const initialValues = fields.reduce((acc, field) => {
    acc[field.name] = field.type === 'checkbox' ? false : 
                     field.type === 'number' ? 0 : 
                     field.multiple ? [] : '';
    return acc;
  }, {} as Record<string, any>);

  const [formState, setFormState] = useState<FormState>({
    values: initialValues,
    errors: {},
    touched: {},
    isSubmitting: false,
    isValid: false,
    submitCount: 0
  });

  // Validation function
  const validateField = useCallback((field: FormField, value: any): string => {
    const { validation, label, required } = field;
    
    if (!validation && !required) return '';

    // Required validation
    if (required) {
      if (field.type === 'checkbox' && !value) {
        return `${label} is required`;
      }
      if (field.type === 'file') {
        if (!value || (Array.isArray(value) && value.length === 0)) {
          return `${label} is required`;
        }
      }
      if (typeof value === 'string' && !value.trim()) {
        return `${label} is required`;
      }
      if (typeof value === 'number' && value === 0 && field.type === 'number') {
        return `${label} is required`;
      }
    }

    if (!validation) return '';

    // Custom validation rules
    if (validation.minLength && typeof value === 'string' && value.length < validation.minLength) {
      return `${label} must be at least ${validation.minLength} characters`;
    }

    if (validation.maxLength && typeof value === 'string' && value.length > validation.maxLength) {
      return `${label} must not exceed ${validation.maxLength} characters`;
    }

    if (validation.pattern && typeof value === 'string' && !validation.pattern.test(value)) {
      if (field.type === 'email') {
        return `Please enter a valid email address`;
      }
      if (field.type === 'url') {
        return `Please enter a valid URL`;
      }
      return `${label} format is invalid`;
    }

    if (validation.custom) {
      return validation.custom(value) || '';
    }

    return '';
  }, []);

  // Validate all fields
  const validateForm = useCallback((): Record<string, string> => {
    const errors: Record<string, string> = {};
    
    fields.forEach(field => {
      const error = validateField(field, formState.values[field.name]);
      if (error) {
        errors[field.name] = error;
      }
    });

    return errors;
  }, [fields, formState.values, validateField]);

  // Update form state
  const updateFormState = useCallback((updates: Partial<FormState>) => {
    setFormState(prev => {
      const newState = { ...prev, ...updates };
      
      // Update isValid based on errors
      if (updates.errors !== undefined) {
        newState.isValid = Object.keys(updates.errors).length === 0;
      }
      
      return newState;
    });
  }, []);

  // Handle field change
  const handleFieldChange = useCallback((fieldName: string, value: any) => {
    const newValues = { ...formState.values, [fieldName]: value };
    const newTouched = { ...formState.touched, [fieldName]: true };
    
    let newErrors = { ...formState.errors };
    
    if (validateOnChange) {
      const field = fields.find(f => f.name === fieldName);
      if (field) {
        const error = validateField(field, value);
        if (error) {
          newErrors[fieldName] = error;
        } else {
          delete newErrors[fieldName];
        }
      }
    }

    updateFormState({
      values: newValues,
      touched: newTouched,
      errors: newErrors
    });
  }, [formState, fields, validateField, validateOnChange, updateFormState]);

  // Handle field blur
  const handleFieldBlur = useCallback((fieldName: string) => {
    if (!validateOnBlur) return;

    const field = fields.find(f => f.name === fieldName);
    if (!field) return;

    const error = validateField(field, formState.values[fieldName]);
    const newErrors = { ...formState.errors };
    
    if (error) {
      newErrors[fieldName] = error;
    } else {
      delete newErrors[fieldName];
    }

    updateFormState({
      touched: { ...formState.touched, [fieldName]: true },
      errors: newErrors
    });
  }, [fields, formState, validateField, validateOnBlur, updateFormState]);

  // Handle form submission
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    // Validate all fields
    const errors = validateForm();
    const touchedAll = fields.reduce((acc, field) => {
      acc[field.name] = true;
      return acc;
    }, {} as Record<string, boolean>);

    updateFormState({
      errors,
      touched: touchedAll,
      isSubmitting: true,
      submitCount: formState.submitCount + 1
    });

    // If there are errors, don't submit
    if (Object.keys(errors).length > 0) {
      updateFormState({ isSubmitting: false });
      return;
    }

    try {
      await onSubmit(formState.values);
      // Reset form on successful submission
      updateFormState({
        values: initialValues,
        errors: {},
        touched: {},
        isSubmitting: false
      });
    } catch (error) {
      console.error('Form submission error:', error);
      updateFormState({ isSubmitting: false });
    }
  };

  // Handle form reset
  const handleReset = () => {
    updateFormState({
      values: initialValues,
      errors: {},
      touched: {},
      isSubmitting: false,
      submitCount: 0
    });
    
    if (onReset) {
      onReset();
    }
  };

  // Render field based on type
  const renderField = (field: FormField) => {
    const commonProps = {
      name: field.name,
      label: field.label,
      value: formState.values[field.name],
      onChange: (value: any) => handleFieldChange(field.name, value),
      onBlur: () => handleFieldBlur(field.name),
      error: formState.touched[field.name] ? formState.errors[field.name] : undefined,
      required: field.required,
      disabled: field.disabled || formState.isSubmitting,
      placeholder: field.placeholder,
      helperText: field.helperText,
      className: field.className,
      validation: field.validation
    };

    switch (field.type) {
      case 'textarea':
        return (
          <Textarea
            key={field.name}
            {...commonProps}
            rows={field.rows}
            maxLength={field.maxLength}
            showCharCount={field.showCharCount}
          />
        );

      case 'select':
        return (
          <Select
            key={field.name}
            {...commonProps}
            options={field.options || []}
            searchable={field.searchable}
          />
        );

      case 'checkbox':
        return (
          <Checkbox
            key={field.name}
            {...commonProps}
          />
        );

      case 'file':
        return (
          <FileUpload
            key={field.name}
            {...commonProps}
            accept={field.accept}
            multiple={field.multiple}
            maxSize={field.maxSize}
          />
        );

      default:
        return (
          <Input
            key={field.name}
            {...commonProps}
            type={field.type}
            showPasswordToggle={field.showPasswordToggle}
          />
        );
    }
  };

  const hasErrors = Object.keys(formState.errors).length > 0;
  const showErrors = formState.submitCount > 0 && hasErrors;

  return (
    <form onSubmit={handleSubmit} className={`enterprise-form ${className}`}>
      {/* Form Fields */}
      <div className="space-y-6">
        {fields.map(renderField)}
      </div>

      {/* Form-level Error Summary */}
      {showErrors && (
        <div className="mt-6 p-4 bg-danger-50 border border-danger-200 rounded-xl">
          <div className="flex items-start">
            <ExclamationTriangleIcon className="w-5 h-5 text-danger-500 flex-shrink-0 mt-0.5" />
            <div className="ml-3">
              <h3 className="text-sm font-medium text-danger-800">
                Please correct the following errors:
              </h3>
              <ul className="mt-2 text-sm text-danger-700 list-disc list-inside space-y-1">
                {Object.entries(formState.errors).map(([fieldName, error]) => {
                  const field = fields.find(f => f.name === fieldName);
                  return (
                    <li key={fieldName}>
                      <strong>{field?.label || fieldName}:</strong> {error}
                    </li>
                  );
                })}
              </ul>
            </div>
          </div>
        </div>
      )}

      {/* Form Actions */}
      <div className="mt-8 flex items-center justify-end space-x-4">
        {showResetButton && (
          <button
            type="button"
            onClick={handleReset}
            disabled={formState.isSubmitting}
            className="btn btn-secondary"
          >
            {resetButtonText}
          </button>
        )}

        <button
          type="submit"
          disabled={formState.isSubmitting || (formState.submitCount > 0 && !formState.isValid)}
          className="btn btn-primary min-w-[120px]"
        >
          {formState.isSubmitting ? (
            <div className="flex items-center">
              <ArrowPathIcon className="w-4 h-4 mr-2 animate-spin" />
              Submitting...
            </div>
          ) : (
            <div className="flex items-center">
              <CheckCircleIcon className="w-4 h-4 mr-2" />
              {submitButtonText}
            </div>
          )}
        </button>
      </div>

      {/* Form Status */}
      <div className="mt-4 text-sm text-neutral-600">
        <div className="flex items-center justify-between">
          <span>
            {formState.isValid ? (
              <span className="text-success-600 flex items-center">
                <CheckCircleIcon className="w-4 h-4 mr-1" />
                Form is valid
              </span>
            ) : hasErrors ? (
              <span className="text-danger-600 flex items-center">
                <ExclamationTriangleIcon className="w-4 h-4 mr-1" />
                {Object.keys(formState.errors).length} error(s) found
              </span>
            ) : (
              <span className="text-neutral-500">Fill out the form to continue</span>
            )}
          </span>
          
          {formState.submitCount > 0 && (
            <span className="text-neutral-500">
              Attempts: {formState.submitCount}
            </span>
          )}
        </div>
      </div>
    </form>
  );
};

// Utility function to create common validation rules
export const createValidationRules = {
  required: (): ValidationRule => ({ required: true }),
  
  email: (): ValidationRule => ({
    required: true,
    pattern: /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  }),
  
  password: (minLength = 8): ValidationRule => ({
    required: true,
    minLength,
    pattern: /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]/
  }),
  
  phone: (): ValidationRule => ({
    pattern: /^[\+]?[1-9][\d]{0,15}$/
  }),
  
  url: (): ValidationRule => ({
    pattern: /^https?:\/\/.+\..+/
  }),
  
  minLength: (min: number): ValidationRule => ({ minLength: min }),
  
  maxLength: (max: number): ValidationRule => ({ maxLength: max }),
  
  custom: (validator: (value: any) => string | null): ValidationRule => ({
    custom: validator
  })
};