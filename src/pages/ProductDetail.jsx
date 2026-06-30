import { useState, useEffect } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/useAuth';
import { apiUrl } from '../api';
import './ProductDetail.css';

function ProductDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { addDraft, role } = useAuth();
  
  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [quantity, setQuantity] = useState(100);
  const [targetCo2, setTargetCo2] = useState(0);
  const [error, setError] = useState('');

  // Fetch product from backend
  useEffect(() => {
    fetch(apiUrl(`/api/products/${id}`))
      .then(res => {
        if (!res.ok) throw new Error("Product not found");
        return res.json();
      })
      .then(data => {
        setProduct(data);
        setQuantity(100);
        setTargetCo2(Number((100 * data.co2_reduction).toFixed(2)));
        setLoading(false);
      })
      .catch(err => {
        console.error('Error fetching product details:', err);
        setLoading(false);
      });
  }, [id]);

  const validateInputs = (qty, co2) => {
    if (qty === '' || co2 === '') {
      setError('수량을 입력해주세요.');
      return false;
    }
    if (isNaN(qty) || qty <= 0) {
      setError('필요 구매 수량은 1개 이상이어야 합니다.');
      return false;
    }
    if (qty > 1000000) {
      setError('최대 구매 가능 수량은 1,000,000개입니다.');
      return false;
    }
    setError('');
    return true;
  };

  const handleQuantityChange = (e) => {
    if (!product) return;
    const val = e.target.value;
    if (val === '') {
      setQuantity('');
      setTargetCo2('');
      setError('수량을 입력해주세요.');
      return;
    }
    const qty = parseInt(val);
    setQuantity(qty);
    const calculatedCo2 = Number((qty * product.co2_reduction).toFixed(2));
    setTargetCo2(calculatedCo2);
    validateInputs(qty, calculatedCo2);
  };

  const handleCo2Change = (e) => {
    if (!product) return;
    const val = e.target.value;
    if (val === '') {
      setQuantity('');
      setTargetCo2('');
      setError('목표 탄소 감축량을 입력해주세요.');
      return;
    }
    const co2 = parseFloat(val);
    setTargetCo2(co2);
    const calculatedQty = Math.ceil(co2 / product.co2_reduction);
    setQuantity(calculatedQty);
    validateInputs(calculatedQty, co2);
  };

  const handleDraftSubmit = () => {
    if (!product || !validateInputs(quantity, targetCo2)) return;
    addDraft({
      productId: product.id,
      productName: product.name,
      quantity: quantity,
      targetCo2: targetCo2,
      totalPrice: quantity * product.price,
    });
    navigate('/dashboard');
  };

  if (loading) {
    return <div className="container py-12 text-center text-muted">제품 상세 정보를 불러오는 중입니다...</div>;
  }

  if (!product) {
    return (
      <div className="container py-12 text-center">
        <p className="text-muted mb-4">상품을 찾을 수 없습니다.</p>
        <Link to="/products" className="btn btn-primary">카탈로그로 돌아가기</Link>
      </div>
    );
  }

  return (
    <div className="product-detail-page container py-12 animate-fade-in">
      <Link to="/products" className="text-muted mb-6 inline-block">← 카탈로그로 돌아가기</Link>
      
      <div className="detail-grid mt-4">
        <div className="detail-image glass-panel">
          <div className="image-placeholder">
            <span>{product.name} Image</span>
          </div>
        </div>

        <div className="detail-info">
          <span className="eco-badge mb-4">
            {product.cert} {product.verified && "(AI 자동 검증 완료)"}
          </span>
          <h1 className="detail-title">{product.name}</h1>
          <p className="detail-company text-muted mb-6">{product.company}</p>
          
          <div className="detail-price-box glass-panel mb-6">
            <span className="price-label">B2B 공급가 (VAT 별도)</span>
            <div className="price-value">{product.price.toLocaleString()}원 <span className="price-unit">/ 개</span></div>
          </div>

          <p className="detail-desc mb-8">
            {product.verification_summary || 
             "폐기물을 친환경 공법으로 재가공하여 제작된 제품입니다. 탄소 배출 저감 효과와 자원 순환 가치를 제공합니다."}
          </p>

          <div className="impact-box glass-panel mb-8" style={{ border: '2px solid var(--primary-color)' }}>
            <h3 className="impact-title mb-4">🌍 B2B 대량 구매 탄소 시뮬레이터</h3>
            
            <div className="flex-col gap-4 mb-4">
              <div className="flex items-center justify-between">
                <label className="font-bold">목표 탄소 감축량 (kg)</label>
                <input 
                  type="number" 
                  value={targetCo2} 
                  onChange={handleCo2Change}
                  className="form-input"
                  style={{ width: '150px', textAlign: 'right' }}
                />
              </div>
              <div className="text-center text-muted">↕️</div>
              <div className="flex items-center justify-between">
                <label className="font-bold">필요 구매 수량 (개)</label>
                <input 
                  type="number" 
                  value={quantity} 
                  onChange={handleQuantityChange}
                  className="form-input"
                  style={{ width: '150px', textAlign: 'right' }}
                />
              </div>
            </div>

            {error && (
              <div className="error-message" style={{
                color: 'var(--danger)',
                fontSize: '0.85rem',
                backgroundColor: 'rgba(239, 68, 68, 0.1)',
                padding: '0.5rem 1rem',
                borderRadius: 'var(--radius-sm)',
                borderLeft: '4px solid var(--danger)',
                marginBottom: '1rem',
                fontWeight: 500,
                textAlign: 'left'
              }}>
                ⚠️ {error}
              </div>
            )}

            <hr className="my-4" />
            <div className="impact-stats flex justify-between text-center mt-4">
              <div>
                <div className="impact-label text-muted">예상 총 결제 금액</div>
                <div className="impact-value">{(quantity * product.price).toLocaleString()}원</div>
              </div>
              <div>
                <div className="impact-label text-muted">예상 획득 탄소 크레딧</div>
                <div className="impact-value text-primary">+{Math.floor(quantity * 1.2)} BC</div>
              </div>
            </div>
          </div>

          <div className="action-buttons flex gap-4">
            {role === 'practitioner' ? (
              <button 
                onClick={handleDraftSubmit} 
                className="btn btn-primary" 
                style={{flex: 1, padding: '1rem', fontSize: '1.1rem'}}
                disabled={!!error || !quantity}
              >
                관리자에게 기안하기 (장바구니 담기)
              </button>
            ) : (
              <div className="text-muted w-full text-center p-4 glass-panel bg-light">
                실무자(Practitioner) 모드에서 기안을 작성할 수 있습니다.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default ProductDetail;
