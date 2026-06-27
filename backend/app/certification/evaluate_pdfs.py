import os
import sys
from datetime import date
from pathlib import Path

# Windows 콘솔에서 한글 및 이모지 출력 시 발생하는 cp949 인코딩 오류 방지
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# sys.path 설정하여 app 모듈 임포트 가능하도록 조정
ROOT_DIR = Path(__file__).resolve().parents[3]
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from dotenv import load_dotenv
load_dotenv(BACKEND_DIR / ".env")

from app.certification.seed_mock import seed_mock_certifications
from app.certification.verification_pipeline import verify_pdf_certificate

# 평가에 사용될 기준 날짜 (2026-06-27)
EVAL_DATE = date(2026, 6, 27)

def run_evaluation():
    # 1. Supabase DB에 Mock 데이터 적재
    print("Seeding mock certifications to Supabase...")
    seed_mock_certifications()
    print("Database seeding completed.")

    # 2. 평가용 샘플 정의
    pdf_samples_dir = ROOT_DIR / "tmp" / "pdfs" / "eval_samples"
    
    samples = [
        {
            "pdf_path": pdf_samples_dir / "normal_cert.pdf",
            "expected_result": "정상",
            "description": "정상 환경표지 인증서"
        },
        {
            "pdf_path": pdf_samples_dir / "expired_cert.pdf",
            "expected_result": "만료",
            "description": "만료된 환경표지 인증서"
        },
        {
            "pdf_path": pdf_samples_dir / "revoked_cert.pdf",
            "expected_result": "위조 의심",
            "description": "인증 취소 상태인 인증서"
        },
        {
            "pdf_path": pdf_samples_dir / "issuer_mismatch_cert.pdf",
            "expected_result": "기관 불일치",
            "description": "발급기관 불일치 인증서"
        },
        {
            "pdf_path": pdf_samples_dir / "unregistered_cert.pdf",
            "expected_result": "등록정보 없음",
            "description": "DB에 등록되지 않은 인증서"
        },
        {
            "pdf_path": pdf_samples_dir / "suspicious_format_cert.pdf",
            "expected_result": "위조 의심",
            "description": "인증번호 포맷 규칙 불일치"
        }
    ]

    print("\nStarting evaluation of PDF certificate samples...")
    results = []
    exact_matches = 0

    # 이상징후 이진 분류 성능 계산용 변수 (정상 = Negative, 이상징후[만료, 위조의심, 기관불일치, 등록정보없음] = Positive)
    tp = fp = fn = tn = 0

    for sample in samples:
        path = sample["pdf_path"]
        expected = sample["expected_result"]
        
        if not path.exists():
            print(f"Error: Sample file not found at {path}. Run generate_eval_pdfs.py first.")
            continue
        
        # 실제 파이프라인 구동 (Upstage OCR + Solar Pro3 + DB 교차검증)
        print(f"Evaluating: {path.name} ({sample['description']})...")
        output = verify_pdf_certificate(str(path), today=EVAL_DATE)
        predicted = output["validation"]["result"]
        reasons = ", ".join(output["validation"]["reasons"])
        
        # 정확히 일치하는지 여부
        is_exact_match = (expected == predicted)
        if is_exact_match:
            exact_matches += 1
            
        # 이진 분류 지표 산출
        actual_anomaly = (expected != "정상")
        predicted_anomaly = (predicted != "정상")
        
        if actual_anomaly and predicted_anomaly:
            tp += 1
        elif not actual_anomaly and predicted_anomaly:
            fp += 1
        elif actual_anomaly and not predicted_anomaly:
            fn += 1
        else:
            tn += 1

        results.append({
            "name": path.name,
            "description": sample["description"],
            "expected": expected,
            "predicted": predicted,
            "match": is_exact_match,
            "reasons": reasons
        })

    # 지표 연산
    total = len(samples)
    accuracy = exact_matches / total if total else 0
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

    # 리포트 생성
    report = []
    report.append("# PDF 인증서 교차 검증 파이프라인 평가 리포트")
    report.append(f"\n- **평가 일시**: {date.today().isoformat()}")
    report.append(f"- **검증 기준일 (Today)**: {EVAL_DATE.isoformat()}")
    report.append(f"- **평가 대상 수**: {total}개")
    
    report.append("\n## 1. 평가 요약 지표 (Evaluation Metrics)")
    report.append(f"- **정밀도 (Class Match Accuracy)**: `{accuracy:.1%}` (총 {total}개 중 {exact_matches}개 클래스 일치)")
    report.append(f"- **이상징후 탐지 Precision**: `{precision:.1%}`")
    report.append(f"- **이상징후 탐지 Recall**: `{recall:.1%}`")
    report.append(f"- **이상징후 탐지 F1-Score**: `{f1:.1%}`")
    report.append(f"- **혼동 행렬 (Confusion Matrix)**: `TP={tp}, FP={fp}, FN={fn}, TN={tn}`")
    
    report.append("\n## 2. 샘플별 상세 결과 (Detailed Results)")
    report.append("| 파일명 | 설명 | 기댓값 | 판정 결과 | 일치 여부 | 상세 사유 |")
    report.append("| :--- | :--- | :--- | :--- | :---: | :--- |")
    for r in results:
        match_symbol = "✅" if r["match"] else "❌"
        report.append(f"| {r['name']} | {r['description']} | {r['expected']} | {r['predicted']} | {match_symbol} | {r['reasons']} |")

    report_content = "\n".join(report)
    
    # 3. 마크다운 파일로 저장
    report_file_path = ROOT_DIR / "docs" / "superpowers" / "specs" / "2026-06-27-pdf-validation-evaluation-report.md"
    report_file_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_file_path, "w", encoding="utf-8") as f:
        f.write(report_content)
        
    print(f"\nEvaluation completed. Report saved to: {report_file_path}")
    print("\n" + report_content)

if __name__ == "__main__":
    run_evaluation()
