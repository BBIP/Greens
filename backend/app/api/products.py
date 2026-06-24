from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Product

router = APIRouter(prefix="/products", tags=["products"])


def serialize_product(product: Product) -> dict:
    # 기존 카탈로그 필드를 유지하면서 인증/탄소 출처 정보를 함께 내려준다.
    return {
        "id": product.id,
        "sku": product.sku,
        "name": product.name,
        "category": product.category,
        "company": product.company,
        "price": product.price,
        "unit": product.unit,
        "co2_reduction": product.co2_reduction,
        "co2_unit": product.co2_unit,
        "carbon_factor": product.carbon_factor,
        "carbon_factor_unit": product.carbon_factor_unit,
        "carbon_factor_source_id": product.carbon_factor_source_id,
        "carbon_source_name": product.carbon_source_name,
        "carbon_source_version": product.carbon_source_version,
        "carbon_source_priority": product.carbon_source_priority,
        "carbon_estimation_note": product.carbon_estimation_note,
        "cert": product.cert,
        "certification_issuer": product.certification_issuer,
        "certification_registration_no": product.certification_registration_no,
        "certification_valid_from": product.certification_valid_from,
        "certification_valid_until": product.certification_valid_until,
        "verification_status": product.verification_status,
        "verified": product.verified,
        "verification_summary": product.verification_summary,
    }


@router.get("", response_model=List[dict])
def get_products(
    cert: Optional[str] = Query(None, description="Filter products by certification name"),
    db: Session = Depends(get_db)
):
    query = db.query(Product)
    if cert and cert != "all":
        query = query.filter(Product.cert.like(f"%{cert}%"))
    
    products = query.all()
    return [serialize_product(product) for product in products]

@router.get("/{product_id}", response_model=dict)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="상품을 찾을 수 없습니다.")
    
    return serialize_product(product)
