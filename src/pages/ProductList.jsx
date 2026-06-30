import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { apiUrl } from '../api';
import './ProductList.css';

function ProductList() {
  const [products, setProducts] = useState([]);
  const [filter, setFilter] = useState('all');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const path = filter === 'all' ? '/api/products' : `/api/products?cert=${encodeURIComponent(filter)}`;
    fetch(apiUrl(path))
      .then(res => res.json())
      .then(data => {
        setProducts(data);
        setLoading(false);
      })
      .catch(err => {
        console.error('Error fetching products:', err);
        setLoading(false);
      });
  }, [filter]);

  return (
    <div className="product-list-page animate-fade-in container py-12">
      <div className="flex justify-between items-center mb-8">
        <h1 className="section-title">B2B 친환경 제품 카탈로그</h1>
        <div className="filters flex gap-2">
          <select
            className="filter-select glass-panel"
            value={filter}
            onChange={(e) => {
              setLoading(true);
              setFilter(e.target.value);
            }}
          >
            <option value="all">모든 인증</option>
            <option value="환경표지">환경표지인증</option>
            <option value="저탄소">저탄소제품</option>
            <option value="FSC">FSC 인증</option>
            <option value="환경성적">환경성적표지</option>
          </select>
        </div>
      </div>

      {loading ? (
        <div className="text-center py-12 text-muted">제품 목록을 불러오는 중입니다...</div>
      ) : products.length === 0 ? (
        <div className="text-center py-12 text-muted">등록된 친환경 제품이 없습니다.</div>
      ) : (
        <div className="product-grid">
          {products.map(product => (
            <Link to={`/products/${product.id}`} key={product.id} className="product-card glass-panel">
              <div className="product-image-placeholder">
                <span>{product.name}</span>
              </div>
              <div className="product-info">
                <span className="eco-badge mb-2">
                  {product.cert} {product.verified && "(AI 검증완료)"}
                </span>
                <h3 className="product-name">{product.name}</h3>
                <p className="product-company text-muted">{product.company}</p>
                <div className="product-meta mt-4 flex justify-between items-center">
                  <span className="product-price">{product.price.toLocaleString()}원</span>
                  <span className="co2-tag text-success">-{product.co2_reduction}kg CO₂</span>
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}

export default ProductList;
