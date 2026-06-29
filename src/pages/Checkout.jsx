import { useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/useAuth';
import { apiUrl } from '../api';
import './Checkout.css';

function Checkout() {
  const [isProcessing, setIsProcessing] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();
  const { getHeaders, fetchDrafts } = useAuth();
  
  const draft = location.state?.draft || {
    id: 'MOCK-DRAFT',
    productName: '재생 플라스틱 파렛트 (B2B용)',
    quantity: 100,
    totalPrice: 4500000,
    targetCo2: 1250
  };

  const handleCheckout = async (e) => {
    e.preventDefault();
    setIsProcessing(true);
    
    const paymentMethod = e.target.paymentMethod.value;
    const companyName = e.target.companyName.value;
    const recipientName = e.target.recipientName.value;

    try {
      const response = await fetch(apiUrl(`/api/drafts/${draft.id}/checkout`), {
        method: 'POST',
        headers: getHeaders(),
        body: JSON.stringify({
          payment_method: paymentMethod,
          company_name: companyName,
          recipient_name: recipientName
        })
      });

      if (response.ok) {
        await fetchDrafts(); // Sync drafts state
        setIsProcessing(false);
        navigate(`/receipt/${draft.id}`, { state: { draft, paymentMethod } });
      } else {
        const err = await response.json();
        alert(`결제 처리 실패: ${err.detail || '오류 발생'}`);
        setIsProcessing(false);
      }
    } catch (error) {
      console.error('Error during checkout:', error);
      alert('결제 통신 오류가 발생했습니다.');
      setIsProcessing(false);
    }
  };

  return (
    <div className="checkout-page container py-12 animate-fade-in">
      <h1 className="section-title mb-8">B2B 결제 및 발주 (관리자 전용)</h1>
      
      <div className="checkout-grid">
        <div className="checkout-form-container glass-panel">
          <h2 className="mb-6">발주 및 증빙 정보 입력</h2>
          <form onSubmit={handleCheckout} className="checkout-form flex-col gap-4">
            <div className="form-group">
              <label>수신 기업명 (증빙용)</label>
              <input type="text" name="companyName" defaultValue="삼성전자(주)" required className="form-input" />
            </div>
            <div className="form-group">
              <label>담당자 성함</label>
              <input type="text" name="recipientName" required className="form-input" />
            </div>
            <div className="form-group">
              <label>결제 수단</label>
              <select name="paymentMethod" className="form-input">
                <option value="기업 법인카드">기업 법인카드</option>
                <option value="세금계산서 발행 (무통장 입금)">세금계산서 발행 (무통장 입금)</option>
                <option value="B2B 전용 외상 결제">B2B 전용 외상 결제</option>
              </select>
            </div>
            
            <button type="submit" className="btn btn-primary mt-4" disabled={isProcessing}>
              {isProcessing ? '결제 처리 중...' : '결제 승인 및 영수증 발급'}
            </button>
          </form>
        </div>

        <div className="checkout-summary-container">
          <div className="checkout-summary glass-panel border-primary">
            <h2 className="mb-4">최종 주문 요약</h2>
            
            <div className="summary-item flex justify-between mb-2">
              <span>{draft.productName} x {draft.quantity}</span>
              <span>{draft.totalPrice.toLocaleString()}원</span>
            </div>
            
            <hr className="my-4" />
            
            <div className="summary-total flex justify-between mb-6">
              <span>총 결제 금액 (VAT 별도)</span>
              <span className="total-price text-primary">{draft.totalPrice.toLocaleString()}원</span>
            </div>
            
            <div className="impact-estimate bg-light p-4 rounded text-center">
              <p className="text-sm text-muted mb-2">이번 구매로 확보되는</p>
              <h3 className="text-success mb-1">Scope 3 탄소 감축량: {draft.targetCo2}kg</h3>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Checkout;
