import React from 'react';
import { Link } from 'react-router-dom';

/**
 * Format raw PKR prices into Pakistani Crore/Lakh conventions
 */
export function formatPKR(price) {
  if (!price && price !== 0) return 'Price on Request';
  const num = Number(price);
  if (num >= 10_000_000) {
    const crore = (num / 10_000_000).toFixed(2).replace(/\.00$/, '');
    return `PKR ${crore} Crore`;
  }
  if (num >= 100_000) {
    const lakh = (num / 100_000).toFixed(2).replace(/\.00$/, '');
    return `PKR ${lakh} Lakh`;
  }
  return `PKR ${num.toLocaleString()}`;
}

export default function PropertyCard({ property }) {
  if (!property) return null;

  const propId = property.property_id || `KPK-PROP-${String(property.id || '').padStart(5, '0')}`;
  const isForRent = (property.purpose || '').toLowerCase() === 'rent';
  const isVerified = (property.verification_status || '').toLowerCase().includes('verified') || property.verification_status === 'Yes';

  return (
    <article className="property-card">
      {/* Visual Header / Placeholder Illustration */}
      <div className="property-card-header">
        <svg
          className="property-placeholder-icon"
          width="70"
          height="70"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.2"
        >
          <path d="M3 9.5L12 3l9 6.5V20a1 1 0 01-1 1H4a1 1 0 01-1-1V9.5z" />
          <path d="M9 21V12h6v9" />
          <path d="M9 7h6" />
        </svg>

        {/* Top Badges */}
        <div className="property-card-badges">
          <span className={`badge ${isForRent ? 'badge-secondary' : 'badge-primary'}`}>
            {property.purpose || 'For Sale'}
          </span>
          <span className="badge badge-secondary">
            {property.property_type || 'Property'}
          </span>
        </div>
      </div>

      {/* Card Content */}
      <div className="property-card-body">
        <div className="property-card-price">
          {formatPKR(property.price_pkr)}
          {isForRent && <span style={{ fontSize: '0.8rem', fontWeight: 500, color: 'var(--text-secondary)' }}> / month</span>}
        </div>

        <div className="property-card-location">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z" />
            <circle cx="12" cy="10" r="3" />
          </svg>
          <span>{property.locality ? `${property.locality}, ` : ''}{property.city || 'KPK'}</span>
        </div>

        {/* Specs Row */}
        <div className="property-card-specs">
          <div className="spec-item" title="Property Size">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <rect x="3" y="3" width="18" height="18" rx="2" />
              <path d="M3 9h18M9 21V9" />
            </svg>
            <span>{property.size_marla || 0} Marla</span>
          </div>

          {property.bedrooms !== null && property.bedrooms !== undefined && (
            <div className="spec-item" title="Bedrooms">
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M2 4v16M2 8h18a2 2 0 012 2v10M2 17h20M6 8v9" />
              </svg>
              <span>{property.bedrooms} Bed</span>
            </div>
          )}

          {property.bathrooms !== null && property.bathrooms !== undefined && (
            <div className="spec-item" title="Bathrooms">
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M9 6v6a3 3 0 006 0V6" />
                <path d="M4 12h16" />
              </svg>
              <span>{property.bathrooms} Bath</span>
            </div>
          )}

          {property.parking_available && (
            <div className="spec-item" title="Parking Available">
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <circle cx="12" cy="12" r="10" />
                <path d="M9 17V7h4a3 3 0 010 6H9" />
              </svg>
              <span>Parking</span>
            </div>
          )}
        </div>

        {/* Short description */}
        <p className="property-card-desc">
          {property.description || `Beautiful ${property.size_marla || ''} Marla ${property.property_type || 'property'} located in prime ${property.locality || property.city || 'KPK'}.`}
        </p>

        {/* Card Footer */}
        <div className="property-card-footer">
          <span className="property-id-badge">{propId}</span>
          <Link to={`/properties/${encodeURIComponent(propId)}`} className="btn btn-secondary btn-sm">
            View Details
          </Link>
        </div>
      </div>
    </article>
  );
}
