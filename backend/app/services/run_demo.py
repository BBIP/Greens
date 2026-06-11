import datetime
import sys
import os

# Adjust path to find the backend app package
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.database import engine, Base, SessionLocal
from app.models import Certification
from app.services.validation_engine import validate_certificate, MOCK_CERTIFICATIONS, MOCK_EXTRACTED_JSONS
from app.services.evaluation import run_evaluation

def seed_database():
    """Creates database tables and seeds the certifications table with mock data."""
    print("=== [1] DB Initialization & Seeding ===")
    
    # 1. Create tables
    try:
        Base.metadata.create_all(bind=engine)
        print("Database tables created successfully (SQLite/PostgreSQL).")
    except Exception as e:
        print(f"Failed to create database tables: {str(e)}")
        print("Continuing in fallback mode...")
        return False

    # 2. Seed certifications
    db = SessionLocal()
    try:
        seeded_count = 0
        for item in MOCK_CERTIFICATIONS:
            # Check if record already exists
            existing = db.query(Certification).filter(Certification.cert_number == item["cert_number"]).first()
            
            # Parse dates
            valid_from_date = datetime.datetime.strptime(item["valid_from"], "%Y-%m-%d").date()
            valid_until_date = datetime.datetime.strptime(item["valid_until"], "%Y-%m-%d").date()
            
            if not existing:
                cert = Certification(
                    cert_number=item["cert_number"],
                    issuer=item["issuer"],
                    cert_type=item["cert_type"],
                    valid_from=valid_from_date,
                    valid_until=valid_until_date,
                    product_name=item["product_name"],
                    status=item["status"]
                )
                db.add(cert)
                seeded_count += 1
            else:
                # Update details if already present
                existing.issuer = item["issuer"]
                existing.cert_type = item["cert_type"]
                existing.valid_from = valid_from_date
                existing.valid_until = valid_until_date
                existing.product_name = item["product_name"]
                existing.status = item["status"]
                
        db.commit()
        print(f"Seeded {seeded_count} new certifications into the database. Total records synced: {len(MOCK_CERTIFICATIONS)}.")
        return True
    except Exception as e:
        db.rollback()
        print(f"Database seeding failed: {str(e)}")
        print("Proceeding using the memory-based fallback...")
        return False
    finally:
        db.close()

def run_validation_demo(db_connected: bool):
    """Runs verification engine for the 10 mock JSON extraction outputs."""
    print("\n=== [2] Certification Validation Runs ===")
    print(f"Running mode: {'[DB Connected]' if db_connected else '[DB Disconnected - Local Fallback]'}")
    
    db = SessionLocal() if db_connected else None
    today = datetime.date(2026, 6, 7) # Using fixed current date for demo consistency
    
    print("-" * 110)
    print(f"{'No.':<4} | {'Cert Number':<16} | {'Issuer':<15} | {'Result':<12} | {'Reason/Summary'}")
    print("-" * 110)
    
    for idx, cert_json in enumerate(MOCK_EXTRACTED_JSONS, 1):
        try:
            res = validate_certificate(cert_json, db_session=db, today=today)
            cert_no = cert_json.get('cert_number') or "<MISSING>"
            issuer = cert_json.get('issuer') or "<MISSING>"
            
            # Print row with alignment
            # Truncate issuer if too long for tabular view
            issuer_disp = issuer[:12] + ".." if len(issuer) > 12 else issuer
            reason_disp = ", ".join(res["reasons"])
            print(f"{idx:<4} | {cert_no:<16} | {issuer_disp:<15} | {res['result']:<12} | {reason_disp}")
        except Exception as e:
            print(f"{idx:<4} | Error executing validation: {str(e)}")
            
    print("-" * 110)
    if db:
        db.close()

def run_evaluation_metrics():
    """Runs evaluation script and prints precision and recall table."""
    print("\n=== [3] Performance Evaluation Report ===")
    today = datetime.date(2026, 6, 7)
    report = run_evaluation(today=today)
    
    bm = report["binary_metrics"]
    print("--------------------------------------------------")
    print("Binary Classification Metrics (Anomaly Detection)")
    print("--------------------------------------------------")
    print(f"Accuracy:  {bm['accuracy']:.2%} ({bm['TP'] + bm['TN']}/{report['total_samples']})")
    print(f"Precision: {bm['precision']:.2%} (True Positive / Predicted Positive)")
    print(f"Recall:    {bm['recall']:.2%} (True Positive / Actual Positive)")
    print(f"F1-Score:  {bm['f1_score']:.2%}")
    print("-" * 50)
    print(f"Confusion Matrix Details:")
    print(f" - True Positives  (TP - Anomalies correctly flagged): {bm['TP']}")
    print(f" - False Positives (FP - Normal wrongly flagged as anomaly): {bm['FP']}")
    print(f" - False Negatives (FN - Anomalies missed as normal): {bm['FN']}")
    print(f" - True Negatives  (TN - Normal correctly approved): {bm['TN']}")
    print("-" * 50)
    
    print("\nClass-wise Metrics Breakdown:")
    print("--------------------------------------------------")
    print(f"{'Class Status':<12} | {'Precision':<10} | {'Recall':<10} | {'F1-Score':<10}")
    print("--------------------------------------------------")
    for cname, cmetrics in report["class_wise_metrics"].items():
        print(f"{cname:<12} | {cmetrics['precision']:<10.2%} | {cmetrics['recall']:<10.2%} | {cmetrics['f1']:<10.2%}")
    print("--------------------------------------------------")

if __name__ == "__main__":
    print("=" * 60)
    print(" Greens Certification Validation & Evaluation Demo ")
    print("=" * 60)
    
    db_connected = seed_database()
    run_validation_demo(db_connected)
    run_evaluation_metrics()
    
    print("\nDemo execution complete.")
