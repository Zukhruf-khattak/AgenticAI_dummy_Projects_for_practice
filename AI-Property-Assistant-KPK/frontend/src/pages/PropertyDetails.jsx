import React, { useState, useEffect } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { getPropertyById } from '../services/api';
import { formatPKR } from '../components/PropertyCard';

export default function PropertyDetails() {
  const { propertyId } = useParams();
  const navigate = useNavigate();
  const [property, setProperty] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function fetchDetails() {
      try {
        setLoading(true);
        setError(null);
        const data = await getPropertyById(propertyId);
        setProperty(data);
      } catch (err) {
        setError(err.message || 'Unable to retrieve property details.');
      } finally {
        setLoading(false);
      }
    }
    fetchDetails();
  }, [propertyId]);

  const handleAskAssistant = () => {
    const prompt = `Tell me more about property ${property?.property_id || propertyId} located in ${property?.locality || ''}, ${property?.city || 'KPK'}`;
    navigate(`/assistant?q=${encodeURIComponent(prompt)}`);
  };

  if (loading) {
    return (
      <div className="main-content container" style={{ padding: '3.5rem 1.5rem' }}>
        <div className="skeleton-card skeleton" style={{ height: '500px' }} />
      </div>
    );
  }

  if (error || !property) {
    return (
      <div className="main-content container" style={{ padding: '4rem 1.5rem', textAlign: 'center' }}>
        <div style={{ maxWidth: '500px', margin: '0 auto', backgroundColor: 'var(--bg-surface)', padding: '2.5rem', borderRadius: 'var(--radius-lg)', border: '1px solid var(--border-default)' }}>
          <h2 style={{ marginBottom: '1rem', color: 'var(--error)' }}>Property Not Found</h2>
          <p style={{ marginBottom: '1.5rem', color: 'var(--text-secondary)' }}>
            {error || `We could not find any property with ID ${propertyId}.`}
          </p>
          <Link to="/properties" className="btn btn-primary">
            &larr; Back to All Properties
          </Link>
        </div>
      </div>
    );
  }

  const isForRent = (property.purpose || '').toLowerCase() === 'rent';

  const amenitiesList = [
    { label: 'Sui Gas', active: property.gas },
    { label: 'Electricity', active: property.electricity },
    { label: 'Water Supply', active: property.water_supply },
    { label: 'Sewerage', active: property.sewerage },
    { label: 'Dedicated Parking', active: property.parking_available },
    { label: 'Garage', active: property.garage },
    { label: '24/7 Security', active: property.security },
    { label: 'CCTV Surveillance', active: property.cctv },
    { label: 'Boundary Wall', active: property.boundary_wall },
    { label: 'Solar Power System', active: property.solar },
    { label: 'High-speed Internet', active: property.internet },
    { label: 'Garden / Lawn', active: property.garden },
    { label: 'Basement', active: property.basement },
    { label: 'Servant Quarter', active: property.servant_quarter },
  ];

  return (
    <div className="main-content" style={{ padding: '2rem 0 4.5rem 0' }}>
      <div className="container">
        {/* Breadcrumbs */}
        <div className="breadcrumb">
          <Link to="/">Home</Link>
          <span>/</span>
          <Link to="/properties">Properties</Link>
          <span>/</span>
          <span>{property.property_id}</span>
        </div>

        {/* Hero Card / Title Block */}
        <div
          style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-default)',
            borderRadius: 'var(--radius-lg)',
            padding: '2rem',
            marginBottom: '2rem',
            boxShadow: 'var(--shadow-sm)',
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '1rem' }}>
            <div>
              <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '0.75rem', flexWrap: 'wrap' }}>
                <span className={`badge ${isForRent ? 'badge-secondary' : 'badge-primary'}`}>
                  {property.purpose || 'For Sale'}
                </span>
                <span className="badge badge-secondary">
                  {property.property_type || 'Property'}
                </span>
                {property.verification_status && (
                  <span className="badge badge-success">
                    {property.verification_status}
                  </span>
                )}
              </div>

              <h1 style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>
                {property.title || `${property.size_marla} Marla ${property.property_type} in ${property.locality || property.city}`}
              </h1>

              <p style={{ fontSize: '1.05rem', color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z" />
                  <circle cx="12" cy="10" r="3" />
                </svg>
                {property.address ? `${property.address}, ` : ''}{property.locality ? `${property.locality}, ` : ''}{property.city}, {property.district || 'KPK'}
              </p>
            </div>

            {/* Price Box */}
            <div style={{ textAlign: 'right' }}>
              <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)', fontWeight: 600 }}>
                {isForRent ? 'MONTHLY RENT' : 'TOTAL PRICE'}
              </div>
              <div style={{ fontFamily: 'var(--font-heading)', fontSize: '2.2rem', fontWeight: 800, color: 'var(--primary)' }}>
                {formatPKR(property.price_pkr)}
              </div>
              {property.price_per_marla_pkr && (
                <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                  ({formatPKR(property.price_per_marla_pkr)} / Marla)
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Two-Column Grid: Details vs Sidebar */}
        <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '2rem' }}>
          {/* Main Details Column */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
            {/* 1. Quick Specs Grid */}
            <div
              style={{
                backgroundColor: 'var(--bg-surface)',
                border: '1px solid var(--border-default)',
                borderRadius: 'var(--radius-lg)',
                padding: '1.75rem',
              }}
            >
              <h3 style={{ fontSize: '1.25rem', marginBottom: '1.25rem' }}>Property Overview</h3>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1.25rem' }}>
                <div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Property Size</div>
                  <div style={{ fontWeight: 700, fontSize: '1.1rem' }}>{property.size_marla} Marla</div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>({property.area_sqft} sq.ft)</div>
                </div>

                {property.bedrooms !== null && (
                  <div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Bedrooms</div>
                    <div style={{ fontWeight: 700, fontSize: '1.1rem' }}>{property.bedrooms} Beds</div>
                  </div>
                )}

                {property.bathrooms !== null && (
                  <div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Bathrooms</div>
                    <div style={{ fontWeight: 700, fontSize: '1.1rem' }}>{property.bathrooms} Baths</div>
                  </div>
                )}

                {property.floors !== null && (
                  <div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Total Storeys</div>
                    <div style={{ fontWeight: 700, fontSize: '1.1rem' }}>{property.floors} Storey</div>
                  </div>
                )}

                {property.road_width_ft && (
                  <div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Front Road Width</div>
                    <div style={{ fontWeight: 700, fontSize: '1.1rem' }}>{property.road_width_ft} Feet</div>
                  </div>
                )}

                {property.furnishing && (
                  <div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Furnishing</div>
                    <div style={{ fontWeight: 700, fontSize: '1.1rem' }}>{property.furnishing}</div>
                  </div>
                )}

                {property.condition && (
                  <div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Condition</div>
                    <div style={{ fontWeight: 700, fontSize: '1.1rem' }}>{property.condition}</div>
                  </div>
                )}

                {property.facing && (
                  <div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Direction Facing</div>
                    <div style={{ fontWeight: 700, fontSize: '1.1rem' }}>{property.facing}</div>
                  </div>
                )}

                <div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Property ID</div>
                  <div style={{ fontWeight: 700, fontSize: '0.95rem', fontFamily: 'monospace' }}>{property.property_id}</div>
                </div>
              </div>
            </div>

            {/* 2. Amenities Checklist */}
            <div
              style={{
                backgroundColor: 'var(--bg-surface)',
                border: '1px solid var(--border-default)',
                borderRadius: 'var(--radius-lg)',
                padding: '1.75rem',
              }}
            >
              <h3 style={{ fontSize: '1.25rem', marginBottom: '1.25rem' }}>Utilities & Features</h3>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '0.85rem' }}>
                {amenitiesList.map((item, idx) => (
                  <div
                    key={idx}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '0.65rem',
                      fontSize: '0.95rem',
                      color: item.active ? 'var(--text-primary)' : 'var(--text-muted)',
                      textDecoration: item.active ? 'none' : 'line-through',
                    }}
                  >
                    {item.active ? (
                      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="var(--success)" strokeWidth="2.5">
                        <polyline points="20 6 9 17 4 12" />
                      </svg>
                    ) : (
                      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="var(--text-muted)" strokeWidth="2">
                        <line x1="18" y1="6" x2="6" y2="18" />
                        <line x1="6" y1="6" x2="18" y2="18" />
                      </svg>
                    )}
                    <span>{item.label}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* 3. Nearby Landmark Distances */}
            <div
              style={{
                backgroundColor: 'var(--bg-surface)',
                border: '1px solid var(--border-default)',
                borderRadius: 'var(--radius-lg)',
                padding: '1.75rem',
              }}
            >
              <h3 style={{ fontSize: '1.25rem', marginBottom: '1.25rem' }}>Nearby Distances</h3>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '1rem', textAlign: 'center' }}>
                <div style={{ padding: '1rem', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-md)' }}>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>School</div>
                  <div style={{ fontSize: '1.2rem', fontWeight: 700, color: 'var(--primary)' }}>
                    {property.nearby_school_km !== null ? `${property.nearby_school_km} km` : 'N/A'}
                  </div>
                </div>

                <div style={{ padding: '1rem', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-md)' }}>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>Hospital</div>
                  <div style={{ fontSize: '1.2rem', fontWeight: 700, color: 'var(--primary)' }}>
                    {property.nearby_hospital_km !== null ? `${property.nearby_hospital_km} km` : 'N/A'}
                  </div>
                </div>

                <div style={{ padding: '1rem', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-md)' }}>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>Market</div>
                  <div style={{ fontSize: '1.2rem', fontWeight: 700, color: 'var(--primary)' }}>
                    {property.nearby_market_km !== null ? `${property.nearby_market_km} km` : 'N/A'}
                  </div>
                </div>

                <div style={{ padding: '1rem', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-md)' }}>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>Mosque</div>
                  <div style={{ fontSize: '1.2rem', fontWeight: 700, color: 'var(--primary)' }}>
                    {property.nearby_mosque_km !== null ? `${property.nearby_mosque_km} km` : 'N/A'}
                  </div>
                </div>
              </div>
            </div>

            {/* 4. Full Description */}
            <div
              style={{
                backgroundColor: 'var(--bg-surface)',
                border: '1px solid var(--border-default)',
                borderRadius: 'var(--radius-lg)',
                padding: '1.75rem',
              }}
            >
              <h3 style={{ fontSize: '1.25rem', marginBottom: '0.75rem' }}>Property Description</h3>
              <p style={{ lineHeight: '1.7', color: 'var(--text-secondary)' }}>
                {property.description || `Modern ${property.size_marla} Marla ${property.property_type} situated in ${property.locality}, ${property.city}. Featuring solid construction, reliable water and electricity connection, and direct access to main road.`}
              </p>
            </div>
          </div>

          {/* Sidebar Column */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
            {/* Ask AI Box */}
            <div
              style={{
                backgroundColor: 'var(--bg-highlight)',
                border: '1.5px solid var(--primary-border)',
                borderRadius: 'var(--radius-lg)',
                padding: '1.75rem',
                textAlign: 'center',
              }}
            >
              <div
                style={{
                  width: '48px',
                  height: '48px',
                  backgroundColor: 'var(--primary-light)',
                  color: 'var(--primary)',
                  borderRadius: '50%',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  margin: '0 auto 1rem auto',
                  fontWeight: 700,
                }}
              >
                AI
              </div>
              <h3 style={{ fontSize: '1.2rem', marginBottom: '0.5rem' }}>Ask AI About This Property</h3>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', marginBottom: '1.25rem' }}>
                Ask our assistant about verification documents, neighborhood details, or comparison with other {property.city} properties.
              </p>
              <button className="btn btn-primary" style={{ width: '100%' }} onClick={handleAskAssistant}>
                Ask Assistant Now &rarr;
              </button>
            </div>

            {/* Verification Advice */}
            <div
              style={{
                backgroundColor: 'var(--bg-surface)',
                border: '1px solid var(--border-default)',
                borderRadius: 'var(--radius-lg)',
                padding: '1.5rem',
              }}
            >
              <h4 style={{ fontSize: '1rem', marginBottom: '0.75rem' }}>Buyer Due Diligence</h4>
              <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: '1.5', marginBottom: '1rem' }}>
                Always verify the Fard-e-Malkiat from Patwarkhana and ensure no outstanding TMA / PDA dues before paying token money.
              </p>
              <Link to="/assistant?q=What%20documents%20should%20I%20verify%20before%20buying%20a%20house?" style={{ fontSize: '0.85rem', fontWeight: 600 }}>
                Read Verification Guide &rarr;
              </Link>
            </div>

            {/* Practice Data Notice */}
            <div className="disclaimer-banner" style={{ marginTop: 0 }}>
              <span style={{ fontSize: '0.8rem' }}>
                Synthetic record for educational demonstration.
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
