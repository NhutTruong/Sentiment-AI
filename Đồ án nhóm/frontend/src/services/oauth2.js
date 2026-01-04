/**
 * OAuth2 Service
 * Handles OAuth2 authentication flows
 */
import axios from 'axios';

const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

/**
 * Initiate OAuth2 login flow
 * @param {string} provider - 'google', 'github', or 'facebook'
 */
export const oauth2Login = async (provider) => {
  try {
    const response = await axios.get(`${BASE}/auth/oauth2/${provider}/authorize`);
    
    if (response.data.authorize_url) {
      // Redirect to OAuth2 provider
      window.location.href = response.data.authorize_url;
    } else {
      throw new Error('No authorization URL received');
    }
  } catch (error) {
    console.error('OAuth2 login error:', error);
    throw error;
  }
};

/**
 * Get list of available OAuth2 providers
 */
export const getOAuth2Providers = async () => {
  try {
    const response = await axios.get(`${BASE}/auth/oauth2/providers`);
    return response.data.providers || [];
  } catch (error) {
    console.error('Failed to get OAuth2 providers:', error);
    return [];
  }
};

/**
 * Handle OAuth2 callback (called by frontend after redirect)
 * @param {string} provider - OAuth2 provider
 * @param {string} code - Authorization code
 * @param {string} state - State token
 */
export const handleOAuth2Callback = async (provider, code, state) => {
  try {
    // Backend will handle the callback and redirect
    // This is just a helper for frontend
    const response = await axios.post(
      `${BASE}/auth/oauth2/${provider}/callback`,
      null,
      {
        params: { code, state }
      }
    );
    
    return response.data;
  } catch (error) {
    console.error('OAuth2 callback error:', error);
    throw error;
  }
};

