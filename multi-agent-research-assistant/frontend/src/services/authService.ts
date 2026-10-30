/**
 * src/services/authService.ts — Authentication API Service
 */

import type { User, TokenResponse, LoginRequest, RegisterRequest } from '../types';
import apiClient from './api/client';

const authService = {
  /**
   * Register a new user account.
   */
  async register(data: RegisterRequest): Promise<User> {
    const response = await apiClient.post<User>('/auth/register', data);
    return response.data;
  },

  /**
   * Login and store the JWT token.
   * Uses FormData because FastAPI's OAuth2PasswordRequestForm expects form data.
   */
  async login(data: LoginRequest): Promise<TokenResponse> {
    const formData = new URLSearchParams();
    formData.append('username', data.username);
    formData.append('password', data.password);

    const response = await apiClient.post<TokenResponse>('/auth/login', formData, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    });

    // Store token in localStorage
    localStorage.setItem('access_token', response.data.access_token);
    return response.data;
  },

  /**
   * Get the current authenticated user's profile.
   */
  async getMe(): Promise<User> {
    const response = await apiClient.get<User>('/auth/me');
    return response.data;
  },

  /**
   * Log out — remove stored token.
   */
  logout(): void {
    localStorage.removeItem('access_token');
  },

  /**
   * Check if the user has a stored token (does not validate expiry).
   */
  isAuthenticated(): boolean {
    return !!localStorage.getItem('access_token');
  },
};

export default authService;
