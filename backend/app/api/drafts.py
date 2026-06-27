import datetime
import random
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Draft, Product, User, CarbonCreditLog
from .auth import get_current_user

router = APIRouter(prefix="/drafts", tags=["drafts"])

STATUS_PENDING = "pending"
STATUS_APPROVED = "approved"
STATUS_REJECTED = "rejected"
STATUS_COMPLETED = "completed"
CREDIT_FACTOR = 1.2

class DraftCreate(BaseModel):
    product_id: int
    quantity: int = Field(..., gt=0, le=1_000_000)
    # Kept for frontend backward compatibility. Server recalculates these values.
    target_co2: Optional[float] = None
    total_price: Optional[int] = None

class RejectRequest(BaseModel):
    reason: str = Field(..., min_length=1, max_length=500)

class CheckoutRequest(BaseModel):
    payment_method: str = Field(..., min_length=1, max_length=100)
    company_name: str = Field(..., min_length=1, max_length=100)
    recipient_name: str = Field(..., min_length=1, max_length=100)

def calculate_order_values(product: Product, quantity: int) -> tuple[float, int]:
    target_co2 = round(quantity * product.co2_reduction, 2)
    total_price = quantity * product.price
    return target_co2, total_price

def calculate_credit(quantity: int) -> int:
    return int(quantity * CREDIT_FACTOR)

def generate_draft_id(db: Session) -> str:
    date_str = datetime.datetime.now().strftime("%Y%m%d")
    for _ in range(20):
        draft_id = f"DRAFT-{date_str}-{random.randint(1000, 9999)}"
        if not db.query(Draft).filter(Draft.id == draft_id).first():
            return draft_id
    raise HTTPException(status_code=500, detail="Could not generate a unique draft ID.")

def serialize_draft(draft: Draft) -> dict:
    return {
        "id": draft.id,
        "productName": draft.product.name if draft.product else "알 수 없는 제품",
        "productId": draft.product_id,
        "quantity": draft.quantity,
        "targetCo2": draft.target_co2,
        "totalPrice": draft.total_price,
        "status": draft.status,
        "rejectionReason": draft.rejection_reason,
        "paymentMethod": draft.payment_method,
        "date": draft.created_at.strftime("%Y-%m-%d"),
        "companyName": draft.user.company_name if draft.user else "일반 기업"
    }

def assert_admin(current_user: User):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can perform this action."
        )

def assert_draft_visible(draft: Draft, current_user: User):
    if current_user.role == "admin":
        return
    if draft.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access your own drafts."
        )

@router.get("", response_model=List[dict])
def get_drafts(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role == "admin":
        # Admin sees all drafts
        drafts = db.query(Draft).order_by(Draft.created_at.desc()).all()
    else:
        # Practitioner sees only their drafts
        drafts = db.query(Draft).filter(Draft.user_id == current_user.id).order_by(Draft.created_at.desc()).all()
        
    return [serialize_draft(d) for d in drafts]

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

    target_co2, total_price = calculate_order_values(product, req.quantity)
    
    new_draft = Draft(
        id=generate_draft_id(db),
        user_id=current_user.id,
        product_id=req.product_id,
        quantity=req.quantity,
        target_co2=target_co2,
        total_price=total_price,
        status=STATUS_PENDING
    )
    db.add(new_draft)
    db.commit()
    db.refresh(new_draft)
    
    return serialize_draft(new_draft)

@router.post("/{draft_id}/approve", response_model=dict)
def approve_draft(
    draft_id: str, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    assert_admin(current_user)
        
    draft = db.query(Draft).filter(Draft.id == draft_id).first()
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")

    if draft.status != STATUS_PENDING:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Only pending drafts can be approved. Current status: {draft.status}"
        )
        
    draft.status = STATUS_APPROVED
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
    assert_admin(current_user)
        
    draft = db.query(Draft).filter(Draft.id == draft_id).first()
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")

    if draft.status != STATUS_PENDING:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Only pending drafts can be rejected. Current status: {draft.status}"
        )
        
    draft.status = STATUS_REJECTED
    draft.rejection_reason = req.reason.strip()
    db.commit()
    
    return {"message": "Draft rejected successfully", "id": draft.id, "status": draft.status}

@router.post("/{draft_id}/checkout", response_model=dict)
def checkout_draft(
    draft_id: str, 
    req: CheckoutRequest, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    assert_admin(current_user)
        
    draft = db.query(Draft).filter(Draft.id == draft_id).first()
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")
        
    if draft.status != STATUS_APPROVED:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Only approved drafts can be checked out. Current status: {draft.status}"
        )

    if not draft.product:
        raise HTTPException(status_code=400, detail="Draft product is missing.")

    target_co2, total_price = calculate_order_values(draft.product, draft.quantity)
        
    # Update draft
    draft.status = STATUS_COMPLETED
    draft.payment_method = req.payment_method
    draft.target_co2 = target_co2
    draft.total_price = total_price
    
    # Calculate carbon credits: 1.2 BC per unit
    credit_earned = calculate_credit(draft.quantity)
    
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
def get_receipt(
    draft_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    draft = db.query(Draft).filter(Draft.id == draft_id).first()
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")

    assert_draft_visible(draft, current_user)

    if draft.status != STATUS_COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Receipt is available only after checkout. Current status: {draft.status}"
        )
        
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
        "creditEarned": calculate_credit(draft.quantity)
    }
