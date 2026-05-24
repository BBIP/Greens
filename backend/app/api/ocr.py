from fastapi import APIRouter, File, UploadFile, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Product

router = APIRouter(prefix="/ocr", tags=["ocr"])

@router.post("/verify")
async def verify_certificate(
    product_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Simulated OCR Verification without calling Clova OCR or OpenAI
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
        
    # Standard mock response
    return {
        "status": "success",
        "message": "Certificate parsed and verified (Mock Mode)",
        "productId": product_id,
        "filename": file.filename,
        "extractedData": {
            "certificateNo": "2026-KEITI-009214",
            "certificationBody": "한국환경산업기술원 (KEITI)",
            "validFrom": "2024-01-01",
            "validTo": "2028-12-31",
            "certificationType": product.cert
        },
        "isAuthentic": True,
        "isExpired": False,
        "anomalyDetected": False,
        "verificationSummary": f"인증서가 {product.cert} 규격과 일치하며 유효기간(2028년 12월 31일)이 확보되어 신뢰할 수 있는 상품으로 검증 완료되었습니다."
    }
