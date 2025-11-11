// Configuration file for frontend
// This file contains environment-specific settings
// For production, update these values accordingly

const CONFIG = {
  // Flask API base URL
  API_BASE_URL: 'http://127.0.0.1:5000',
  
  // API endpoints
  API_ENDPOINTS: {
    RANDOM_VIDEO: '/api/videos/random',
    HEALTH: '/api/health'
  }
};

// Helper function to get full API URL
CONFIG.getApiUrl = function(endpoint) {
  return this.API_BASE_URL + endpoint;
};

