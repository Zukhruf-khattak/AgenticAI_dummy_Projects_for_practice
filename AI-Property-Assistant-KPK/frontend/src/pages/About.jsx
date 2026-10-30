import React from 'react';
import { Link } from 'react-router-dom';

export default function About() {
  return (
    <div className="main-content" style={{ padding: '3rem 0 5rem 0' }}>
      <div className="container" style={{ maxWidth: '900px' }}>
        {/* Page Header */}
        <div style={{ textAlign: 'center', marginBottom: '3.5rem' }}>
          <span className="badge badge-primary" style={{ marginBottom: '0.75rem' }}>
            Project Overview
          </span>
          <h1 style={{ fontSize: '2.6rem', marginBottom: '1rem' }}>
            About KPK Property Assistant
          </h1>
          <p style={{ fontSize: '1.15rem', color: 'var(--text-secondary)', lineHeight: '1.6' }}>
            An intelligent, agentic real estate assistant designed to help everyday buyers and investors explore properties and understand legal verification procedures across Khyber Pakhtunkhwa, Pakistan.
          </p>
        </div>

        {/* 1. About the Project */}
        <div
          style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-default)',
            borderRadius: 'var(--radius-lg)',
            padding: '2.25rem',
            marginBottom: '2rem',
            boxShadow: 'var(--shadow-sm)',
          }}
        >
          <h2 style={{ fontSize: '1.6rem', marginBottom: '1rem', color: 'var(--text-primary)' }}>
            1. Why We Built This
          </h2>
          <p style={{ color: 'var(--text-secondary)', lineHeight: '1.7', marginBottom: '1rem' }}>
            Searching for real estate in Khyber Pakhtunkhwa often involves navigating opaque listing portals, complex filter menus, regional land terminologies (such as Marla, Kanal, Fard, and Inteqal), and fragmented legal procedures.
          </p>
          <p style={{ color: 'var(--text-secondary)', lineHeight: '1.7' }}>
            The <strong>KPK Property Assistant</strong> bridges this gap by combining <strong>conversational AI</strong> with <strong>structured database search</strong> and a dedicated <strong>RAG knowledge base</strong>. Users can simply describe their dream home or ask due-diligence questions in plain English or Roman Urdu, receiving instant, factual answers.
          </p>
        </div>

        {/* 2. What the Assistant Can Do */}
        <div
          style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-default)',
            borderRadius: 'var(--radius-lg)',
            padding: '2.25rem',
            marginBottom: '2rem',
            boxShadow: 'var(--shadow-sm)',
          }}
        >
          <h2 style={{ fontSize: '1.6rem', marginBottom: '1.25rem' }}>
            2. Core Capabilities
          </h2>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
            <div style={{ padding: '1.25rem', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-md)' }}>
              <h4 style={{ color: 'var(--primary)', marginBottom: '0.4rem' }}>Conversational Property Search</h4>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
                Understands natural requirements like <em>"10 marla house in Hayatabad under 3 crore with gas"</em> and retrieves matching database listings.
              </p>
            </div>

            <div style={{ padding: '1.25rem', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-md)' }}>
              <h4 style={{ color: 'var(--secondary)', marginBottom: '0.4rem' }}>Legal & Due Diligence RAG</h4>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
                Answers questions regarding Title Deeds, Patwarkhana Fard verification, Mutation (Inteqal), and authority NOCs (PDA, TMA).
              </p>
            </div>

            <div style={{ padding: '1.25rem', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-md)' }}>
              <h4 style={{ color: 'var(--primary)', marginBottom: '0.4rem' }}>Price & Unit Conversions</h4>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
                Seamlessly parses Lakhs, Crores, Marla, and Kanal measurements specific to Pakistani standards.
              </p>
            </div>

            <div style={{ padding: '1.25rem', backgroundColor: 'var(--bg-secondary)', borderRadius: 'var(--radius-md)' }}>
              <h4 style={{ color: 'var(--secondary)', marginBottom: '0.4rem' }}>Multi-Criteria Filtering</h4>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
                Filters by dedicated parking, utility availability (gas, electricity, water, solar), road width, and proximity to schools/hospitals.
              </p>
            </div>
          </div>
        </div>

        {/* 3. Technology Architecture Overview */}
        <div
          style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-default)',
            borderRadius: 'var(--radius-lg)',
            padding: '2.25rem',
            marginBottom: '2rem',
            boxShadow: 'var(--shadow-sm)',
          }}
        >
          <h2 style={{ fontSize: '1.6rem', marginBottom: '1rem' }}>
            3. Technology Architecture
          </h2>
          <p style={{ color: 'var(--text-secondary)', lineHeight: '1.7', marginBottom: '1.25rem' }}>
            The system is built on a modern, decoupled agentic architecture:
          </p>
          <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '0.75rem', color: 'var(--text-secondary)' }}>
            <li>• <strong>React 18 & Vite:</strong> Responsive, accessible, light-themed frontend with client-side routing.</li>
            <li>• <strong>FastAPI Backend:</strong> High-performance Python REST API exposing chat and property query endpoints.</li>
            <li>• <strong>LangGraph Orchestration:</strong> State-machine workflow coordinator routing queries between property tools and RAG knowledge base.</li>
            <li>• <strong>FastMCP Server:</strong> Model Context Protocol tools connecting agent reasoning to the PostgreSQL database.</li>
            <li>• <strong>Chroma Vector Database:</strong> Semantic vector search for property verification and legal guidelines.</li>
            <li>• <strong>Google Gemini:</strong> LLM reasoning engine for intent parsing and natural language response synthesis.</li>
          </ul>
        </div>

        {/* 4. Important Synthetic Data Notice */}
        <div
          style={{
            backgroundColor: 'var(--bg-highlight)',
            border: '1.5px solid var(--primary-border)',
            borderRadius: 'var(--radius-lg)',
            padding: '2rem',
            marginBottom: '2.5rem',
          }}
        >
          <h3 style={{ color: 'var(--primary)', marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="12" cy="12" r="10" />
              <line x1="12" y1="8" x2="12" y2="12" />
              <line x1="12" y1="16" x2="12.01" y2="16" />
            </svg>
            Important Practice Data Notice
          </h3>
          <p style={{ color: 'var(--text-secondary)', lineHeight: '1.7', marginBottom: '0.75rem' }}>
            This application is an educational portfolio and practice project. All 3,000 property listings and prices in this system are synthetically generated records designed to simulate real-world KPK property distributions.
          </p>
          <p style={{ color: 'var(--text-secondary)', lineHeight: '1.7' }}>
            This project is not affiliated with the Government of Khyber Pakhtunkhwa, Peshawar Development Authority (PDA), or any commercial real estate brokerage.
          </p>
        </div>

        {/* Call to Action */}
        <div style={{ textAlign: 'center' }}>
          <Link to="/properties" className="btn btn-primary btn-lg" style={{ marginRight: '1rem' }}>
            Browse Properties
          </Link>
          <Link to="/assistant" className="btn btn-secondary btn-lg">
            Try AI Assistant
          </Link>
        </div>
      </div>
    </div>
  );
}
