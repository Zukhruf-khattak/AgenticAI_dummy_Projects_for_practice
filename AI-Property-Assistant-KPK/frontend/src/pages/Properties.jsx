import React, { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import PropertyFilters from '../components/PropertyFilters';
import PropertyList from '../components/PropertyList';
import { getProperties } from '../services/api';

export default function Properties() {
  const [searchParams, setSearchParams] = useSearchParams();

  const [filters, setFilters] = useState({
    city: searchParams.get('city') || '',
    property_type: searchParams.get('property_type') || '',
    purpose: searchParams.get('purpose') || '',
    max_price: searchParams.get('max_price') || '',
    max_size: searchParams.get('max_size') || '',
    bedrooms: searchParams.get('bedrooms') || '',
    parking_available: searchParams.get('parking_available') === 'true',
    sort_by: searchParams.get('sort_by') || 'latest',
    limit: 24,
  });

  const [properties, setProperties] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Sync state if URL query params change (e.g. user clicks location from nav/home)
  useEffect(() => {
    const cityParam = searchParams.get('city');
    if (cityParam !== null && cityParam !== filters.city) {
      setFilters((prev) => ({ ...prev, city: cityParam }));
    }
  }, [searchParams]);

  useEffect(() => {
    async function fetchProperties() {
      try {
        setLoading(true);
        setError(null);

        const cleanFilters = {};
        Object.entries(filters).forEach(([key, val]) => {
          if (val !== '' && val !== null && val !== undefined) {
            cleanFilters[key] = val;
          }
        });

        const data = await getProperties(cleanFilters);
        setProperties(Array.isArray(data) ? data : []);
      } catch (err) {
        setError(err.message || 'Failed to load properties');
      } finally {
        setLoading(false);
      }
    }

    fetchProperties();
  }, [filters]);

  const handleFilterChange = (newFilters) => {
    setFilters(newFilters);
    // Update URL query params for shareability
    const newParams = {};
    if (newFilters.city) newParams.city = newFilters.city;
    if (newFilters.property_type) newParams.property_type = newFilters.property_type;
    if (newFilters.purpose) newParams.purpose = newFilters.purpose;
    if (newFilters.max_price) newParams.max_price = newFilters.max_price;
    setSearchParams(newParams, { replace: true });
  };

  const handleResetFilters = () => {
    const resetState = {
      city: '',
      property_type: '',
      purpose: '',
      max_price: '',
      max_size: '',
      bedrooms: '',
      parking_available: false,
      sort_by: 'latest',
      limit: 24,
    };
    setFilters(resetState);
    setSearchParams({}, { replace: true });
  };

  return (
    <div className="main-content" style={{ padding: '2.5rem 0 4.5rem 0' }}>
      <div className="container">
        {/* Page Title & Breadcrumb */}
        <div className="breadcrumb">
          <a href="/">Home</a>
          <span>/</span>
          <span>Properties</span>
        </div>

        <div style={{ marginBottom: '2rem' }}>
          <span className="badge badge-primary" style={{ marginBottom: '0.5rem' }}>
            Property Catalog
          </span>
          <h1 style={{ fontSize: '2.4rem', marginBottom: '0.5rem' }}>
            {filters.city ? `Properties in ${filters.city}` : 'All Properties across KPK'}
          </h1>
          <p style={{ color: 'var(--text-secondary)' }}>
            Browse residential and commercial properties with verified specifications and transparent pricing.
          </p>
        </div>

        {/* Filter Bar */}
        <PropertyFilters
          filters={filters}
          onChange={handleFilterChange}
          onReset={handleResetFilters}
        />

        {/* Results Header */}
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            marginBottom: '1.5rem',
          }}
        >
          <p style={{ fontWeight: 600, color: 'var(--text-secondary)' }}>
            {loading ? 'Searching database...' : `Showing ${properties.length} properties found`}
          </p>
        </div>

        {/* Property Grid */}
        <PropertyList
          properties={properties}
          loading={loading}
          error={error}
          onReset={handleResetFilters}
        />
      </div>
    </div>
  );
}
