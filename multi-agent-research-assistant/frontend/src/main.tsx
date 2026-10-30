/**
 * src/main.tsx — React Application Entry Point
 * ==============================================
 * Bootstraps the React app with BrowserRouter for client-side routing.
 * 
 * StrictMode:
 * - Enables additional development-only checks
 * - Components render twice in dev to detect side effects
 * - Does NOT affect production builds
 */

import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import './index.css';
import App from './App.tsx';

const rootElement = document.getElementById('root');
if (!rootElement) throw new Error('Root element not found — check index.html');

createRoot(rootElement).render(
  <StrictMode>
    {/* BrowserRouter enables React Router's useNavigate, useParams, etc. */}
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </StrictMode>,
);
