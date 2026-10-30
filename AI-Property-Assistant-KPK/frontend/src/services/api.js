/**
 * Centralized API Service for KPK Property Assistant
 * Communicates with FastAPI backend endpoints.
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '';

/**
 * Helper to execute fetch requests with consistent error handling
 */
async function apiRequest(endpoint, options = {}) {
  const url = `${API_BASE_URL}${endpoint}`;
  const defaultHeaders = {
    'Content-Type': 'application/json',
    Accept: 'application/json',
  };

  const config = {
    ...options,
    headers: {
      ...defaultHeaders,
      ...options.headers,
    },
  };

  try {
    const response = await fetch(url, config);

    if (!response.ok) {
      let errorMessage = `HTTP Error ${response.status}: ${response.statusText}`;
      try {
        const errorData = await response.json();
        if (errorData.detail) {
          errorMessage = typeof errorData.detail === 'string'
            ? errorData.detail
            : JSON.stringify(errorData.detail);
        }
      } catch {
        // Ignore json parse error on error response
      }
      throw new Error(errorMessage);
    }

    return await response.json();
  } catch (err) {
    if (err.name === 'TypeError' && err.message.includes('fetch')) {
      throw new Error('Unable to connect to backend server. Please verify FastAPI is running.');
    }
    throw err;
  }
}

/**
 * Send natural-language query to LangGraph chat assistant (non-streaming)
 * @param {string} message - User's property or knowledge question
 * @returns {Promise<{response: string}>}
 */
export async function sendChatMessage(message) {
  if (!message || !message.trim()) {
    throw new Error('Message cannot be empty.');
  }
  return apiRequest('/api/chat', {
    method: 'POST',
    body: JSON.stringify({ message: message.trim(), stream: false }),
  });
}

/**
 * Stream natural-language response from LangGraph assistant in real-time
 * @param {string} message - User query
 * @param {Object} callbacks - Event callbacks { onStatus, onChunk, onDone, onError }
 * @param {AbortSignal} [signal] - Optional abort signal to cancel stream
 */
export async function sendStreamingChatMessage(message, { onStatus, onChunk, onDone, onError } = {}, signal = null) {
  if (!message || !message.trim()) {
    throw new Error('Message cannot be empty.');
  }

  const url = `${API_BASE_URL}/api/chat`;
  try {
    const response = await fetch(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Accept: 'text/event-stream',
      },
      body: JSON.stringify({ message: message.trim(), stream: true }),
      signal,
    });

    if (!response.ok) {
      let errorMessage = `HTTP Error ${response.status}: ${response.statusText}`;
      try {
        const errorData = await response.json();
        if (errorData.detail) {
          errorMessage = typeof errorData.detail === 'string'
            ? errorData.detail
            : JSON.stringify(errorData.detail);
        }
      } catch {}
      throw new Error(errorMessage);
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder('utf-8');
    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      buffer = lines.pop() || '';

      for (const line of lines) {
        const trimmed = line.trim();
        if (trimmed.startsWith('data:')) {
          const jsonStr = trimmed.slice(5).trim();
          if (jsonStr) {
            try {
              const event = JSON.parse(jsonStr);
              if (event.type === 'status' && onStatus) {
                onStatus(event.status);
              } else if (event.type === 'chunk' && onChunk) {
                onChunk(event.text);
              } else if (event.type === 'done' && onDone) {
                onDone(event);
              } else if (event.type === 'error' && onError) {
                onError(new Error(event.message || 'Stream error'));
              }
            } catch (parseErr) {
              console.warn('Failed to parse SSE event:', jsonStr, parseErr);
            }
          }
        }
      }
    }

    // Process any trailing buffer
    if (buffer.trim().startsWith('data:')) {
      const jsonStr = buffer.trim().slice(5).trim();
      if (jsonStr) {
        try {
          const event = JSON.parse(jsonStr);
          if (event.type === 'done' && onDone) {
            onDone(event);
          }
        } catch {}
      }
    }
  } catch (err) {
    if (err.name === 'AbortError') {
      return;
    }
    if (onError) {
      onError(err);
    } else {
      throw err;
    }
  }
}

/**
 * Retrieve filtered properties from database
 * @param {Object} filters - Search parameters (city, property_type, purpose, etc.)
 * @returns {Promise<Array>} List of property objects
 */
export async function getProperties(filters = {}) {
  const queryParams = new URLSearchParams();

  Object.entries(filters).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      queryParams.append(key, value);
    }
  });

  const queryString = queryParams.toString();
  const endpoint = `/api/properties${queryString ? `?${queryString}` : ''}`;
  return apiRequest(endpoint);
}

/**
 * Retrieve full details for a single property by ID
 * @param {string} propertyId - Unique property identifier (e.g. KPK-PROP-00001 or numeric id)
 * @returns {Promise<Object>} Property detail object
 */
export async function getPropertyById(propertyId) {
  if (!propertyId) {
    throw new Error('Property ID is required.');
  }
  return apiRequest(`/api/properties/${encodeURIComponent(propertyId)}`);
}

/**
 * Retrieve property listings in a specific city
 * @param {string} city - KPK city name (e.g. Peshawar, Abbottabad)
 * @param {number} limit - Maximum listings to return
 * @returns {Promise<Array>} List of properties
 */
export async function getPropertiesByCity(city, limit = 20) {
  return apiRequest(`/api/properties/city/${encodeURIComponent(city)}?limit=${limit}`);
}

/**
 * Retrieve property listings in a specific locality
 * @param {string} locality - Neighborhood/Locality name (e.g. Hayatabad)
 * @param {number} limit - Maximum listings to return
 * @returns {Promise<Array>} List of properties
 */
export async function getPropertiesByLocality(locality, limit = 20) {
  return apiRequest(`/api/properties/locality/${encodeURIComponent(locality)}?limit=${limit}`);
}

/**
 * Check backend health status
 * @returns {Promise<{status: string, message: string}>}
 */
export async function checkBackendHealth() {
  return apiRequest('/api/health');
}
