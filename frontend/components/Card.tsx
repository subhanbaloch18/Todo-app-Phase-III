import React from 'react';

interface CardProps {
  children: React.ReactNode;
  className?: string;
  title?: string;
  description?: string;
}

export const Card: React.FC<CardProps> = ({
  children,
  className = '',
  title,
  description,
}) => {
  return (
    <div className={`rounded-lg border bg-card text-card-foreground shadow-sm ${className}`}>
      {(title || description) && (
        <div className="p-6 pb-4">
          {title && (
            <h3 className="text-2xl font-semibold leading-none tracking-tight mb-2">
              {title}
            </h3>
          )}
          {description && (
            <p className="text-sm text-muted-foreground">
              {description}
            </p>
          )}
        </div>
      )}
      <div className={`${title || description ? 'pt-0 px-6' : 'p-6'}`}>
        {children}
      </div>
    </div>
  );
};