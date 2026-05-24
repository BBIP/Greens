import datetime
import random
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Draft, Product, User, CarbonCreditLog
from .auth import get_current_user

router = APIRouter(prefix="/drafts", tags=["drafts"])

class DraftCreate(BaseModel):
    product_id: int
    quantity: int
    target_co2: float
    total_price: int

class RejectRequest(BaseModel):
    reason: str

class CheckoutRequest(BaseModel):
    payment_method: str
    company_name: str
    recipient_name: str

@router.get("", response_model=List[dict])
def get_drafts(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role == "admin":
        # Admin sees all drafts
        drafts = db.query(Draft).order_by(Draft.created_at.desc()).all()
    else:
        # Practitioner sees only their drafts
        drafts = db.query(Draft).filter(Draft.user_id == current_user.id).order_by(Draft.created_at.desc()).all()
        
    return [
        {
            "id": d.id,
            "productName": d.product.name if d.product else "알 수 없는 제품",
            "productId": d.product_id,
            "quantity": d.quantity,
            "targetCo2": d.target_co2,
            "totalPrice": d.total_price,
            "status": d.status,
            "rejectionReason": d.rejection_reason,
            "paymentMethod": d.payment_method,
            "date": d.created_at.strftime("%Y-%m-%d"),
            "companyName": d.user.company_name if d.user else "일반 기업"
        }
        for d in drafts
    ]

@router.post("", response_model=dict)
def create_draft(
    req: DraftCreate, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    if current_user.role != "practitioner":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Only practitioners can create drafts."
        )
    
    product = db.query(Product).filter(Product.id == req.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
        
    # Generate draft ID: DRAFT-YYYYMMDD-XXXX
    date_str = datetime.datetime.now().strftime("%Y%m%d")
    rand_id = random.randint(1000, 9999)
    draft_id = f"DRAFT-{date_str}-{rand_id}"
    
    new_draft = Draft(
        id=draft_id,
        user_id=current_user.id,
        product_id=req.product_id,
        quantity=req.quantity,
        target_co2=req.target_co2,
        total_price=req.total_price,
        status="pending"
    )
    db.add(new_draft)
    db.commit()
    db.refresh(new_draft)
    
    return {
        "id": new_draft.id,
        "productName": product.name,
        "quantity": new_draft.quantity,
        "targetCo2": new_draft.target_co2,
        "totalPrice": new_draft.total_price,
        "status": new_draft.status,
        "date": new_draft.created_at.strftime("%Y-%m-%d")
    }

@router.post("/{draft_id}/approve", response_model=dict)
def approve_draft(
    draft_id: str, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Only admins can approve drafts."
        )
        
    draft = db.query(Draft).filter(Draft.id == draft_id).first()
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")
        
    draft.status = "approved"
    draft.rejection_reason = None
    db.commit()
    
    return {"message": "Draft approved successfully", "id": draft.id, "status": draft.status}

@router.post("/{draft_id}/reject", response_model=dict)
def reject_draft(
    draft_id: str, 
    req: RejectRequest, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Only admins can reject drafts."
        )
        
    draft = db.query(Draft).filter(Draft.id == draft_id).first()
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")
        
    draft.status = "rejected"
    draft.rejection_reason = req.reason
    db.commit()
    
    return {"message": "Draft rejected successfully", "id": draft.id, "status": draft.status}

@router.post("/{draft_id}/checkout", response_model=dict)
def checkout_draft(
    draft_id: str, 
    req: CheckoutRequest, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Only admins can process B2B checkout."
        )
        
    draft = db.query(Draft).filter(Draft.id == draft_id).first()
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")
        
    if draft.status != "approved":
        raise HTTPException(
            status_code=400, 
            detail="Only approved drafts can be checked out."
        )
        
    # Update draft
    draft.status = "completed"
    draft.payment_method = req.payment_method
    
    # Calculate carbon credits: 1.2 BC per unit
    credit_earned = int(draft.quantity * 1.2)
    
    # Log Carbon Credit
    buyer_company = req.company_name or current_user.company_name
    credit_log = CarbonCreditLog(
        company_name=buyer_company,
        co2_reduced=draft.target_co2,
        credit_earned=credit_earned
    )
    db.add(credit_log)
    
    # Update user's company_name if modified during checkout
    if req.company_name and draft.user:
        draft.user.company_name = req.company_name
        
    db.commit()
    
    return {
        "message": "Checkout completed successfully",
        "id": draft.id,
        "paymentMethod": draft.payment_method,
        "co2Reduced": draft.target_co2,
        "creditEarned": credit_earned
    }

@router.get("/{draft_id}/receipt", response_model=dict)
def get_receipt(draft_id: str, db: Session = Depends(get_db)):
    draft = db.query(Draft).filter(Draft.id == draft_id).first()
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")
        
    product = draft.product
    buyer = draft.user
    
    return {
        "id": draft.id,
        "productName": product.name if product else "알 수 없는 제품",
        "quantity": draft.quantity,
        "totalPrice": draft.total_price,
        "targetCo2": draft.target_co2,
        "date": draft.created_at.strftime("%Y-%m-%d"),
        "paymentMethod": draft.payment_method or "법인카드 결제",
        "buyerCompany": buyer.company_name if buyer else "삼성전자(주)",
        "sellerCompany": "Greens 플랫폼 (친환경 위탁)",
        "creditEarned": int(draft.quantity * 1.2)
    }
