/**
 * src/services/researchService.ts — Research Session API Service
 * ===============================================================
 * All API calls related to research sessions.
 * 
 * Components import from here — never from axios/client directly.
 * This separates UI logic from API call logic.
 */

import type {
  ResearchCreateRequest,
  ResearchSession,
  ResearchListResponse,
  AgentEvent,
} from '../types';
import apiClient from './api/client';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const researchService = {
  /**
   * Start a new research session.
   * Returns immediately with a session ID — research runs asynchronously.
   */
  async create(request: ResearchCreateRequest): Promise<ResearchSession> {
    const response = await apiClient.post<ResearchSession>('/research', request);
    return response.data;
  },

  /**
   * Get all research sessions for the current user.
   */
  async list(): Promise<ResearchListResponse> {
    const response = await apiClient.get<ResearchListResponse>('/research');
    return response.data;
  },

  /**
   * Get details of a specific research session.
   */
  async get(id: string): Promise<ResearchSession> {
    const response = await apiClient.get<ResearchSession>(`/research/${id}`);
    return response.data;
  },

  /**
   * Get the current status and progress of a research session.
   * Use this for polling-based updates.
   */
  async getStatus(id: string): Promise<ResearchSession> {
    const response = await apiClient.get<ResearchSession>(`/research/${id}/status`);
    return response.data;
  },

  /**
   * Delete a research session.
   */
  async delete(id: string): Promise<void> {
    await apiClient.delete(`/research/${id}`);
  },

  /**
   * Open a Server-Sent Events connection to stream real-time agent events.
   * 
   * SSE is the recommended approach for one-directional real-time updates
   * (server → client). The browser's EventSource API handles reconnection
   * automatically.
   * 
   * Usage:
   *   const { eventSource, close } = researchService.streamEvents(id, (event) => {
   *     console.log(event.agent, event.message);
   *   });
   *   // When done:
   *   close();
   * 
   * Why raw EventSource instead of axios?
   * Axios doesn't support SSE. EventSource is the native browser API for SSE.
   */
  streamEvents(
    id: string,
    onEvent: (event: AgentEvent) => void,
    onError?: (error: Event) => void,
    onComplete?: () => void,
  ): { eventSource: EventSource; close: () => void } {
    const token = localStorage.getItem('access_token');
    // Include auth token as query param (EventSource doesn't support headers)
    const url = `${API_BASE_URL}/api/v1/research/${id}/stream${token ? `?token=${token}` : ''}`;
    
    const eventSource = new EventSource(url);

    eventSource.onmessage = (event: MessageEvent) => {
      try {
        const data: AgentEvent = JSON.parse(event.data);
        onEvent(data);
        
        // Close connection when research completes
        if (data.status === 'completed' || data.status === 'demo_complete') {
          eventSource.close();
          onComplete?.();
        }
      } catch (err) {
        console.error('Failed to parse SSE event:', err);
      }
    };

    eventSource.onerror = (error: Event) => {
      console.error('SSE connection error:', error);
      eventSource.close();
      onError?.(error);
    };

    return {
      eventSource,
      close: () => eventSource.close(),
    };
  },
};

export default researchService;
