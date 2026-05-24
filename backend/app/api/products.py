from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Product

router = APIRouter(prefix="/products", tags=["products"])

@router.get("", response_model=List[dict])
def get_products(
    cert: Optional[str] = Query(None, description="Filter products by certification name"),
    db: Session = Depends(get_db)
):
    query = db.query(Product)
    if cert and cert != "all":
        query = query.filter(Product.cert.like(f"%{cert}%"))
    
    products = query.all()
    return [
        {
            "id": p.id,
            "name": p.name,
            "company": p.company,
            "price": p.price,
            "co2_reduction": p.co2_reduction,
            "cert": p.cert,
            "verified": p.verified,
            "verification_summary": p.verification_summary
        }
        for p in products
    ]

@router.get("/{product_id}", response_model=dict)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    return {
        "id": product.id,
        "name": product.name,
        "company": product.company,
        "price": product.price,
        "co2_reduction": product.co2_reduction,
        "cert": product.cert,
        "verified": product.verified,
        "verification_summary": product.verification_summary
    }
