import logging
from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session
from ..database import SessionLocal
from ..models import Product

# Logger config
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Core seeding / crawling task
def sync_green_products():
    db = SessionLocal()
    try:
        logger.info("Starting background synchronization of Green Products...")
        
        # Define base mock items to sync/seed
        seed_items = [
            {
                "id": 1,
                "name": "재생 플라스틱 파렛트 (B2B용)",
                "company": "(주)에코파이",
                "price": 45000,
                "co2_reduction": 12.5,
                "cert": "환경표지인증",
                "verification_summary": "폐플라스틱 100% 재활용 자재 진위 검증 완료 (유효기간: 2028-12-31)"
            },
            {
                "id": 2,
                "name": "친환경 포장재 세트",
                "company": "그린패키징",
                "price": 12000,
                "co2_reduction": 3.2,
                "cert": "FSC 인증",
                "verification_summary": "FSC 삼림 인증 유효성 확인 완료 (유효기간: 2027-05-18)"
            },
            {
                "id": 3,
                "name": "생분해성 사무용품 패키지",
                "company": "오피스에코",
                "price": 25000,
                "co2_reduction": 5.0,
                "cert": "환경성적표지",
                "verification_summary": "환경성적표지 저탄소 2단계 인증 완료 (유효기간: 2027-09-30)"
            },
            {
                "id": 4,
                "name": "저탄소 단열재",
                "company": "빌드그린",
                "price": 85000,
                "co2_reduction": 45.0,
                "cert": "저탄소제품",
                "verification_summary": "탄소 감축성 지표 및 인증 검증 완료 (유효기간: 2029-01-15)"
            }
        ]
        
        for item in seed_items:
            existing = db.query(Product).filter(Product.id == item["id"]).first()
            if not existing:
                new_product = Product(
                    id=item["id"],
                    name=item["name"],
                    company=item["company"],
                    price=item["price"],
                    co2_reduction=item["co2_reduction"],
                    cert=item["cert"],
                    verified=True,
                    verification_summary=item["verification_summary"]
                )
                db.add(new_product)
                logger.info(f"Seeded product: {item['name']}")
            else:
                # Update details if they already exist to match latest
                existing.name = item["name"]
                existing.company = item["company"]
                existing.price = item["price"]
                existing.co2_reduction = item["co2_reduction"]
                existing.cert = item["cert"]
                existing.verification_summary = item["verification_summary"]
        
        db.commit()
        logger.info("Background synchronization of Green Products completed successfully.")
    except Exception as e:
        logger.error(f"Error occurred during green products sync: {str(e)}")
        db.rollback()
    finally:
        db.close()

# Start scheduler
def start_scheduler():
    scheduler = BackgroundScheduler()
    # Runs the sync immediately upon startup
    scheduler.add_job(sync_green_products, 'interval', hours=24, next_run_time=None)
    scheduler.start()
    logger.info("Background scheduler started successfully (Interval: 24h).")
    
    # Run once synchronously on startup
    sync_green_products()
