import logging

from apscheduler.schedulers.background import BackgroundScheduler

from ..data_foundation import PRODUCT_SNAPSHOT, certification_rows_from_products, validate_data_contract
from ..database import SessionLocal
from ..models import Certification, Product

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def sync_green_products():
    db = SessionLocal()
    try:
        logger.info("친환경 상품 데이터 기반 동기화를 시작합니다.")

        errors = validate_data_contract()
        if errors:
            for error in errors:
                logger.error("친환경 상품 데이터 계약 오류: %s", error)
            raise ValueError("친환경 상품 데이터 계약 검증에 실패했습니다.")

        imported = 0
        updated = 0

        for item in PRODUCT_SNAPSHOT:
            # 상품 seed는 같은 id가 있으면 갱신하고, 없으면 새로 생성한다.
            product = db.query(Product).filter(Product.id == item["id"]).first()
            if not product:
                product = Product(id=item["id"])
                db.add(product)
                imported += 1
            else:
                updated += 1

            product.sku = item["sku"]
            product.name = item["name"]
            product.category = item["category"]
            product.company = item["company"]
            product.price = item["price"]
            product.unit = item["unit"]
            product.co2_reduction = item["co2_reduction"]
            product.co2_unit = item["co2_unit"]
            product.carbon_factor = item["carbon_factor"]
            product.carbon_factor_unit = item["carbon_factor_unit"]
            product.carbon_factor_source_id = item["carbon_factor_source_id"]
            product.carbon_source_name = item["carbon_source_name"]
            product.carbon_source_version = item["carbon_source_version"]
            product.carbon_source_priority = item["carbon_source_priority"]
            product.carbon_estimation_note = item["carbon_estimation_note"]
            product.cert = item["cert"]
            product.certification_issuer = item["certification_issuer"]
            product.certification_registration_no = item["certification_registration_no"]
            product.certification_valid_from = item["certification_valid_from"]
            product.certification_valid_until = item["certification_valid_until"]
            product.verification_status = item["verification_status"]
            product.verified = item["verified"]
            product.verification_summary = item["verification_summary"]

        for item in certification_rows_from_products():
            # 인증 기준 DB는 OCR/LLM 추출 결과와 대조할 기준값으로 사용한다.
            cert = db.query(Certification).filter(Certification.cert_number == item["cert_number"]).first()
            if not cert:
                cert = Certification(cert_number=item["cert_number"])
                db.add(cert)
            cert.issuer = item["issuer"]
            cert.cert_type = item["cert_type"]
            cert.valid_from = item["valid_from"]
            cert.valid_until = item["valid_until"]
            cert.product_name = item["product_name"]
            cert.status = item["status"]

        db.commit()
        logger.info(
            "친환경 상품 데이터 기반 동기화 완료: 신규=%s 갱신=%s 전체=%s",
            imported,
            updated,
            len(PRODUCT_SNAPSHOT),
        )
    except Exception as exc:
        logger.error("친환경 상품 동기화 중 오류가 발생했습니다: %s", exc)
        db.rollback()
    finally:
        db.close()


def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(sync_green_products, "interval", hours=24, next_run_time=None)
    scheduler.start()
    logger.info("백그라운드 동기화 스케줄러가 시작되었습니다. (주기: 24시간)")

    sync_green_products()
