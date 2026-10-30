/**
 * src/components/common/LoadingSpinner.tsx — Loading Indicator (Light Mode)
 */

import React from 'react';

interface LoadingSpinnerProps {
  size?: 'sm' | 'md' | 'lg';
  message?: string;
  className?: string;
}

const sizeClasses = {
  sm: 'w-4 h-4 border-2',
  md: 'w-8 h-8 border-2',
  lg: 'w-12 h-12 border-3',
};

const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({
  size = 'md',
  message,
  className = '',
}) => {
  return (
    <div className={`flex flex-col items-center gap-3 ${className}`}>
      <div
        className={`
          ${sizeClasses[size]}
          rounded-full border-slate-200 border-t-indigo-600
          animate-spin
        `}
        role="status"
        aria-label={message || 'Loading'}
      />
      {message && (
        <p className="text-xs font-semibold text-slate-500 animate-pulse-soft">{message}</p>
      )}
    </div>
  );
};

export default LoadingSpinner;
