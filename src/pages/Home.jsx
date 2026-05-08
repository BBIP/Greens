import { Link } from 'react-router-dom';
import './Home.css';

function Home() {
  return (
    <div className="home animate-fade-in">
      <section className="hero">
        <div className="container flex-col items-center justify-center text-center py-12">
          <span className="eco-badge mb-4">Scope 3 대응 B2B 조달 플랫폼</span>
          <h1 className="hero-title">친환경 제품 구매로<br/>탄소 감축을 실현하세요</h1>
          <p className="hero-subtitle text-muted mt-4 mb-8">
            AI 기반 자동 인증과 탄소 크레딧 연계 거래로 효율적인 녹색 구매를 지원합니다.
          </p>
          <div className="hero-actions flex gap-4">
            <Link to="/products" className="btn btn-primary">제품 둘러보기</Link>
            <Link to="/dashboard" className="btn btn-outline">우리 기업 성과 확인</Link>
          </div>
        </div>
      </section>

      <section className="features bg-light py-12">
        <div className="container">
          <h2 className="section-title text-center mb-8">Greens 플랫폼의 가치</h2>
          <div className="feature-grid">
            <div className="feature-card glass-panel">
              <div className="feature-icon">🤖</div>
              <h3>AI 자동 인증</h3>
              <p className="text-muted">중소기업 제품의 친환경 인증을 AI로 교차 검증하여 신뢰성 있는 데이터를 제공합니다.</p>
            </div>
            <div className="feature-card glass-panel">
              <div className="feature-icon">♻️</div>
              <h3>탄소 크레딧 연계</h3>
              <p className="text-muted">녹색 구매를 통한 탄소 감축량을 정량화하고 크레딧 획득 현황을 대시보드로 제공합니다.</p>
            </div>
            <div className="feature-card glass-panel">
              <div className="feature-icon">🏢</div>
              <h3>B2B 최적화</h3>
              <p className="text-muted">대기업의 ESG 목표 달성을 위한 Scope 3 배출량 관리 리포팅을 지원합니다.</p>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}

export default Home;
