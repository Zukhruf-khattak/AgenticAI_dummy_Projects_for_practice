import React from 'react';
import { useSearchParams } from 'react-router-dom';
import ChatBox from '../components/ChatBox';

export default function Assistant() {
  const [searchParams] = useSearchParams();
  const initialQuery = searchParams.get('q') || '';

  return (
    <div className="main-content" style={{ padding: '2.5rem 0 4.5rem 0' }}>
      <div className="container">
        {/* Header */}
        <div style={{ textAlign: 'center', maxWidth: '700px', margin: '0 auto 2.5rem auto' }}>
          <span className="badge badge-primary" style={{ marginBottom: '0.5rem' }}>
            Conversational Agent
          </span>
          <h1 style={{ fontSize: '2.4rem', marginBottom: '0.75rem' }}>
            AI Property Assistant
          </h1>
          <p style={{ fontSize: '1.05rem', color: 'var(--text-secondary)' }}>
            Describe what you're looking for in plain English or Urdu. Our assistant searches property listings and answers questions about buying, documents, and verification across KPK.
          </p>
        </div>

        {/* Chat Workspace */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: '2rem', maxWidth: '900px', margin: '0 auto' }}>
          <ChatBox initialPrompt={initialQuery} />

          {/* Assistant Tips & Guide Card */}
          <div
            style={{
              backgroundColor: 'var(--bg-surface)',
              border: '1px solid var(--border-default)',
              borderRadius: 'var(--radius-lg)',
              padding: '1.75rem',
              display: 'grid',
              gridTemplateColumns: '1fr 1fr',
              gap: '2rem',
            }}
          >
            <div>
              <h4 style={{ fontSize: '1rem', color: 'var(--primary)', marginBottom: '0.5rem' }}>
                🏠 Property Search Examples
              </h4>
              <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '0.4rem', fontSize: '0.88rem', color: 'var(--text-secondary)' }}>
                <li>• "10 marla house in Hayatabad under 3 crore"</li>
                <li>• "Commercial shop in Mardan with parking"</li>
                <li>• "5 marla plot in Abbottabad near main road"</li>
                <li>• "2 bedroom flat in Peshawar for rent"</li>
              </ul>
            </div>

            <div>
              <h4 style={{ fontSize: '1rem', color: 'var(--secondary)', marginBottom: '0.5rem' }}>
                📖 Property Guides & Verification Topics
              </h4>
              <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '0.4rem', fontSize: '0.88rem', color: 'var(--text-secondary)' }}>
                <li>• "What documents are required to buy a house in KPK?"</li>
                <li>• "How to verify Fard-e-Malkiat in Patwarkhana?"</li>
                <li>• "What is the difference between Registry and Mutation?"</li>
                <li>• "How many square feet are in 1 Marla in KPK?"</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
