import { useState } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './ProductDetail.css';

function ProductDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { addDraft, role } = useAuth();
  
  // Mock data for the specific product
  const product = {
    id: id || 'prod-001',
    name: '재생 플라스틱 파렛트 (B2B용)',
    company: '(주)에코파이',
    price: 45000,
    co2_reduction: 12.5,
    cert: '환경표지인증',
    description: '폐플라스틱을 100% 재활용하여 제작된 고강도 산업용 파렛트입니다. 기존 플라스틱 파렛트 대비 탄소 배출량을 혁신적으로 감축했습니다.',
    credit_earned: 1.2
  };

  const [quantity, setQuantity] = useState(100);
  const [targetCo2, setTargetCo2] = useState(100 * product.co2_reduction);

  const handleQuantityChange = (e) => {
    const qty = parseInt(e.target.value) || 0;
    setQuantity(qty);
    setTargetCo2(qty * product.co2_reduction);
  };

  const handleCo2Change = (e) => {
    const co2 = parseFloat(e.target.value) || 0;
    setTargetCo2(co2);
    setQuantity(Math.ceil(co2 / product.co2_reduction));
  };

  const handleDraftSubmit = () => {
    addDraft({
      productName: product.name,
      quantity: quantity,
      targetCo2: targetCo2,
      totalPrice: quantity * product.price,
      date: new Date().toISOString().split('T')[0],
      status: 'pending'
    });
    navigate('/dashboard');
  };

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
          <span className="eco-badge mb-4">{product.cert} (AI 자동 검증 완료)</span>
          <h1 className="detail-title">{product.name}</h1>
          <p className="detail-company text-muted mb-6">{product.company}</p>
          
          <div className="detail-price-box glass-panel mb-6">
            <span className="price-label">B2B 공급가 (VAT 별도)</span>
            <div className="price-value">{product.price.toLocaleString()}원 <span className="price-unit">/ 개</span></div>
          </div>

          <p className="detail-desc mb-8">{product.description}</p>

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

            <hr className="my-4" />
            <div className="impact-stats flex justify-between text-center mt-4">
              <div>
                <div className="impact-label text-muted">예상 총 결제 금액</div>
                <div className="impact-value">{(quantity * product.price).toLocaleString()}원</div>
              </div>
              <div>
                <div className="impact-label text-muted">예상 획득 탄소 크레딧</div>
                <div className="impact-value text-primary">+{Math.floor(quantity * product.credit_earned)} BC</div>
              </div>
            </div>
          </div>

          <div className="action-buttons flex gap-4">
            {role === 'practitioner' ? (
              <button onClick={handleDraftSubmit} className="btn btn-primary" style={{flex: 1, padding: '1rem', fontSize: '1.1rem'}}>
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
