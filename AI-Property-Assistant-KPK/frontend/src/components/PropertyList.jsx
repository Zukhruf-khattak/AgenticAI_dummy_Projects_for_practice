import React from 'react';
import PropertyCard from './PropertyCard';

export default function PropertyList({ properties = [], loading = false, error = null, onReset = null }) {
  if (loading) {
    return (
      <div className="properties-grid">
        {[1, 2, 3, 4, 5, 6].map((idx) => (
          <div key={idx} className="skeleton-card skeleton" />
        ))}
      </div>
    );
  }

  if (error) {
    return (
      <div
        style={{
          textAlign: 'center',
          padding: '3rem 1.5rem',
          backgroundColor: 'var(--bg-surface)',
          borderRadius: 'var(--radius-lg)',
          border: '1px solid var(--border-default)',
        }}
      >
        <svg
          width="48"
          height="48"
          viewBox="0 0 24 24"
          fill="none"
          stroke="var(--error)"
          strokeWidth="1.5"
          style={{ marginBottom: '1rem' }}
        >
          <circle cx="12" cy="12" r="10" />
          <line x1="12" y1="8" x2="12" y2="12" />
          <line x1="12" y1="16" x2="12.01" y2="16" />
        </svg>
        <h3 style={{ marginBottom: '0.5rem', color: 'var(--text-primary)' }}>Unable to Load Properties</h3>
        <p style={{ maxWidth: '450px', margin: '0 auto 1.5rem auto', color: 'var(--text-secondary)' }}>
          {error}
        </p>
        {onReset && (
          <button className="btn btn-secondary" onClick={onReset}>
            Retry Loading
          </button>
        )}
      </div>
    );
  }

  if (!properties || properties.length === 0) {
    return (
      <div
        style={{
          textAlign: 'center',
          padding: '3.5rem 1.5rem',
          backgroundColor: 'var(--bg-surface)',
          borderRadius: 'var(--radius-lg)',
          border: '1px solid var(--border-default)',
        }}
      >
        <svg
          width="48"
          height="48"
          viewBox="0 0 24 24"
          fill="none"
          stroke="var(--text-muted)"
          strokeWidth="1.5"
          style={{ marginBottom: '1rem' }}
        >
          <path d="M3 9.5L12 3l9 6.5V20a1 1 0 01-1 1H4a1 1 0 01-1-1V9.5z" />
          <path d="M9 21V12h6v9" />
        </svg>
        <h3 style={{ marginBottom: '0.5rem', color: 'var(--text-primary)' }}>No Properties Found</h3>
        <p style={{ maxWidth: '420px', margin: '0 auto 1.5rem auto', color: 'var(--text-secondary)' }}>
          We couldn't find any properties matching your current filter criteria. Try adjusting your city, budget, or size requirements.
        </p>
        {onReset && (
          <button className="btn btn-primary btn-sm" onClick={onReset}>
            Reset All Filters
          </button>
        )}
      </div>
    );
  }

  return (
    <div className="properties-grid">
      {properties.map((property) => (
        <PropertyCard key={property.id || property.property_id} property={property} />
      ))}
    </div>
  );
}
