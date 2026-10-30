import React from 'react';

export default function PropertyFilters({ filters, onChange, onReset }) {
  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    onChange({
      ...filters,
      [name]: type === 'checkbox' ? (checked ? true : '') : value,
    });
  };

  return (
    <div className="filter-panel">
      <div className="filter-grid">
        {/* City Filter */}
        <div className="filter-group">
          <label className="filter-label" htmlFor="city">
            City / Location
          </label>
          <select
            id="city"
            name="city"
            value={filters.city || ''}
            onChange={handleChange}
            className="filter-select"
          >
            <option value="">All Cities in KPK</option>
            <option value="Peshawar">Peshawar</option>
            <option value="Abbottabad">Abbottabad</option>
            <option value="Mardan">Mardan</option>
            <option value="Mingora">Mingora (Swat)</option>
            <option value="Nowshera">Nowshera</option>
            <option value="Kohat">Kohat</option>
          </select>
        </div>

        {/* Property Type */}
        <div className="filter-group">
          <label className="filter-label" htmlFor="property_type">
            Property Type
          </label>
          <select
            id="property_type"
            name="property_type"
            value={filters.property_type || ''}
            onChange={handleChange}
            className="filter-select"
          >
            <option value="">All Property Types</option>
            <option value="House">House / Villa</option>
            <option value="Flat">Flat / Apartment</option>
            <option value="Plot">Residential / Commercial Plot</option>
            <option value="Commercial">Commercial Property</option>
          </select>
        </div>

        {/* Purpose */}
        <div className="filter-group">
          <label className="filter-label" htmlFor="purpose">
            Purpose
          </label>
          <select
            id="purpose"
            name="purpose"
            value={filters.purpose || ''}
            onChange={handleChange}
            className="filter-select"
          >
            <option value="">For Sale & Rent</option>
            <option value="Sale">For Sale (Buy)</option>
            <option value="Rent">For Rent</option>
          </select>
        </div>

        {/* Max Budget */}
        <div className="filter-group">
          <label className="filter-label" htmlFor="max_price">
            Maximum Budget
          </label>
          <select
            id="max_price"
            name="max_price"
            value={filters.max_price || ''}
            onChange={handleChange}
            className="filter-select"
          >
            <option value="">Any Budget</option>
            <option value="5000000">Up to PKR 50 Lakh</option>
            <option value="10000000">Up to PKR 1 Crore</option>
            <option value="20000000">Up to PKR 2 Crore</option>
            <option value="30000000">Up to PKR 3 Crore</option>
            <option value="50000000">Up to PKR 5 Crore</option>
            <option value="100000000">Up to PKR 10 Crore</option>
          </select>
        </div>

        {/* Size (Marla) */}
        <div className="filter-group">
          <label className="filter-label" htmlFor="max_size">
            Property Size
          </label>
          <select
            id="max_size"
            name="max_size"
            value={filters.max_size || ''}
            onChange={handleChange}
            className="filter-select"
          >
            <option value="">Any Size</option>
            <option value="5">Up to 5 Marla</option>
            <option value="10">Up to 10 Marla</option>
            <option value="20">Up to 1 Kanal (20 Marla)</option>
            <option value="40">Up to 2 Kanal (40 Marla)</option>
          </select>
        </div>

        {/* Bedrooms */}
        <div className="filter-group">
          <label className="filter-label" htmlFor="bedrooms">
            Bedrooms
          </label>
          <select
            id="bedrooms"
            name="bedrooms"
            value={filters.bedrooms || ''}
            onChange={handleChange}
            className="filter-select"
          >
            <option value="">Any Bedrooms</option>
            <option value="1">1+ Bedroom</option>
            <option value="2">2+ Bedrooms</option>
            <option value="3">3+ Bedrooms</option>
            <option value="4">4+ Bedrooms</option>
            <option value="5">5+ Bedrooms</option>
          </select>
        </div>

        {/* Sort By */}
        <div className="filter-group">
          <label className="filter-label" htmlFor="sort_by">
            Sort Order
          </label>
          <select
            id="sort_by"
            name="sort_by"
            value={filters.sort_by || 'latest'}
            onChange={handleChange}
            className="filter-select"
          >
            <option value="latest">Newest Listings</option>
            <option value="price_asc">Price: Low to High</option>
            <option value="price_desc">Price: High to Low</option>
            <option value="size_desc">Size: Large to Small</option>
            <option value="size_asc">Size: Small to Large</option>
          </select>
        </div>

        {/* Parking Checkbox */}
        <div className="filter-group" style={{ justifyContent: 'center' }}>
          <label
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem',
              cursor: 'pointer',
              marginTop: '1.25rem',
              fontSize: '0.9rem',
              fontWeight: 500,
            }}
          >
            <input
              type="checkbox"
              name="parking_available"
              checked={Boolean(filters.parking_available)}
              onChange={handleChange}
              style={{ width: '16px', height: '16px', accentColor: 'var(--primary)' }}
            />
            <span>Dedicated Parking Only</span>
          </label>
        </div>
      </div>

      {/* Filter Actions */}
      <div className="filter-actions">
        <button type="button" className="btn btn-secondary btn-sm" onClick={onReset}>
          Reset All Filters
        </button>
      </div>
    </div>
  );
}
