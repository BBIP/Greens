import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import './Checkout.css';

function Checkout() {
  const [isProcessing, setIsProcessing] = useState(false);
  const navigate = useNavigate();

  const handleCheckout = (e) => {
    e.preventDefault();
    setIsProcessing(true);
    
    // Simulate payment processing
    setTimeout(() => {
      setIsProcessing(false);
      navigate('/dashboard');
    }, 2000);
  };

  return (
    <div className="checkout-page container py-12 animate-fade-in">
      <h1 className="section-title mb-8">B2B 결제 및 발주</h1>
      
      <div className="checkout-grid">
        <div className="checkout-form-container glass-panel">
          <h2 className="mb-6">발주 정보 입력</h2>
          <form onSubmit={handleCheckout} className="checkout-form flex-col gap-4">
            <div className="form-group">
              <label>기업명</label>
              <input type="text" defaultValue="삼성전자(주)" required className="form-input" />
            </div>
            <div className="form-group">
              <label>담당자 성함</label>
              <input type="text" required className="form-input" />
            </div>
            <div className="form-group">
              <label>배송지 주소 (물류센터)</label>
              <input type="text" required className="form-input" />
            </div>
            <div className="form-group">
              <label>결제 수단</label>
              <select className="form-input">
                <option>기업 법인카드</option>
                <option>세금계산서 발행 (무통장 입금)</option>
                <option>B2B 전용 외상 결제</option>
              </select>
            </div>
            
            <button type="submit" className="btn btn-primary mt-4" disabled={isProcessing}>
              {isProcessing ? '결제 처리 중...' : '결제 및 발주 완료하기'}
            </button>
          </form>
        </div>

        <div className="checkout-summary-container">
          <div className="checkout-summary glass-panel">
            <h2 className="mb-4">주문 요약</h2>
            
            <div className="summary-item flex justify-between mb-2">
              <span>재생 플라스틱 파렛트 (B2B용) x 100</span>
              <span>4,500,000원</span>
            </div>
            
            <hr className="my-4" />
            
            <div className="summary-total flex justify-between mb-6">
              <span>총 결제 금액 (VAT 별도)</span>
              <span className="total-price text-primary">4,500,000원</span>
            </div>
            
            <div className="impact-estimate bg-light p-4 rounded text-center">
              <p className="text-sm text-muted mb-2">이번 구매로 예상되는</p>
              <h3 className="text-success mb-1">Scope 3 탄소 감축량: 1,250kg</h3>
              <p className="text-primary font-bold">획득 예정 탄소 크레딧: 120 BC</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Checkout;
