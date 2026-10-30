import React, { useState } from 'react';

export default function Contact() {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    subject: '',
    message: '',
  });

  const [submitted, setSubmitted] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!formData.name.trim() || !formData.email.trim() || !formData.message.trim()) {
      setError('Please fill in all required fields (Name, Email, Message).');
      return;
    }

    setError(null);
    setSubmitted(true);
  };

  const handleReset = () => {
    setFormData({ name: '', email: '', subject: '', message: '' });
    setSubmitted(false);
    setError(null);
  };

  return (
    <div className="main-content" style={{ padding: '3rem 0 5rem 0' }}>
      <div className="container" style={{ maxWidth: '900px' }}>
        {/* Header */}
        <div style={{ textAlign: 'center', marginBottom: '3rem' }}>
          <span className="badge badge-primary" style={{ marginBottom: '0.75rem' }}>
            Get in Touch
          </span>
          <h1 style={{ fontSize: '2.5rem', marginBottom: '0.75rem' }}>
            Contact & Feedback
          </h1>
          <p style={{ fontSize: '1.1rem', color: 'var(--text-secondary)', maxWidth: '620px', margin: '0 auto' }}>
            Have questions about the KPK Property Assistant architecture, or feedback on improving the AI search experience? Send us a message.
          </p>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '3fr 2fr', gap: '2.5rem' }}>
          {/* Contact Form */}
          <div
            style={{
              backgroundColor: 'var(--bg-surface)',
              border: '1px solid var(--border-default)',
              borderRadius: 'var(--radius-lg)',
              padding: '2.25rem',
              boxShadow: 'var(--shadow-sm)',
            }}
          >
            {submitted ? (
              <div style={{ textAlign: 'center', padding: '2rem 1rem' }}>
                <div
                  style={{
                    width: '56px',
                    height: '56px',
                    backgroundColor: 'var(--success-light)',
                    color: 'var(--success)',
                    borderRadius: '50%',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    margin: '0 auto 1.25rem auto',
                  }}
                >
                  <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                    <polyline points="20 6 9 17 4 12" />
                  </svg>
                </div>
                <h3 style={{ fontSize: '1.35rem', marginBottom: '0.5rem' }}>Message Received!</h3>
                <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: '1.6', marginBottom: '1.5rem' }}>
                  Thank you, <strong>{formData.name}</strong>! Your feedback has been noted for our educational practice portfolio.
                </p>
                <button className="btn btn-secondary btn-sm" onClick={handleReset}>
                  Send Another Message
                </button>
              </div>
            ) : (
              <form onSubmit={handleSubmit}>
                <h3 style={{ fontSize: '1.25rem', marginBottom: '1.5rem' }}>Send a Message</h3>

                {error && (
                  <div
                    style={{
                      padding: '0.75rem 1rem',
                      backgroundColor: 'var(--error-light)',
                      border: '1px solid var(--error-border)',
                      borderRadius: 'var(--radius-md)',
                      color: 'var(--error)',
                      fontSize: '0.88rem',
                      marginBottom: '1.25rem',
                    }}
                  >
                    {error}
                  </div>
                )}

                <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
                  <div className="filter-group">
                    <label className="filter-label" htmlFor="name">
                      Full Name <span style={{ color: 'var(--primary)' }}>*</span>
                    </label>
                    <input
                      id="name"
                      type="text"
                      className="filter-input"
                      placeholder="e.g. Asad Khan"
                      value={formData.name}
                      onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    />
                  </div>

                  <div className="filter-group">
                    <label className="filter-label" htmlFor="email">
                      Email Address <span style={{ color: 'var(--primary)' }}>*</span>
                    </label>
                    <input
                      id="email"
                      type="email"
                      className="filter-input"
                      placeholder="e.g. asad@example.com"
                      value={formData.email}
                      onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                    />
                  </div>

                  <div className="filter-group">
                    <label className="filter-label" htmlFor="subject">
                      Subject
                    </label>
                    <input
                      id="subject"
                      type="text"
                      className="filter-input"
                      placeholder="e.g. Feedback on Hayatabad property search"
                      value={formData.subject}
                      onChange={(e) => setFormData({ ...formData, subject: e.target.value })}
                    />
                  </div>

                  <div className="filter-group">
                    <label className="filter-label" htmlFor="message">
                      Message <span style={{ color: 'var(--primary)' }}>*</span>
                    </label>
                    <textarea
                      id="message"
                      rows="4"
                      className="filter-input"
                      placeholder="Write your message or inquiry here..."
                      style={{ resize: 'vertical' }}
                      value={formData.message}
                      onChange={(e) => setFormData({ ...formData, message: e.target.value })}
                    />
                  </div>

                  <button type="submit" className="btn btn-primary" style={{ marginTop: '0.5rem' }}>
                    Submit Message
                  </button>
                </div>
              </form>
            )}
          </div>

          {/* Project Details Sidebar */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
            <div
              style={{
                backgroundColor: 'var(--bg-surface)',
                border: '1px solid var(--border-default)',
                borderRadius: 'var(--radius-lg)',
                padding: '1.75rem',
              }}
            >
              <h4 style={{ fontSize: '1.1rem', marginBottom: '0.75rem' }}>Project Information</h4>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: '1.6', marginBottom: '1rem' }}>
                This is a practice-focused AI portfolio project developed with React, FastAPI, LangGraph, FastMCP, and PostgreSQL.
              </p>
              <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                Location: Khyber Pakhtunkhwa, Pakistan
              </div>
            </div>

            <div
              style={{
                backgroundColor: 'var(--bg-secondary)',
                border: '1px solid var(--border-default)',
                borderRadius: 'var(--radius-lg)',
                padding: '1.75rem',
              }}
            >
              <h4 style={{ fontSize: '1.1rem', marginBottom: '0.75rem' }}>Frequently Asked</h4>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', fontSize: '0.88rem', color: 'var(--text-secondary)' }}>
                <div>
                  <strong>Are these listings real?</strong>
                  <div>No, all records are synthetic practice datasets.</div>
                </div>
                <div>
                  <strong>Is the AI chat live?</strong>
                  <div>Yes! Queries are orchestrated live via LangGraph and FastMCP tools.</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
