import React from 'react';

type BadgeVariant = 'critical' | 'high' | 'medium' | 'low' | 'info' | 'success' | 'gray';

interface BadgeProps {
  children: React.ReactNode;
  variant?: BadgeVariant;
  pulse?: boolean;
  className?: string;
}

export const Badge: React.FC<BadgeProps> = ({
  children,
  variant = 'gray',
  pulse = false,
  className = '',
}) => {
  const baseStyle = 'inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-semibold border transition-all';
  
  const variants = {
    critical: 'bg-critical/10 text-critical border-critical/20 dark:bg-critical/20 dark:text-critical/80 dark:border-critical/50 shadow-[0_0_8px_rgba(229,57,53,0.08)]',
    high: 'bg-warning/10 text-warning border-warning/20 dark:bg-warning/20 dark:text-warning/80 dark:border-warning/50 shadow-[0_0_8px_rgba(243,156,18,0.08)]',
    medium: 'bg-warning/10 text-warning border-warning/20 dark:bg-warning/20 dark:text-warning/80 dark:border-warning/50',
    low: 'bg-success/10 text-success border-success/20 dark:bg-success/20 dark:text-success/80 dark:border-success/50',
    info: 'bg-primary/10 text-primary border-primary/20 dark:bg-primary/20 dark:text-primary/80 dark:border-primary/50',
    success: 'bg-success/10 text-success border-success/20 dark:bg-success/20 dark:text-success/80 dark:border-success/50',
    gray: 'bg-slate-50 text-slate-700 border-slate-200 dark:bg-slate-800/40 dark:text-slate-300 dark:border-slate-700/50',
  };

  const dotColors = {
    critical: 'bg-critical shadow-[0_0_8px_rgba(229,57,53,0.08)]',
    high: 'bg-warning shadow-[0_0_8px_rgba(243,156,18,0.08)]',
    medium: 'bg-warning',
    low: 'bg-success',
    info: 'bg-primary',
    success: 'bg-success',
    gray: 'bg-slate-400',
  };

  return (
    <span className={`${baseStyle} ${variants[variant]} ${className}`}>
      {pulse && (
        <span className="relative flex h-2 w-2">
          <span className={`animate-ping absolute inline-flex h-full w-full rounded-full opacity-75 ${dotColors[variant]}`}></span>
          <span className={`relative inline-flex rounded-full h-2 w-2 ${dotColors[variant]}`}></span>
        </span>
      )}
      {!pulse && <span className={`h-1.5 w-1.5 rounded-full ${dotColors[variant]}`}></span>}
      {children}
    </span>
  );
};
