import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Date
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, default="practitioner")  # 'practitioner' (실무자) or 'admin' (관리자)
    company_name = Column(String, nullable=False, default="Green Company")

    drafts = relationship("Draft", back_populates="user")

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String, unique=True, index=True, nullable=True)
    name = Column(String, index=True, nullable=False)
    category = Column(String, index=True, nullable=True)
    company = Column(String, nullable=False)
    price = Column(Integer, nullable=False)
    unit = Column(String, nullable=True)
    co2_reduction = Column(Float, nullable=False)  # kg CO2 reduced per unit
    co2_unit = Column(String, nullable=True)
    carbon_factor = Column(Float, nullable=True)
    carbon_factor_unit = Column(String, nullable=True)
    carbon_factor_source_id = Column(String, nullable=True)
    carbon_source_name = Column(String, nullable=True)
    carbon_source_version = Column(String, nullable=True)
    carbon_source_priority = Column(Integer, nullable=True)
    carbon_estimation_note = Column(String, nullable=True)
    cert = Column(String, nullable=False)  # e.g., '환경표지인증', '저탄소제품'
    certification_issuer = Column(String, nullable=True)
    certification_registration_no = Column(String, nullable=True)
    certification_valid_from = Column(String, nullable=True)
    certification_valid_until = Column(String, nullable=True)
    verification_status = Column(String, nullable=True)
    verified = Column(Boolean, default=True)  # Simple verify flag
    verification_summary = Column(String, nullable=True)

    drafts = relationship("Draft", back_populates="product")

class Draft(Base):
    __tablename__ = "drafts"

    id = Column(String, primary_key=True, index=True) # e.g. DRAFT-20260524-XXXX
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity = Column(Integer, nullable=False)
    target_co2 = Column(Float, nullable=False)
    total_price = Column(Integer, nullable=False)
    status = Column(String, default="pending")  # 'pending', 'approved', 'rejected'
    rejection_reason = Column(String, nullable=True)
    payment_method = Column(String, nullable=True)  # 'card', 'invoice', 'credit' (법인카드, 세금계산서, 외상)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    user = relationship("User", back_populates="drafts")
    product = relationship("Product", back_populates="drafts")

class CarbonCreditLog(Base):
    __tablename__ = "carbon_credit_logs"

    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String, index=True, nullable=False)
    co2_reduced = Column(Float, nullable=False)
    credit_earned = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Certification(Base):
    __tablename__ = "certifications"

    cert_number = Column(String, primary_key=True, index=True)
    issuer = Column(String, nullable=False)
    cert_type = Column(String, nullable=False)
    valid_from = Column(Date, nullable=False)
    valid_until = Column(Date, nullable=False)
    product_name = Column(String, nullable=False)
    status = Column(String, nullable=False, default="VALID")

