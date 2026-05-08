import { useParams, Link } from 'react-router-dom';
import './ProductDetail.css';

function ProductDetail() {
  const { id } = useParams();
  
  // Mock data for the specific product
  const product = {
    id,
    name: '재생 플라스틱 파렛트 (B2B용)',
    company: '(주)에코파이',
    price: 45000,
    co2_reduction: 12.5,
    cert: '환경표지인증',
    description: '폐플라스틱을 100% 재활용하여 제작된 고강도 산업용 파렛트입니다. 기존 플라스틱 파렛트 대비 탄소 배출량을 혁신적으로 감축했습니다.',
    credit_earned: 1.2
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

          <div className="impact-box glass-panel mb-8">
            <h3 className="impact-title mb-4">🌍 기대 환경 효과 (1개 구매 시)</h3>
            <div className="impact-stats flex justify-between text-center">
              <div>
                <div className="impact-label text-muted">Scope 3 탄소 감축량</div>
                <div className="impact-value text-success">-{product.co2_reduction}kg</div>
              </div>
              <div>
                <div className="impact-label text-muted">예상 획득 탄소 크레딧</div>
                <div className="impact-value text-primary">+{product.credit_earned} BC</div>
              </div>
            </div>
          </div>

          <div className="action-buttons flex gap-4">
            <Link to="/checkout" className="btn btn-outline" style={{flex: 1}}>장바구니 담기</Link>
            <Link to="/checkout" className="btn btn-primary" style={{flex: 2}}>바로 구매하기</Link>
          </div>
        </div>
      </div>
    </div>
  );
}

export default ProductDetail;
