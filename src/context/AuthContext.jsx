import { createContext, useState, useContext } from 'react';

const AuthContext = createContext();

export function AuthProvider({ children }) {
  // 'practitioner' (실무자) or 'admin' (관리자)
  const [role, setRole] = useState('practitioner');
  
  // Mock drafts (기안) state
  const [drafts, setDrafts] = useState([
    {
      id: 'DRAFT-2026-001',
      date: '2026-05-09',
      productName: '재생 플라스틱 파렛트 (B2B용)',
      quantity: 100,
      targetCo2: 1250,
      totalPrice: 4500000,
      status: 'pending' // pending, approved, rejected
    }
  ]);

  const addDraft = (draft) => {
    setDrafts(prev => [{ ...draft, id: `DRAFT-${Date.now()}` }, ...prev]);
  };

  const approveDraft = (id) => {
    setDrafts(prev => prev.map(d => d.id === id ? { ...d, status: 'approved' } : d));
  };

  const rejectDraft = (id) => {
    setDrafts(prev => prev.map(d => d.id === id ? { ...d, status: 'rejected' } : d));
  };

  return (
    <AuthContext.Provider value={{ role, setRole, drafts, addDraft, approveDraft, rejectDraft }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
