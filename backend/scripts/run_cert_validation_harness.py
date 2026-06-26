import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.certification_harness import evaluate_samples, format_evaluation_report, load_validation_samples


def main() -> int:
    samples = load_validation_samples()
    report = evaluate_samples(samples)
    print(format_evaluation_report(report))

    if report["accuracy"] < 1.0:
        print("\n일부 샘플 판정이 예상 결과와 다릅니다. 실패 샘플의 이유를 확인하세요.")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
