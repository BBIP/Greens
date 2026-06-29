import { useState, useEffect, useCallback } from 'react';
import { apiUrl } from '../api';
import { AuthContext } from './authStore';

const DEFAULT_USERS = {
  practitioner: {
    email: 'practitioner@greens.com',
    password: 'password123',
    role: 'practitioner',
    company_name: '삼성전자(주)'
  },
  admin: {
    email: 'admin@greens.com',
    password: 'password123',
    role: 'admin',
    company_name: '삼성전자(주)'
  }
};

export function AuthProvider({ children }) {
  const [role, _setRole] = useState(localStorage.getItem('greens_role') || 'practitioner');
  const [token, setToken] = useState(localStorage.getItem('greens_token') || '');
  const [drafts, setDrafts] = useState([]);
  const [loading, setLoading] = useState(false);

  // Helper to get authorization headers
  const getHeaders = useCallback(() => {
    return {
      'Content-Type': 'application/json',
      'Authorization': token ? `Bearer ${token}` : ''
    };
  }, [token]);

  // Fetch drafts from the backend
  const fetchDrafts = useCallback(async () => {
    if (!token) return;
    try {
      const response = await fetch(apiUrl('/api/drafts'), {
        headers: getHeaders()
      });
      if (response.ok) {
        const data = await response.json();
        setDrafts(data);
      }
    } catch (err) {
      console.error('Failed to fetch drafts:', err);
    }
  }, [token, getHeaders]);

  // Authenticate user (registers if not found, then logs in)
  const authenticate = useCallback(async (targetRole) => {
    setLoading(true);
    const credentials = DEFAULT_USERS[targetRole];
    try {
      // 1. Try to login
      let loginRes = await fetch(apiUrl('/api/auth/login'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email: credentials.email,
          password: credentials.password
        })
      });

      // 2. If login fails, register first then login
      if (!loginRes.ok) {
        const registerRes = await fetch(apiUrl('/api/auth/register'), {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(credentials)
        });
        
        if (registerRes.ok) {
          loginRes = await fetch(apiUrl('/api/auth/login'), {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              email: credentials.email,
              password: credentials.password
            })
          });
        }
      }

      if (loginRes.ok) {
        const authData = await loginRes.json();
        setToken(authData.access_token);
        _setRole(targetRole);
        localStorage.setItem('greens_token', authData.access_token);
        localStorage.setItem('greens_role', targetRole);
      }
    } catch (err) {
      console.error('Authentication error:', err);
    } finally {
      setLoading(false);
    }
  }, []);

  // Custom setRole that triggers login flow
  const setRole = async (targetRole) => {
    await authenticate(targetRole);
  };

  // Create a draft (practitioner only)
  const addDraft = async (draftData) => {
    try {
      const response = await fetch(apiUrl('/api/drafts'), {
        method: 'POST',
        headers: getHeaders(),
        body: JSON.stringify({
          product_id: parseInt(draftData.productId || 1),
          quantity: parseInt(draftData.quantity),
          target_co2: parseFloat(draftData.targetCo2),
          total_price: parseInt(draftData.totalPrice)
        })
      });
      if (response.ok) {
        await fetchDrafts();
      } else {
        const errorData = await response.json();
        console.error('Failed to create draft:', errorData.detail);
      }
    } catch (err) {
      console.error('Error creating draft:', err);
    }
  };

  // Approve a draft (admin only)
  const approveDraft = async (id) => {
    try {
      const response = await fetch(apiUrl(`/api/drafts/${id}/approve`), {
        method: 'POST',
        headers: getHeaders()
      });
      if (response.ok) {
        await fetchDrafts();
      }
    } catch (err) {
      console.error('Error approving draft:', err);
    }
  };

  // Reject a draft (admin only)
  const rejectDraft = async (id, reason) => {
    try {
      const response = await fetch(apiUrl(`/api/drafts/${id}/reject`), {
        method: 'POST',
        headers: getHeaders(),
        body: JSON.stringify({ reason: reason || '사유 미입력' })
      });
      if (response.ok) {
        await fetchDrafts();
      }
    } catch (err) {
      console.error('Error rejecting draft:', err);
    }
  };

  // Trigger authentication on startup or token change
  useEffect(() => {
    if (!token) {
      const timer = window.setTimeout(() => {
        authenticate(role);
      }, 0);

      return () => window.clearTimeout(timer);
    }
  }, [role, token, authenticate]);

  // Fetch drafts when token changes
  useEffect(() => {
    if (token) {
      const timer = window.setTimeout(() => {
        fetchDrafts();
      }, 0);

      return () => window.clearTimeout(timer);
    }
  }, [token, fetchDrafts]);

  return (
    <AuthContext.Provider value={{ 
      role, 
      setRole, 
      token, 
      drafts, 
      loading, 
      addDraft, 
      approveDraft, 
      rejectDraft, 
      fetchDrafts, 
      getHeaders 
    }}>
      {children}
    </AuthContext.Provider>
  );
}
