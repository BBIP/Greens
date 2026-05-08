import { Link } from 'react-router-dom';
import './Dashboard.css';

function Dashboard() {
  // Mock data for B2B Buyer Dashboard
  const companyData = {
    name: '삼성전자(주)',
    totalOrders: 14,
    totalSpent: 45000000, // 4,500만원
    totalCo2Reduced: 12500, // 12.5 ton
    totalCredits: 1250 // 1,250 BC
  };

  const recentOrders = [
    { id: 'ORD-2026-001', date: '2026-05-08', product: '재생 플라스틱 파렛트 (B2B용) x 100', amount: 4500000, status: '결제완료' },
    { id: 'ORD-2026-002', date: '2026-04-12', product: '저탄소 단열재 x 50', amount: 4250000, status: '배송완료' },
    { id: 'ORD-2026-003', date: '2026-03-21', product: '생분해성 포장재 B2B 세트 x 200', amount: 2400000, status: '배송완료' },
  ];

  return (
    <div className="dashboard-page container py-12 animate-fade-in">
      <div className="dashboard-header mb-8 flex justify-between items-center">
        <div>
          <h1 className="section-title">{companyData.name} 녹색 구매 대시보드</h1>
          <p className="text-muted mt-2">Scope 3 공급망 탄소 배출 관리 리포트</p>
        </div>
        <Link to="/products" className="btn btn-primary">새 주문하기</Link>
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
        <div className="recent-orders glass-panel">
          <h2 className="mb-4">최근 구매 내역</h2>
          <table className="orders-table">
            <thead>
              <tr>
                <th>주문일자</th>
                <th>주문내역</th>
                <th>결제금액</th>
                <th>상태</th>
              </tr>
            </thead>
            <tbody>
              {recentOrders.map(order => (
                <tr key={order.id}>
                  <td>{order.date}</td>
                  <td>{order.product}</td>
                  <td>{order.amount.toLocaleString()}원</td>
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
            <p className="text-center text-muted mt-4">
              획득한 탄소 크레딧으로 <br/>다음 구매 시 할인을 받거나,<br/>기업 ESG 평가 리포트에 반영할 수 있습니다.
            </p>
            <button className="btn btn-outline mt-4">크레딧 전환 신청</button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
