import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Dashboard.css';

function PractitionerDashboard() {
  const { drafts } = useAuth();

  return (
    <div className="dashboard-page container py-12 animate-fade-in">
      <div className="dashboard-header mb-8 flex justify-between items-center">
        <div>
          <h1 className="section-title">👨‍💼 실무자 기안함 (내 대시보드)</h1>
          <p className="text-muted mt-2">내가 작성한 구매 추천 및 기안 진행 현황</p>
        </div>
        <Link to="/products" className="btn btn-primary">카탈로그에서 새 기안 작성</Link>
      </div>

      <div className="dashboard-content">
        <div className="recent-orders glass-panel">
          <h2 className="mb-4">나의 기안 내역 ({drafts.length}건)</h2>
          {drafts.length === 0 ? (
            <p className="text-muted p-4 text-center">작성한 기안이 없습니다.</p>
          ) : (
            <table className="orders-table">
              <thead>
                <tr>
                  <th>기안번호</th>
                  <th>기안일자</th>
                  <th>상품명</th>
                  <th>수량</th>
                  <th>예상 금액</th>
                  <th>기대 탄소 감축</th>
                  <th>결재 상태</th>
                </tr>
              </thead>
              <tbody>
                {drafts.map(draft => (
                  <tr key={draft.id}>
                    <td className="text-primary font-bold">{draft.id}</td>
                    <td>{draft.date}</td>
                    <td>{draft.productName}</td>
                    <td>{draft.quantity}개</td>
                    <td>{draft.totalPrice.toLocaleString()}원</td>
                    <td className="text-success">-{draft.targetCo2}kg</td>
                    <td>
                      {draft.status === 'pending' && <span className="status-badge status-pending">결재 대기중</span>}
                      {draft.status === 'approved' && <span className="status-badge status-done">승인 완료 (결제진행)</span>}
                      {draft.status === 'rejected' && (
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
                          <span className="status-badge" style={{ backgroundColor: 'var(--danger)', color: 'white', display: 'inline-block', width: 'fit-content', textAlign: 'center' }}>반려됨</span>
                          <span className="text-muted" style={{ fontSize: '0.75rem', whiteSpace: 'normal', wordBreak: 'break-all', maxWidth: '180px', display: 'block', lineHeight: '1.2' }}>
                            💬 {draft.rejectionReason || '사유 미입력'}
                          </span>
                        </div>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  );
}

export default PractitionerDashboard;
