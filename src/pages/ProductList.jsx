import { useState, useEffect, useRef } from 'react';
import { createPortal } from 'react-dom';
import { Link } from 'react-router-dom';
import { apiUrl } from '../api';
import { useAuth } from '../context/useAuth';
import './ProductList.css';

function ProductList() {
  const [products, setProducts] = useState([]);
  const [filter, setFilter] = useState('all');
  const [loading, setLoading] = useState(true);
  const { role } = useAuth();
  const fileInputRef = useRef(null);
  const [uploading, setUploading] = useState(false);
  const [validationResult, setValidationResult] = useState(null);

  const handleUploadClick = () => {
    fileInputRef.current?.click();
  };

  const handleFileChange = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    
    setUploading(true);
    const formData = new FormData();
    formData.append('file', file);
    
    try {
      const res = await fetch(apiUrl('/api/products/upload-pdf'), {
        method: 'POST',
        body: formData,
      });
      
      if (res.ok) {
        const data = await res.json();
        setValidationResult(data);
      } else {
        const data = await res.json().catch(() => ({}));
        alert(`업로드 실패: ${data.detail || '알 수 없는 오류'}`);
      }
    } catch (err) {
      console.error('Upload error:', err);
      alert('업로드 중 오류가 발생했습니다.');
    } finally {
      setUploading(false);
      e.target.value = null;
    }
  };

  const closeValidationModal = () => setValidationResult(null);

  const renderVerdictBadge = (verdict) => {
    const isNormal = verdict === '정상';
    const colorClass = isNormal ? 'verdict-normal' : 'verdict-warning';
    return (
      <div className={`verdict-badge ${colorClass}`}>
        {isNormal ? '✅' : '⚠️'} {verdict}
      </div>
    );
  };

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
        <div className="flex items-center gap-4">
          {role === 'admin' && (
            <>
              <button 
                onClick={handleUploadClick}
                disabled={uploading}
                className="btn btn-primary glass-panel flex items-center gap-2"
                style={{ cursor: 'pointer' }}
              >
                <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                  <polyline points="17 8 12 3 7 8"></polyline>
                  <line x1="12" y1="3" x2="12" y2="15"></line>
                </svg>
                {uploading ? '업로드 중...' : 'PDF 업로드'}
              </button>
              <input 
                type="file" 
                ref={fileInputRef} 
                onChange={handleFileChange} 
                accept="application/pdf" 
                style={{ display: 'none' }} 
              />
            </>
          )}
          <h1 className="section-title mb-0" style={{ margin: 0 }}>B2B 친환경 제품 카탈로그</h1>
        </div>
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

      {/* PDF 검증 결과 모달 */}
      {validationResult && createPortal(
        <div className="modal-overlay">
          <div className="modal-content">
            <button 
              onClick={closeValidationModal}
              className="modal-close-btn"
            >
              <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
            </button>
            
            <h2 className="modal-title">
              📄 인증서 검증 리포트
            </h2>
            
            <div className="modal-verdict-box">
              <div className="modal-verdict-text">
                <p>최종 판정 결과</p>
                <p>{validationResult.validation?.reasons?.[0]}</p>
              </div>
              {renderVerdictBadge(validationResult.validation?.result)}
            </div>

            <h3 className="modal-table-title">추출 및 대조 결과 (6개 필드)</h3>
            <div style={{ overflowX: 'auto' }}>
              <table className="modal-table">
                <thead>
                  <tr>
                    <th>필드명</th>
                    <th>PDF 추출값</th>
                    <th>인증 DB (기준값)</th>
                    <th className="text-center">일치여부</th>
                  </tr>
                </thead>
                <tbody>
                  {[
                    { key: 'cert_number', label: '인증번호' },
                    { key: 'issuer', label: '발급기관' },
                    { key: 'cert_type', label: '인증종류' },
                    { key: 'valid_from', label: '유효기간(시작)' },
                    { key: 'valid_until', label: '유효기간(종료)' },
                    { key: 'product_name', label: '상품명' },
                  ].map(field => {
                    const extVal = validationResult.extracted?.[field.key] || '-';
                    const regVal = validationResult.registry?.[field.key] || '-';
                    const isMatch = extVal === regVal;
                    return (
                      <tr key={field.key}>
                        <td className="font-bold">{field.label}</td>
                        <td className={!isMatch ? 'text-danger' : ''}>{extVal}</td>
                        <td>{regVal}</td>
                        <td className="text-center">
                          {isMatch ? <span className="text-success font-bold">일치</span> : <span className="text-danger font-bold">불일치</span>}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>

            <div className="modal-footer">
              <button onClick={closeValidationModal} className="btn btn-primary" style={{ padding: '0.5rem 1.5rem' }}>
                확인
              </button>
            </div>
          </div>
        </div>,
        document.body
      )}
    </div>
  );
}

export default ProductList;
