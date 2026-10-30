/**
 * src/services/api/client.ts — Centralized Axios API Client
 * ===========================================================
 * Single configured axios instance used by all service modules.
 * 
 * Why a centralized client?
 * - Base URL configured in one place (from environment variable)
 * - Auth headers added automatically via request interceptor
 * - Error handling centralized via response interceptor
 * - Token refresh logic can be added here without touching components
 * 
 * Components should NEVER call axios directly — use service functions instead.
 */

import axios, { AxiosError, type AxiosInstance } from 'axios';

// ---------------------------------------------------------------------------
// Create Axios Instance
// ---------------------------------------------------------------------------
// VITE_API_URL comes from .env.local: VITE_API_URL=http://localhost:8000
// All Vite env vars must be prefixed with VITE_ to be accessible in the browser
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const apiClient: AxiosInstance = axios.create({
  baseURL: `${API_BASE_URL}/api/v1`,
  timeout: 30000,   // 30 second timeout for regular requests
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
  },
});

// ---------------------------------------------------------------------------
// Request Interceptor — Inject JWT Token
// ---------------------------------------------------------------------------
// Every request automatically includes the JWT token from localStorage.
// This means components don't need to manually add auth headers.
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error),
);

// ---------------------------------------------------------------------------
// Response Interceptor — Centralized Error Handling
// ---------------------------------------------------------------------------
// Handles common error cases:
// - 401 Unauthorized: clear token and redirect to login
// - 422 Unprocessable Entity: Pydantic validation errors
// - Network errors
apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    if (error.response?.status === 401) {
      // Token expired or invalid — clear auth state
      localStorage.removeItem('access_token');
      // Redirect to login if not already there
      if (!window.location.pathname.includes('/login')) {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  },
);

export default apiClient;
