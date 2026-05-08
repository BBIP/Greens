import { useState } from 'react';
import { Link } from 'react-router-dom';
import './ProductList.css';

const MOCK_PRODUCTS = [
  { id: 1, name: '재생 플라스틱 파렛트', company: '(주)에코파이', price: 45000, co2_reduction: 12.5, cert: '환경표지인증' },
  { id: 2, name: '친환경 포장재 세트', company: '그린패키징', price: 12000, co2_reduction: 3.2, cert: 'FSC 인증' },
  { id: 3, name: '생분해성 사무용품 패키지', company: '오피스에코', price: 25000, co2_reduction: 5.0, cert: '환경성적표지' },
  { id: 4, name: '저탄소 단열재', company: '빌드그린', price: 85000, co2_reduction: 45.0, cert: '저탄소제품' },
];

function ProductList() {
  const [filter, setFilter] = useState('all');

  return (
    <div className="product-list-page animate-fade-in container py-12">
      <div className="flex justify-between items-center mb-8">
        <h1 className="section-title">B2B 친환경 제품 카탈로그</h1>
        <div className="filters flex gap-2">
          <select className="filter-select glass-panel" value={filter} onChange={(e) => setFilter(e.target.value)}>
            <option value="all">모든 인증</option>
            <option value="환경표지">환경표지인증</option>
            <option value="저탄소">저탄소제품</option>
          </select>
        </div>
      </div>

      <div className="product-grid">
        {MOCK_PRODUCTS.map(product => (
          <Link to={`/products/${product.id}`} key={product.id} className="product-card glass-panel">
            <div className="product-image-placeholder">
              <span>{product.name}</span>
            </div>
            <div className="product-info">
              <span className="eco-badge mb-2">{product.cert} (AI 검증완료)</span>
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
    </div>
  );
}

export default ProductList;
