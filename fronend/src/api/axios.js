/**
 * Axios instance configured for the Tourist Social API.
 * The Vite dev proxy forwards /api/* to Django at :8000.
 */

import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: true,
});

// Add CSRF token from cookie for Django session auth
api.interceptors.request.use((config) => {
  const csrfMatch = document.cookie.match(/csrftoken=([^;]+)/);
  if (csrfMatch) {
    config.headers['X-CSRFToken'] = csrfMatch[1];
  }
  return config;
});

export default api;
