import React, { forwardRef } from 'react';

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  leftIcon?: React.ReactNode;
  rightIcon?: React.ReactNode;
  fullWidth?: boolean;
}

export const Input = forwardRef<HTMLInputElement, InputProps>(({
  label,
  error,
  leftIcon,
  rightIcon,
  fullWidth = true,
  className = '',
  id,
  type = 'text',
  ...props
}, ref) => {
  const inputId = id || `input-${Math.random().toString(36).substr(2, 9)}`;

  const baseInputStyle = 'block w-full rounded-xl border border-light-border dark:border-dark-border bg-white dark:bg-dark-card/50 text-light-text dark:text-dark-text placeholder-light-muted dark:placeholder-dark-muted focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-all text-sm';
  const iconPaddingClass = `${leftIcon ? 'pl-10' : 'pl-4'} ${rightIcon ? 'pr-10' : 'pr-4'}`;
  const errorStyle = error ? 'border-critical focus:ring-critical' : '';
  const combinedInputStyle = `${baseInputStyle} py-2.5 ${iconPaddingClass} ${errorStyle} ${className}`;

  return (
    <div className={`${fullWidth ? 'w-full' : ''} flex flex-col gap-1.5`}>
      {label && (
        <label htmlFor={inputId} className="text-xs font-semibold text-light-muted dark:text-dark-muted uppercase tracking-wider">
          {label}
        </label>
      )}
      <div className="relative flex items-center">
        {leftIcon && (
          <div className="absolute left-3.5 text-light-muted dark:text-dark-muted pointer-events-none">
            {leftIcon}
          </div>
        )}
        <input
          ref={ref}
          id={inputId}
          type={type}
          className={combinedInputStyle}
          {...props}
        />
        {rightIcon && (
          <div className="absolute right-3.5 text-light-muted dark:text-dark-muted">
            {rightIcon}
          </div>
        )}
      </div>
      {error && (
        <span className="text-xs font-medium text-critical animate-pulse">
          {error}
        </span>
      )}
    </div>
  );
});

Input.displayName = 'Input';
