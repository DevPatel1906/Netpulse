// services/apiService.js
import axios from 'axios';

// Create axios instance with base configuration
const api = axios.create({
  baseURL: 'http://localhost:8000/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Unauthorized - redirect to login
      localStorage.removeItem('authToken');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Keyword and Search APIs
export const keywordAPI = {
  // Search for a keyword and fetch mentions
  searchKeyword: async (keyword) => {
    try {
      const response = await api.post('/keywords/search/', { keyword });
      return response.data;
    } catch (error) {
      console.error('Error searching keyword:', error);
      throw error;
    }
  },
};

// Sentiment Analysis APIs
export const sentimentAPI = {
  // Get sentiment analysis data
  getSentimentData: async (keyword = '', timeRange = '24h') => {
    try {
      const response = await api.get('/sentiment/', {
        params: { keyword, time_range: timeRange }
      });
      return response.data;
    } catch (error) {
      console.error('Error fetching sentiment data:', error);
      throw error;
    }
  },
};

// Trend Tracking APIs
export const trendsAPI = {
  // Get trend tracking data
  getTrendsData: async (keyword = '', timeRange = '30d') => {
    try {
      const response = await api.get('/trends/', {
        params: { keyword, time_range: timeRange }
      });
      return response.data;
    } catch (error) {
      console.error('Error fetching trends data:', error);
      throw error;
    }
  },
};

// Dashboard APIs
export const dashboardAPI = {
  // Get overall dashboard statistics
  getDashboardStats: async (keyword = '') => {
    try {
      const response = await api.get('/dashboard/stats/', {
        params: { keyword }
      });
      return response.data;
    } catch (error) {
      console.error('Error fetching dashboard stats:', error);
      throw error;
    }
  },
};

// Alerts APIs
export const alertsAPI = {
  // Get alerts and notifications
  getAlerts: async (keyword = '') => {
    try {
      const response = await api.get('/alerts/', {
        params: { keyword }
      });
      return response.data;
    } catch (error) {
      console.error('Error fetching alerts:', error);
      throw error;
    }
  },
};

// Mentions APIs
export const mentionsAPI = {
  // Get all mentions
  getMentions: async (source = '', keyword = '') => {
    try {
      const response = await api.get('/mentions/', {
        params: { source, keyword }
      });
      return response.data;
    } catch (error) {
      console.error('Error fetching mentions:', error);
      throw error;
    }
  },

  // Get mention source counts
  getSourceCounts: async () => {
    try {
      const response = await api.get('/mentions/source-counts/');
      return response.data;
    } catch (error) {
      console.error('Error fetching source counts:', error);
      throw error;
    }
  },
};

// Health check API
export const healthAPI = {
  checkHealth: async () => {
    try {
      const response = await api.get('/health/');
      return response.data;
    } catch (error) {
      console.error('Health check failed:', error);
      throw error;
    }
  },
};

// Utility function to check if backend is available
export const checkBackendAvailability = async () => {
  try {
    await healthAPI.checkHealth();
    return true;
  } catch (error) {
    console.warn('Backend not available:', error.message);
    return false;
  }
};

// Export the main api instance for custom requests
export default api;
