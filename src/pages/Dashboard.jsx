import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/useAuth';
import { apiUrl } from '../api';
import './Dashboard.css';

function Dashboard() {
  const { drafts, approveDraft, rejectDraft, token, getHeaders } = useAuth();
  const navigate = useNavigate();

  // Modal states
  const [rejectingDraftId, setRejectingDraftId] = useState(null);
  const [rejectReason, setRejectReason] = useState('');
  const [showReportModal, setShowReportModal] = useState(false);

  // Live Carbon Stats State
  const [stats, setStats] = useState({
    companyName: '삼성전자(주)',
    totalCo2Reduced: 12500,
    totalCreditEarned: 1250,
    purchaseCount: 14,
    purchaseAmount: 45000000,
    monthlyData: []
  });

  useEffect(() => {
    if (token) {
      fetch(apiUrl('/api/carbon/stats'), {
        headers: getHeaders()
      })
        .then(res => {
          if (!res.ok) throw new Error('Failed to fetch stats');
          return res.json();
        })
        .then(data => {
          setStats(data);
        })
        .catch(err => console.error('Error fetching carbon stats:', err));
    }
  }, [token, drafts, getHeaders]);

  const pendingDrafts = drafts.filter(d => d.status === 'pending');
  
  // Real completed orders + Mock ones for historical representation
  const dbCompletedOrders = drafts
    .filter(d => d.status === 'completed')
    .map(d => ({
      id: d.id,
      date: d.date,
      product: `${d.productName} x ${d.quantity}`,
      amount: d.totalPrice,
      status: '결제완료'
    }));

  const mockHistoricalOrders = [
    { id: 'ORD-2026-002', date: '2026-04-12', product: '저탄소 단열재 x 50', amount: 4250000, status: '배송완료' },
    { id: 'ORD-2026-003', date: '2026-03-21', product: '생분해성 포장재 B2B 세트 x 200', amount: 2400000, status: '배송완료' },
  ];

  const recentOrders = [...dbCompletedOrders, ...mockHistoricalOrders];

  const handleApproveAndCheckout = async (draft) => {
    await approveDraft(draft.id);
    navigate('/checkout', { state: { draft } });
  };

  const handleDownloadReport = async () => {
    try {
      const response = await fetch(apiUrl('/api/carbon/download-report'), {
        headers: getHeaders()
      });
      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.setAttribute('download', `Scope3_Carbon_Report_${stats.companyName}.csv`);
        document.body.appendChild(link);
        link.click();
        link.parentNode.removeChild(link);
      }
    } catch (err) {
      console.error('Error downloading carbon report:', err);
    }
  };

  return (
    <div className="dashboard-page container py-12 animate-fade-in">
      <div className="dashboard-header mb-8 flex justify-between items-center">
        <div>
          <h1 className="section-title">👑 {stats.companyName} 관리자 대시보드</h1>
          <p className="text-muted mt-2">Scope 3 공급망 탄소 배출 관리 및 결재 대기함</p>
        </div>
        <button onClick={() => setShowReportModal(true)} className="btn btn-primary" style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
          📊 TCFD 리포트 발행
        </button>
      </div>

      <div className="metrics-grid mb-12">
        <div className="metric-card glass-panel">
          <div className="metric-icon">📦</div>
          <div className="metric-info">
            <span className="metric-label">총 녹색 구매 건수</span>
            <span className="metric-value">{stats.purchaseCount}건</span>
          </div>
        </div>
        <div className="metric-card glass-panel">
          <div className="metric-icon">💰</div>
          <div className="metric-info">
            <span className="metric-label">총 구매 금액</span>
            <span className="metric-value">{stats.purchaseAmount.toLocaleString()}원</span>
          </div>
        </div>
        <div className="metric-card glass-panel border-success">
          <div className="metric-icon">🌍</div>
          <div className="metric-info">
            <span className="metric-label">누적 탄소 감축량</span>
            <span className="metric-value text-success">{stats.totalCo2Reduced.toLocaleString()} kg</span>
          </div>
        </div>
        <div className="metric-card glass-panel border-primary">
          <div className="metric-icon">✨</div>
          <div className="metric-info">
            <span className="metric-label">보유 탄소 크레딧</span>
            <span className="metric-value text-primary">{stats.totalCreditEarned.toLocaleString()} BC</span>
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
                  <th>기안번호</th>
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
                    <td className="text-primary font-bold">{draft.id}</td>
                    <td>{draft.date}</td>
                    <td>{draft.productName}</td>
                    <td>{draft.quantity}개</td>
                    <td>{draft.totalPrice.toLocaleString()}원</td>
                    <td className="text-success">-{draft.targetCo2}kg</td>
                    <td>
                      <div className="flex gap-2">
                        <button onClick={() => handleApproveAndCheckout(draft)} className="btn btn-primary" style={{ padding: '0.4rem 0.8rem', fontSize: '0.85rem' }}>승인 및 결제</button>
                        <button onClick={() => setRejectingDraftId(draft.id)} className="btn btn-outline" style={{ padding: '0.4rem 0.8rem', fontSize: '0.85rem', borderColor: 'var(--danger)', color: 'var(--danger)' }}>반려</button>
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
              {recentOrders.map((order, idx) => (
                <tr key={`${order.id}-${idx}`}>
                  <td>{order.date}</td>
                  <td>{order.product}</td>
                  <td><span className={`status-badge ${order.status === '결제완료' ? 'status-pending' : 'status-done'}`}>{order.status}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="credit-chart glass-panel">
          <h2 className="mb-4">탄소 크레딧 활용 제안</h2>
          <div className="chart-placeholder flex-col justify-center items-center">
            <div className="chart-circle">
              <span>{stats.totalCreditEarned} BC</span>
            </div>
            <button className="btn btn-outline mt-4">크레딧 전환 신청</button>
          </div>
        </div>
      </div>

      {/* Rejection Reason Input Modal */}
      {rejectingDraftId && (
        <div className="modal-overlay">
          <div className="modal-content glass-panel" style={{ maxWidth: '450px', width: '90%' }}>
            <h3 className="mb-4">🚫 기안 반려 사유 입력</h3>
            <p className="text-muted mb-4 text-sm">실무자에게 전달할 기안 반려 사유를 입력해 주세요.</p>
            <textarea
              value={rejectReason}
              onChange={(e) => setRejectReason(e.target.value)}
              className="form-input"
              placeholder="예: 재생 소재 등급 확인 필요 또는 구매 수량 하향 조정 요청"
              style={{ width: '100%', minHeight: '100px', resize: 'none', marginBottom: '1.5rem', padding: '0.75rem' }}
            />
            <div className="flex justify-end gap-2">
              <button onClick={() => { setRejectingDraftId(null); setRejectReason(''); }} className="btn btn-outline" style={{ padding: '0.5rem 1rem' }}>취소</button>
              <button 
                onClick={() => {
                  if (!rejectReason.trim()) {
                    alert('반려 사유를 입력해주세요.');
                    return;
                  }
                  rejectDraft(rejectingDraftId, rejectReason);
                  setRejectingDraftId(null);
                  setRejectReason('');
                }} 
                className="btn btn-primary" 
                style={{ padding: '0.5rem 1rem', backgroundColor: 'var(--danger)', borderColor: 'var(--danger)' }}
              >
                반려 확정
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Scope 3 TCFD Report Modal */}
      {showReportModal && (
        <div className="modal-overlay">
          <div className="modal-content glass-panel" style={{ maxWidth: '700px', width: '95%' }}>
            <div className="flex justify-between items-center mb-6">
              <h2>📊 Scope 3 TCFD 호환 탄소 감축 리포트</h2>
              <button onClick={() => setShowReportModal(false)} className="btn btn-outline" style={{ padding: '0.25rem 0.75rem', borderRadius: 'var(--radius-full)', border: 'none', fontSize: '1.25rem' }}>&times;</button>
            </div>
            
            <div className="report-period-badge mb-6 inline-block" style={{ backgroundColor: 'var(--primary-light)', color: 'var(--primary-dark)', padding: '0.5rem 1rem', borderRadius: 'var(--radius-md)', fontWeight: 600 }}>
              📅 분석 기간: 2026년 1월 ~ 2026년 5월 (당해년도 누적)
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '1rem', marginBottom: '1.5rem' }}>
              <div className="glass-panel" style={{ padding: '1.25rem', background: '#f8fafc' }}>
                <h4 className="text-muted mb-2" style={{ fontSize: '0.85rem' }}>Scope 3 카테고리 1 (구매한 제품 및 서비스)</h4>
                <div style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--success)' }}>{stats.totalCo2Reduced.toLocaleString()} kgCO2e 감축</div>
                <p className="text-sm text-muted mt-1">친환경 MRO 도입을 통한 실질적 저감량</p>
              </div>
              <div className="glass-panel" style={{ padding: '1.25rem', background: '#f8fafc' }}>
                <h4 className="text-muted mb-2" style={{ fontSize: '0.85rem' }}>TCFD 대응 공시 기여도</h4>
                <div style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--primary)' }}>{stats.totalCreditEarned.toLocaleString()} BC 적립</div>
                <p className="text-sm text-muted mt-1">ESG 내부 탄소가격제 연계 크레딧 가치 환산</p>
              </div>
            </div>

            <div className="report-table-container mb-6" style={{ overflowX: 'auto' }}>
              <table className="orders-table" style={{ width: '100%', minWidth: '500px' }}>
                <thead>
                  <tr>
                    <th>분석 월</th>
                    <th>감축 기여량 (kgCO2e)</th>
                    <th>크레딧 획득</th>
                  </tr>
                </thead>
                <tbody>
                  {stats.monthlyData.map((m, idx) => (
                    <tr key={`${m.month}-${idx}`}>
                      <td>{m.month}</td>
                      <td className="text-success" style={{ fontWeight: '600' }}>-{m.co2Reduced.toLocaleString()} kg</td>
                      <td className="text-primary" style={{ fontWeight: '600' }}>+{m.creditEarned.toLocaleString()} BC</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="flex justify-end gap-2 mt-6">
              <button 
                onClick={handleDownloadReport} 
                className="btn btn-outline"
                style={{ display: 'flex', gap: '0.25rem', alignItems: 'center' }}
              >
                📥 CSV 리포트 다운로드
              </button>
              <button onClick={() => window.print()} className="btn btn-primary">🖨️ 리포트 인쇄</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default Dashboard;
