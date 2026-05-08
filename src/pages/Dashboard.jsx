import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Dashboard.css';

function Dashboard() {
  const { drafts, approveDraft, rejectDraft } = useAuth();
  const navigate = useNavigate();

  // Mock data for B2B Buyer Dashboard
  const companyData = {
    name: '삼성전자(주)',
    totalOrders: 14,
    totalSpent: 45000000,
    totalCo2Reduced: 12500,
    totalCredits: 1250
  };

  const recentOrders = [
    { id: 'ORD-2026-001', date: '2026-05-08', product: '재생 플라스틱 파렛트 (B2B용) x 100', amount: 4500000, status: '결제완료' },
    { id: 'ORD-2026-002', date: '2026-04-12', product: '저탄소 단열재 x 50', amount: 4250000, status: '배송완료' },
    { id: 'ORD-2026-003', date: '2026-03-21', product: '생분해성 포장재 B2B 세트 x 200', amount: 2400000, status: '배송완료' },
  ];

  const pendingDrafts = drafts.filter(d => d.status === 'pending');

  const handleApproveAndCheckout = (draft) => {
    approveDraft(draft.id);
    navigate('/checkout', { state: { draft } });
  };

  return (
    <div className="dashboard-page container py-12 animate-fade-in">
      <div className="dashboard-header mb-8 flex justify-between items-center">
        <div>
          <h1 className="section-title">👑 {companyData.name} 관리자 대시보드</h1>
          <p className="text-muted mt-2">Scope 3 공급망 탄소 배출 관리 및 결재 대기함</p>
        </div>
      </div>

      <div className="metrics-grid mb-12">
        <div className="metric-card glass-panel">
          <div className="metric-icon">📦</div>
          <div className="metric-info">
            <span className="metric-label">총 녹색 구매 건수</span>
            <span className="metric-value">{companyData.totalOrders}건</span>
          </div>
        </div>
        <div className="metric-card glass-panel">
          <div className="metric-icon">💰</div>
          <div className="metric-info">
            <span className="metric-label">총 구매 금액</span>
            <span className="metric-value">{companyData.totalSpent.toLocaleString()}원</span>
          </div>
        </div>
        <div className="metric-card glass-panel border-success">
          <div className="metric-icon">🌍</div>
          <div className="metric-info">
            <span className="metric-label">누적 탄소 감축량</span>
            <span className="metric-value text-success">{companyData.totalCo2Reduced.toLocaleString()} kg</span>
          </div>
        </div>
        <div className="metric-card glass-panel border-primary">
          <div className="metric-icon">✨</div>
          <div className="metric-info">
            <span className="metric-label">보유 탄소 크레딧</span>
            <span className="metric-value text-primary">{companyData.totalCredits.toLocaleString()} BC</span>
          </div>
        </div>
      </div>

      <div className="dashboard-content grid-2">
        <div className="recent-orders glass-panel" style={{ gridColumn: '1 / -1' }}>
          <h2 className="mb-4 text-warning">🔔 결재 대기 중인 실무자 기안 ({pendingDrafts.length}건)</h2>
          {pendingDrafts.length === 0 ? (
            <p className="text-muted p-4 text-center">결재 대기 중인 기안이 없습니다.</p>
          ) : (
            <table className="orders-table">
              <thead>
                <tr>
                  <th>기안일자</th>
                  <th>상품명</th>
                  <th>수량</th>
                  <th>결제 예정 금액</th>
                  <th>목표 탄소 감축</th>
                  <th>승인 액션</th>
                </tr>
              </thead>
              <tbody>
                {pendingDrafts.map(draft => (
                  <tr key={draft.id}>
                    <td>{draft.date}</td>
                    <td>{draft.productName}</td>
                    <td>{draft.quantity}개</td>
                    <td>{draft.totalPrice.toLocaleString()}원</td>
                    <td className="text-success">-{draft.targetCo2}kg</td>
                    <td>
                      <div className="flex gap-2">
                        <button onClick={() => handleApproveAndCheckout(draft)} className="btn btn-primary" style={{ padding: '0.4rem 0.8rem', fontSize: '0.85rem' }}>승인 및 결제</button>
                        <button onClick={() => rejectDraft(draft.id)} className="btn btn-outline" style={{ padding: '0.4rem 0.8rem', fontSize: '0.85rem', borderColor: 'var(--danger-color)', color: 'var(--danger-color)' }}>반려</button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        <div className="recent-orders glass-panel">
          <h2 className="mb-4">최근 완료 구매 내역</h2>
          <table className="orders-table">
            <thead>
              <tr>
                <th>주문일자</th>
                <th>주문내역</th>
                <th>상태</th>
              </tr>
            </thead>
            <tbody>
              {recentOrders.map(order => (
                <tr key={order.id}>
                  <td>{order.date}</td>
                  <td>{order.product}</td>
                  <td><span className={`status-badge ${order.status === '배송완료' ? 'status-done' : 'status-pending'}`}>{order.status}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="credit-chart glass-panel">
          <h2 className="mb-4">탄소 크레딧 활용 제안</h2>
          <div className="chart-placeholder flex-col justify-center items-center">
            <div className="chart-circle">
              <span>{companyData.totalCredits} BC</span>
            </div>
            <button className="btn btn-outline mt-4">크레딧 전환 신청</button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
