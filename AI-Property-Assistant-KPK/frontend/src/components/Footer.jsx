import React from 'react';
import { Link } from 'react-router-dom';

export default function Footer() {
  return (
    <footer className="footer">
      <div className="container">
        <div className="footer-grid">
          {/* Brand Info */}
          <div className="footer-brand">
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.75rem' }}>
              <svg width="24" height="24" viewBox="0 0 24 24" fill="#C85A32">
                <path d="M12 3L2 12h3v8h6v-6h2v6h6v-8h3L12 3z" />
              </svg>
              <h3 style={{ margin: 0 }}>KPK Property Assistant</h3>
            </div>
            <p style={{ maxWidth: '340px', color: 'var(--text-secondary)' }}>
              An intelligent, natural-language property discovery assistant and legal guidance system for Khyber Pakhtunkhwa, Pakistan.
            </p>
          </div>

          {/* Quick Links */}
          <div className="footer-col">
            <h4>Quick Links</h4>
            <ul className="footer-links">
              <li><Link to="/">Home</Link></li>
              <li><Link to="/properties">Browse Properties</Link></li>
              <li><Link to="/assistant">AI Property Assistant</Link></li>
              <li><Link to="/about">About the Project</Link></li>
              <li><Link to="/contact">Contact & Feedback</Link></li>
            </ul>
          </div>

          {/* Popular Cities */}
          <div className="footer-col">
            <h4>KPK Locations</h4>
            <ul className="footer-links">
              <li><Link to="/properties?city=Peshawar">Peshawar</Link></li>
              <li><Link to="/properties?city=Mardan">Mardan</Link></li>
              <li><Link to="/properties?city=Abbottabad">Abbottabad</Link></li>
              <li><Link to="/properties?city=Mingora">Mingora (Swat)</Link></li>
              <li><Link to="/properties?city=Nowshera">Nowshera</Link></li>
              <li><Link to="/properties?city=Kohat">Kohat</Link></li>
            </ul>
          </div>

          {/* Assistance Guides */}
          <div className="footer-col">
            <h4>Property Guides</h4>
            <ul className="footer-links">
              <li><Link to="/assistant">Property Verification</Link></li>
              <li><Link to="/assistant">Buying & Token Process</Link></li>
              <li><Link to="/assistant">Registry vs Inteqal</Link></li>
              <li><Link to="/assistant">KPK Marla Conversion</Link></li>
            </ul>
          </div>
        </div>

        {/* Bottom Bar */}
        <div className="footer-bottom">
          <p>
            &copy; {new Date().getFullYear()} KPK Property Assistant. Educational practice & portfolio project.
          </p>
          <p style={{ fontSize: '0.8rem' }}>
            Notice: Contains synthetic sample real estate records for demonstration and practice purposes.
          </p>
        </div>
      </div>
    </footer>
  );
}
