import React, { useState } from 'react';
import { NavLink, Link, useNavigate } from 'react-router-dom';

export default function Navbar() {
  const [mobileOpen, setMobileOpen] = useState(false);
  const navigate = useNavigate();

  const handleStartSearching = () => {
    navigate('/properties');
    setMobileOpen(false);
  };

  return (
    <header className="navbar">
      <div className="container navbar-container">
        {/* Brand Logo */}
        <Link to="/" className="brand-logo" onClick={() => setMobileOpen(false)}>
          <svg width="28" height="28" viewBox="0 0 24 24" fill="currentColor">
            <path d="M12 3L2 12h3v8h6v-6h2v6h6v-8h3L12 3z" />
          </svg>
          <span>KPK Property Assistant</span>
          <span className="brand-badge">AI</span>
        </Link>

        {/* Desktop Navigation Links */}
        <nav>
          <ul className="nav-links">
            <li>
              <NavLink to="/" className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')} end>
                Home
              </NavLink>
            </li>
            <li>
              <NavLink to="/properties" className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}>
                Properties
              </NavLink>
            </li>
            <li>
              <NavLink to="/assistant" className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}>
                AI Assistant
              </NavLink>
            </li>
            <li>
              <NavLink to="/about" className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}>
                About
              </NavLink>
            </li>
            <li>
              <NavLink to="/contact" className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}>
                Contact
              </NavLink>
            </li>
          </ul>
        </nav>

        {/* Primary CTA */}
        <div className="nav-actions">
          <button className="btn btn-primary btn-sm" onClick={handleStartSearching}>
            Start Searching
          </button>
        </div>

        {/* Mobile Toggle Button */}
        <button
          className="nav-toggle"
          onClick={() => setMobileOpen(!mobileOpen)}
          aria-label="Toggle navigation"
        >
          {mobileOpen ? (
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <line x1="18" y1="6" x2="6" y2="18"></line>
              <line x1="6" y1="6" x2="18" y2="18"></line>
            </svg>
          ) : (
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <line x1="3" y1="12" x2="21" y2="12"></line>
              <line x1="3" y1="6" x2="21" y2="6"></line>
              <line x1="3" y1="18" x2="21" y2="18"></line>
            </svg>
          )}
        </button>
      </div>

      {/* Mobile Drawer */}
      <div className={`mobile-nav ${mobileOpen ? 'open' : ''}`}>
        <NavLink
          to="/"
          className={({ isActive }) => (isActive ? 'mobile-nav-link active' : 'mobile-nav-link')}
          onClick={() => setMobileOpen(false)}
          end
        >
          Home
        </NavLink>
        <NavLink
          to="/properties"
          className={({ isActive }) => (isActive ? 'mobile-nav-link active' : 'mobile-nav-link')}
          onClick={() => setMobileOpen(false)}
        >
          Properties
        </NavLink>
        <NavLink
          to="/assistant"
          className={({ isActive }) => (isActive ? 'mobile-nav-link active' : 'mobile-nav-link')}
          onClick={() => setMobileOpen(false)}
        >
          AI Assistant
        </NavLink>
        <NavLink
          to="/about"
          className={({ isActive }) => (isActive ? 'mobile-nav-link active' : 'mobile-nav-link')}
          onClick={() => setMobileOpen(false)}
        >
          About
        </NavLink>
        <NavLink
          to="/contact"
          className={({ isActive }) => (isActive ? 'mobile-nav-link active' : 'mobile-nav-link')}
          onClick={() => setMobileOpen(false)}
        >
          Contact
        </NavLink>
        <div className="mobile-nav-actions">
          <button className="btn btn-primary" style={{ width: '100%' }} onClick={handleStartSearching}>
            Start Searching
          </button>
        </div>
      </div>
    </header>
  );
}
