import os
import sys
from pathlib import Path

# Adjust path to find the backend app package
ROOT_DIR = Path(__file__).resolve().parents[3]
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import text
from app.database import engine, Base, SessionLocal
from app.models import Product
from app.data_foundation import PRODUCT_SNAPSHOT

def seed_products():
    print("Dropping existing products table (if any) to recreate with full schema...")
    with engine.begin() as conn:
        conn.execute(text("DROP TABLE IF EXISTS products CASCADE"))
        
    print("Creating all tables from SQLAlchemy models...")
    Base.metadata.create_all(bind=engine)
    
    print(f"Seeding {len(PRODUCT_SNAPSHOT)} products into the database...")
    db = SessionLocal()
    try:
        for p in PRODUCT_SNAPSHOT:
            product = Product(
                id=p["id"],
                sku=p["sku"],
                name=p["name"],
                category=p["category"],
                company=p["company"],
                price=p["price"],
                unit=p["unit"],
                co2_reduction=p["co2_reduction"],
                co2_unit=p["co2_unit"],
                carbon_factor=p["carbon_factor"],
                carbon_factor_unit=p["carbon_factor_unit"],
                carbon_factor_source_id=p["carbon_factor_source_id"],
                carbon_source_name=p["carbon_source_name"],
                carbon_source_version=p["carbon_source_version"],
                carbon_source_priority=p["carbon_source_priority"],
                carbon_estimation_note=p["carbon_estimation_note"],
                cert=p["cert"],
                certification_issuer=p["certification_issuer"],
                certification_registration_no=p["certification_registration_no"],
                certification_valid_from=p["certification_valid_from"],
                certification_valid_until=p["certification_valid_until"],
                verification_status=p["verification_status"],
                verified=p["verified"],
                verification_summary=p["verification_summary"]
            )
            db.merge(product)
        db.commit()
        print(f"Successfully seeded {len(PRODUCT_SNAPSHOT)} products into Supabase!")
    except Exception as e:
        db.rollback()
        print(f"Failed to seed products: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_products()
