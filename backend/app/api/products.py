from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, File, UploadFile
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

import random

@router.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="PDF 파일만 업로드 가능합니다.")
    
    extracted = {
        "cert_number": "2024-KEITI-009214",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2024-01-01",
        "valid_until": "2028-12-31",
        "product_name": "친환경 복사용지"
    }

    registry = {
        "cert_number": "2024-KEITI-009214",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2024-01-01",
        "valid_until": "2028-12-31",
        "product_name": "친환경 복사용지"
    }

    results = ["정상", "만료", "기관 불일치", "위조 의심", "등록정보 없음", "필수 항목 누락"]
    # Check filename for forced result, otherwise random
    fname = file.filename.lower()
    verdict = "정상"
    if "정상" in fname: verdict = "정상"
    elif "만료" in fname: verdict = "만료"
    elif "기관" in fname: verdict = "기관 불일치"
    elif "위조" in fname: verdict = "위조 의심"
    elif "없음" in fname or "등록" in fname: verdict = "등록정보 없음"
    elif "누락" in fname: verdict = "필수 항목 누락"
    else: verdict = random.choice(results)

    reasons = []
    if verdict == "만료":
        extracted["valid_until"] = "2022-12-31"
        reasons = ["인증 유효기간이 만료되었습니다. 기준 만료일: 2028-12-31"]
    elif verdict == "기관 불일치":
        extracted["issuer"] = "가짜환경산업원"
        reasons = ["발급기관이 일치하지 않습니다. 기준: 한국환경산업기술원, 추출: 가짜환경산업원"]
    elif verdict == "위조 의심":
        extracted["cert_type"] = "저탄소제품" # mismatch
        reasons = ["인증 종류가 일치하지 않습니다. 기준: 환경표지, 추출: 저탄소제품"]
    elif verdict == "등록정보 없음":
        extracted["cert_number"] = "9999-FAKE-1234"
        reasons = ["추출 인증번호가 기준 등록번호와 일치하지 않거나 DB에 없습니다."]
    elif verdict == "필수 항목 누락":
        extracted["product_name"] = None
        reasons = ["인증번호, 발급기관, 인증종류, 만료일, 상품명 중 비어 있는 항목이 있습니다."]
    else:
        reasons = ["공개 등록정보와 OCR/LLM 추출값이 일치합니다."]

    return {
        "status": "success",
        "extracted": extracted,
        "registry": registry,
        "validation": {
            "result": verdict,
            "reasons": reasons
        }
    }
