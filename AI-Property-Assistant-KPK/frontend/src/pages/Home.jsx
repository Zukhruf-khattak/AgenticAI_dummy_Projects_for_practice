import React, { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import PropertyList from '../components/PropertyList';
import { getProperties } from '../services/api';

const POPULAR_LOCATIONS = [
  {
    city: 'Peshawar',
    tagline: 'Provincial Capital',
    desc: 'Hayatabad, University Town, Ring Road & Warsak Road',
  },
  {
    city: 'Abbottabad',
    tagline: 'Hazara Region',
    desc: 'Mandian, Jinnahabad, Supply & Karakoram Highway',
  },
  {
    city: 'Mardan',
    tagline: 'Central KPK',
    desc: 'Sheikh Maltoon Town, Baghdada & Cantt areas',
  },
  {
    city: 'Mingora',
    tagline: 'Swat Valley',
    desc: 'Saidu Sharif, Haji Baba & scenic tourist belt',
  },
  {
    city: 'Nowshera',
    tagline: 'Industrial & River Hub',
    desc: 'Risalpur, Nowshera Cantt & GT Road',
  },
  {
    city: 'Kohat',
    tagline: 'Southern Gateway',
    desc: 'KDA Township, Kohat Cantt & Rawalpindi Road',
  },
];

const SUGGESTIONS = [
  '10 marla house in Peshawar',
  'Apartment in Mardan under 1 crore',
  'Property in Abbottabad with parking',
  'Commercial plot in Swat',
];

export default function Home() {
  const [searchQuery, setSearchQuery] = useState('');
  const [featuredProperties, setFeaturedProperties] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    async function loadFeatured() {
      try {
        setLoading(true);
        const data = await getProperties({ limit: 6, sort_by: 'latest' });
        setFeaturedProperties(Array.isArray(data) ? data : []);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    loadFeatured();
  }, []);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/assistant?q=${encodeURIComponent(searchQuery.trim())}`);
    } else {
      navigate('/properties');
    }
  };

  const handleSuggestionClick = (query) => {
    navigate(`/assistant?q=${encodeURIComponent(query)}`);
  };

  return (
    <div className="main-content">
      {/* 1. HERO SECTION */}
      <section className="hero">
        <div className="hero-bg-shapes" aria-hidden="true">
          <div className="hero-blob hero-blob-1" />
          <div className="hero-blob hero-blob-2" />
          <div className="hero-grid-pattern" />
        </div>

        <div className="container hero-content">
          <div className="hero-tag animate-fade-in">
            <span className="dot" />
            <span>AI-Powered Real Estate Discovery in KPK</span>
          </div>

          <h1 className="animate-fade-in-up delay-1">
            Find the Right Property <br />in <span>Khyber Pakhtunkhwa</span>
          </h1>

          <p className="hero-desc animate-fade-in-up delay-2">
            Search properties using simple natural language. Tell our AI assistant what you are looking for and discover matching verified listings.
          </p>

          {/* Search Input Box */}
          <form onSubmit={handleSearchSubmit} className="hero-search-wrapper">
            <div className="hero-search-input-row">
              <svg
                className="hero-search-icon"
                width="24"
                height="24"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
              >
                <circle cx="11" cy="11" r="8" />
                <line x1="21" y1="21" x2="16.65" y2="16.65" />
              </svg>
              <input
                type="text"
                className="hero-search-input"
                placeholder="Example: Find a 10 marla house in Peshawar under 3 crore..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
              <div style={{ display: 'flex', gap: '0.5rem' }}>
                <button type="submit" className="btn btn-primary">
                  Search with AI
                </button>
                <Link to="/properties" className="btn btn-secondary">
                  Browse All
                </Link>
              </div>
            </div>
          </form>

          {/* Example Suggestions */}
          <div className="hero-search-suggestions">
            <span className="suggestion-label">Popular searches:</span>
            {SUGGESTIONS.map((item, idx) => (
              <button
                key={idx}
                className="suggestion-chip"
                onClick={() => handleSuggestionClick(item)}
              >
                {item}
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* 2. HOW IT WORKS */}
      <section className="section">
        <div className="container">
          <div className="section-header">
            <span className="badge badge-primary">Simple Process</span>
            <h2>How It Works</h2>
            <p>
              Finding the right property in KPK is simple. You don't need to learn complicated filters.
            </p>
          </div>

          <div className="steps-grid">
            {/* Step 1 */}
            <div className="step-card">
              <span className="step-num">01</span>
              <div className="step-icon-box">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" />
                </svg>
              </div>
              <h3>Tell Us What You Need</h3>
              <p>
                Describe your requirements naturally in English or Urdu. Specify budget, city, size, bedrooms, or amenities.
              </p>
            </div>

            {/* Step 2 */}
            <div className="step-card">
              <span className="step-num">02</span>
              <div className="step-icon-box">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <circle cx="12" cy="12" r="10" />
                  <path d="M12 6v6l4 2" />
                </svg>
              </div>
              <h3>AI Understands & Filters</h3>
              <p>
                Our AI assistant translates your words into precise searches across 3,000+ KPK property records and legal guides.
              </p>
            </div>

            {/* Step 3 */}
            <div className="step-card">
              <span className="step-num">03</span>
              <div className="step-icon-box">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <rect x="3" y="3" width="18" height="18" rx="2" />
                  <path d="M9 12l2 2 4-4" />
                </svg>
              </div>
              <h3>Explore Matching Properties</h3>
              <p>
                Browse matching listings with transparent PKR pricing, verified specs, amenities, and nearby distances.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* 3. POPULAR LOCATIONS */}
      <section className="section section-alt">
        <div className="container">
          <div className="section-header">
            <span className="badge badge-secondary">Regional Coverage</span>
            <h2>Explore Properties Across KPK</h2>
            <p>
              Discover residential and commercial listings in key districts and growth corridors of Khyber Pakhtunkhwa.
            </p>
          </div>

          <div className="locations-grid">
            {POPULAR_LOCATIONS.map((loc, idx) => (
              <Link
                key={idx}
                to={`/properties?city=${encodeURIComponent(loc.city)}`}
                className="location-card"
              >
                <div className="location-info">
                  <span style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--primary)', textTransform: 'uppercase', letterSpacing: '0.5px' }}>
                    {loc.tagline}
                  </span>
                  <h4>{loc.city}</h4>
                  <p>{loc.desc}</p>
                </div>
                <div className="location-arrow">
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <line x1="5" y1="12" x2="19" y2="12" />
                    <polyline points="12 5 19 12 12 19" />
                  </svg>
                </div>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* 4. FEATURED PROPERTIES */}
      <section className="section">
        <div className="container">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', marginBottom: '2.5rem', flexWrap: 'wrap', gap: '1rem' }}>
            <div>
              <span className="badge badge-primary">Recent Listings</span>
              <h2 style={{ marginTop: '0.5rem' }}>Featured KPK Properties</h2>
              <p>Browse our latest property listings across Peshawar, Abbottabad, and Mardan.</p>
            </div>
            <Link to="/properties" className="btn btn-secondary">
              View All Properties &rarr;
            </Link>
          </div>

          <PropertyList
            properties={featuredProperties}
            loading={loading}
            error={error}
          />
        </div>
      </section>

      {/* 5. AI ASSISTANT INTRODUCTION */}
      <section className="section section-alt">
        <div className="container">
          <div className="ai-intro-container">
            <div className="ai-intro-text">
              <span className="badge badge-primary">Smart Search</span>
              <h2>Your AI Property Assistant</h2>
              <p>
                You don't need to know complicated filters or technical terms. Just describe the property you're looking for and the assistant will help find matching properties.
              </p>

              <ul className="ai-features-list">
                <li className="ai-feature-item">
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <polyline points="20 6 9 17 4 12" />
                  </svg>
                  <span><strong>Natural Queries:</strong> Ask in plain English or Roman Urdu.</span>
                </li>
                <li className="ai-feature-item">
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <polyline points="20 6 9 17 4 12" />
                  </svg>
                  <span><strong>Instant Budget Matching:</strong> Filter effortlessly under Lakhs and Crores.</span>
                </li>
                <li className="ai-feature-item">
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <polyline points="20 6 9 17 4 12" />
                  </svg>
                  <span><strong>Property & Verification Guides:</strong> Learn about Fard, Mutation (Inteqal), and Registry procedures.</span>
                </li>
              </ul>

              <Link to="/assistant" className="btn btn-primary btn-lg">
                Open AI Assistant
              </Link>
            </div>

            {/* Visual Chat Preview */}
            <div className="ai-chat-preview">
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1rem', paddingBottom: '0.75rem', borderBottom: '1px solid var(--border-light)' }}>
                <div className="chat-avatar" style={{ width: '32px', height: '32px', fontSize: '0.8rem' }}>AI</div>
                <strong style={{ fontSize: '0.95rem' }}>Assistant Preview</strong>
              </div>
              <div className="preview-bubble preview-user">
                "I need a 10 marla house in Hayatabad Peshawar under 3 crore with parking and gas."
              </div>
              <div className="preview-bubble preview-bot">
                "I found properties matching your requirements in Hayatabad, Peshawar under PKR 3.00 Crore with dedicated parking and Sui gas connection."
              </div>
              <div className="preview-bubble preview-user">
                "What documents should I check before buying a house?"
              </div>
              <div className="preview-bubble preview-bot">
                "Key documents to check include: 1) Fard-e-Malkiat from the revenue office, 2) Non-Encumbrance Certificate, and 3) Approved layout plan from the relevant authority."
              </div>
            </div>
          </div>

          {/* Educational Practice Notice */}
          <div className="disclaimer-banner">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="12" cy="12" r="10" />
              <line x1="12" y1="8" x2="12" y2="12" />
              <line x1="12" y1="16" x2="12.01" y2="16" />
            </svg>
            <span>
              <strong>Practice Portfolio Project:</strong> All property listings and knowledge guides displayed on this platform are synthetic practice datasets for educational evaluation.
            </span>
          </div>
        </div>
      </section>
    </div>
  );
}
