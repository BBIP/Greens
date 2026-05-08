import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Navbar.css';

function Navbar() {
  const { role, setRole } = useAuth();

  return (
    <header className="navbar glass-panel">
      <div className="container flex items-center justify-between">
        <Link to="/" className="brand">
          <span className="brand-icon">🌱</span>
          <span className="brand-text">Greens</span>
        </Link>
        <nav className="nav-links flex items-center gap-6">
          <Link to="/products" className="nav-link">제품 카탈로그</Link>
          <Link to="/dashboard" className="nav-link">
            {role === 'admin' ? '관리자 대시보드' : '내 기안함'}
          </Link>
          <div className="auth-buttons flex gap-4 items-center">
            <select 
              value={role} 
              onChange={(e) => setRole(e.target.value)}
              style={{ padding: '0.3rem', borderRadius: '4px', border: '1px solid #ddd', fontSize: '0.85rem' }}
            >
              <option value="practitioner">👨‍💼 실무자 모드</option>
              <option value="admin">👑 관리자 모드</option>
            </select>
          </div>
        </nav>
      </div>
    </header>
  );
}

export default Navbar;
