import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import Home from './pages/Home';
import ProductList from './pages/ProductList';
import ProductDetail from './pages/ProductDetail';
import Checkout from './pages/Checkout';
import Dashboard from './pages/Dashboard';
import PractitionerDashboard from './pages/PractitionerDashboard';
import Receipt from './pages/Receipt';
import { AuthProvider } from './context/AuthContext';
import { useAuth } from './context/useAuth';

function RoleBasedDashboard() {
  const { role } = useAuth();
  return role === 'admin' ? <Dashboard /> : <PractitionerDashboard />;
}

function App() {
  return (
    <AuthProvider>
      <Router>
        <div className="app">
          <Navbar />
          <main style={{ minHeight: 'calc(100vh - 64px)' }}>
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/products" element={<ProductList />} />
              <Route path="/products/:id" element={<ProductDetail />} />
              <Route path="/checkout" element={<Checkout />} />
              <Route path="/dashboard" element={<RoleBasedDashboard />} />
              <Route path="/receipt/:id" element={<Receipt />} />
            </Routes>
          </main>
        </div>
      </Router>
    </AuthProvider>
  );
}

export default App;
