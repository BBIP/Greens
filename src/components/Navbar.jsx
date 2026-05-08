import { Link } from 'react-router-dom';
import './Navbar.css';

function Navbar() {
  return (
    <header className="navbar glass-panel">
      <div className="container flex items-center justify-between">
        <Link to="/" className="brand">
          <span className="brand-icon">🌱</span>
          <span className="brand-text">Greens</span>
        </Link>
        <nav className="nav-links flex items-center gap-6">
          <Link to="/products" className="nav-link">제품 카탈로그</Link>
          <Link to="/dashboard" className="nav-link">기업 대시보드</Link>
          <div className="auth-buttons flex gap-4">
            <Link to="/checkout" className="btn btn-primary" style={{ padding: '0.5rem 1rem', fontSize: '0.875rem' }}>장바구니 (0)</Link>
          </div>
        </nav>
      </div>
    </header>
  );
}

export default Navbar;
