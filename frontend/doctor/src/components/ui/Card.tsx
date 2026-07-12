import React from 'react';
import { motion } from 'framer-motion';

interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  hoverEffect?: boolean;
  animate?: boolean;
}

export const Card: React.FC<CardProps> = ({
  children,
  className = '',
  hoverEffect = false,
  animate = false,
  ...props
}) => {
  const baseStyle = 'bg-light-card dark:bg-dark-card border border-light-border dark:border-dark-border rounded-2xl p-6 transition-all duration-300';
  const shadowStyle = 'shadow-premium dark:shadow-premium-dark';
  const hoverStyle = hoverEffect ? 'hover:shadow-premium-hover dark:hover:shadow-premium-dark-hover hover:border-slate-300 dark:hover:border-slate-700 cursor-pointer transform hover:-translate-y-0.5' : '';
  const combinedClassName = `${baseStyle} ${shadowStyle} ${hoverStyle} ${className}`;

  if (animate) {
    return (
      <motion.div
        initial={{ opacity: 0, y: 15 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4, ease: 'easeOut' }}
        className={combinedClassName}
        {...(props as any)}
      >
        {children}
      </motion.div>
    );
  }

  return (
    <div className={combinedClassName} {...props}>
      {children}
    </div>
  );
};

export const CardHeader: React.FC<React.HTMLAttributes<HTMLDivElement>> = ({ children, className = '', ...props }) => (
  <div className={`flex flex-col gap-1.5 mb-4 ${className}`} {...props}>
    {children}
  </div>
);

export const CardTitle: React.FC<React.HTMLAttributes<HTMLHeadingElement>> = ({ children, className = '', ...props }) => (
  <h3 className={`text-lg font-bold tracking-tight text-light-text dark:text-dark-text ${className}`} {...props}>
    {children}
  </h3>
);

export const CardDescription: React.FC<React.HTMLAttributes<HTMLParagraphElement>> = ({ children, className = '', ...props }) => (
  <p className={`text-xs text-light-muted dark:text-dark-muted ${className}`} {...props}>
    {children}
  </p>
);

export const CardContent: React.FC<React.HTMLAttributes<HTMLDivElement>> = ({ children, className = '', ...props }) => (
  <div className={`${className}`} {...props}>
    {children}
  </div>
);
