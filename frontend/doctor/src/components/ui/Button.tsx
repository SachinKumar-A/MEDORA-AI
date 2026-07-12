import React from 'react';
import { motion } from 'framer-motion';

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'outline' | 'critical' | 'success' | 'ghost';
  size?: 'sm' | 'md' | 'lg';
  fullWidth?: boolean;
}

export const Button: React.FC<ButtonProps> = ({
  children,
  variant = 'primary',
  size = 'md',
  fullWidth = false,
  className = '',
  disabled,
  ...props
}) => {
  const baseStyle = 'inline-flex items-center justify-center font-medium rounded-xl transition-colors focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary disabled:opacity-50 disabled:pointer-events-none';
  
  const variants = {
    primary: 'bg-primary text-white hover:bg-primary-hover shadow-premium hover:shadow-premium-hover focus:ring-primary',
    secondary: 'bg-secondary text-white hover:bg-secondary-hover shadow-premium hover:shadow-premium-hover focus:ring-secondary',
    outline: 'border border-light-border dark:border-dark-border bg-transparent text-light-text dark:text-dark-text hover:bg-light-bg dark:hover:bg-dark-border',
    critical: 'bg-critical text-white hover:bg-critical-hover shadow-premium hover:shadow-premium-hover focus:ring-critical',
    success: 'bg-success text-white hover:bg-success-hover shadow-premium hover:shadow-premium-hover focus:ring-success',
    ghost: 'bg-transparent hover:bg-light-bg dark:hover:bg-dark-border text-light-text dark:text-dark-text',
  };

  const sizes = {
    sm: 'px-3 py-1.5 text-xs',
    md: 'px-4 py-2.5 text-sm',
    lg: 'px-6 py-3.5 text-base',
  };

  const combinedClassName = `${baseStyle} ${variants[variant]} ${sizes[size]} ${fullWidth ? 'w-full' : ''} ${className}`;

  return (
    <motion.button
      whileHover={disabled ? {} : { scale: 1.015 }}
      whileTap={disabled ? {} : { scale: 0.985 }}
      className={combinedClassName}
      disabled={disabled}
      {...(props as any)}
    >
      {children}
    </motion.button>
  );
};
