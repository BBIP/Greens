import { useLocation, useParams, Link } from 'react-router-dom';
import './Receipt.css';

function Receipt() {
  const { id } = useParams();
  const location = useLocation();
  const draft = location.state?.draft || {
    id: id || 'MOCK-DRAFT',
    productName: '재생 플라스틱 파렛트 (B2B용)',
    quantity: 100,
    totalPrice: 4500000,
    targetCo2: 1250,
    date: new Date().toISOString().split('T')[0]
  };
  const paymentMethod = location.state?.paymentMethod || '법인카드 결제';

  const handlePrint = () => {
    window.print();
  };

  return (
    <div className="receipt-page container py-12 animate-fade-in">
      <div className="receipt-actions flex justify-between items-center mb-6">
        <Link to="/dashboard" className="text-muted">← 대시보드로 돌아가기</Link>
        <button onClick={handlePrint} className="btn btn-primary" style={{ padding: '0.5rem 1.5rem' }}>
          🖨️ 인쇄 / PDF 저장
        </button>
      </div>

      <div className="receipt-document">
        <div className="receipt-header">
          <h1 className="receipt-title">거래 명세서 및 탄소 감축 증빙서</h1>
          <div className="receipt-meta">
            <div><strong>발행번호:</strong> R-{draft.id}</div>
            <div><strong>발행일자:</strong> {new Date().toLocaleDateString('ko-KR')}</div>
          </div>
        </div>

        <div className="receipt-parties flex justify-between">
          <div className="party-info">
            <h3>공급받는 자 (Buyer)</h3>
            <p><strong>상호:</strong> 삼성전자(주)</p>
            <p><strong>대표자:</strong> - </p>
            <p><strong>주소:</strong> 등록된 물류센터 주소</p>
          </div>
          <div className="party-info">
            <h3>공급자 (Seller)</h3>
            <p><strong>상호:</strong> Greens 플랫폼 (친환경 위탁)</p>
            <p><strong>대표자:</strong> 그린스 대표</p>
            <p><strong>주소:</strong> 서울특별시 강남구 친환경로 1</p>
          </div>
        </div>

        <table className="receipt-table">
          <thead>
            <tr>
              <th>품목 및 규격</th>
              <th>수량</th>
              <th>단가 (추정)</th>
              <th>공급가액</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>{draft.productName}</td>
              <td>{draft.quantity}</td>
              <td>{(draft.totalPrice / draft.quantity).toLocaleString()}</td>
              <td>{draft.totalPrice.toLocaleString()}</td>
            </tr>
          </tbody>
        </table>

        <div className="receipt-totals flex justify-end">
          <div className="totals-box">
            <div className="total-row">
              <span>합계금액:</span>
              <span>{draft.totalPrice.toLocaleString()} 원</span>
            </div>
            <div className="total-row">
              <span>결제수단:</span>
              <span>{paymentMethod}</span>
            </div>
          </div>
        </div>

        <div className="receipt-impact mt-8">
          <h3>🌱 탄소 감축 증빙 내역</h3>
          <p className="mb-2 text-sm text-muted">본 거래를 통해 아래와 같은 Scope 3 탄소 감축 효과가 공식적으로 인정되었습니다.</p>
          <div className="impact-box bg-light flex justify-between items-center p-4 border-success rounded">
            <span><strong>인정된 탄소 감축량 (kgCO2e)</strong></span>
            <span className="text-success text-xl font-bold">-{draft.targetCo2} kg</span>
          </div>
        </div>

        <div className="receipt-footer mt-12 text-center text-muted text-sm">
          <p>이 문서는 Greens 플랫폼을 통한 B2B 친환경 거래 및 탄소 감축 증빙용으로 발행되었습니다.</p>
        </div>
      </div>
    </div>
  );
}

export default Receipt;
