import sys
import unittest
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.certification_harness import (
    evaluate_samples,
    format_evaluation_report,
    load_validation_samples,
    validate_extracted_certificate,
)


class CertificationValidationHarnessTest(unittest.TestCase):
    def test_sample_dataset_has_required_cases(self):
        samples = load_validation_samples()
        labels = {sample["expected_result"] for sample in samples}

        self.assertGreaterEqual(len(samples), 6, "평가 샘플은 최소 6개 이상이어야 합니다.")
        self.assertIn("정상", labels)
        self.assertIn("만료", labels)
        self.assertIn("기관 불일치", labels)
        self.assertIn("등록정보 없음", labels)
        self.assertIn("필수 항목 누락", labels)
        self.assertIn("위조 의심", labels)

    def test_validation_detects_each_expected_status(self):
        samples = load_validation_samples()

        for sample in samples:
            result = validate_extracted_certificate(sample["extracted"], sample["registry"])
            self.assertEqual(
                sample["expected_result"],
                result["result"],
                f"{sample['id']} 샘플 판정이 예상과 다릅니다.",
            )
            self.assertTrue(result["reasons"], "판정 이유는 한글 메시지로 제공되어야 합니다.")

    def test_evaluation_metrics_are_calculated(self):
        report = evaluate_samples(load_validation_samples())

        self.assertEqual(report["total"], len(report["details"]))
        self.assertEqual(1.0, report["accuracy"])
        self.assertEqual(1.0, report["anomaly_precision"])
        self.assertEqual(1.0, report["anomaly_recall"])
        self.assertEqual(1.0, report["anomaly_f1"])

    def test_report_output_is_korean_and_readable(self):
        report_text = format_evaluation_report(evaluate_samples(load_validation_samples()))

        self.assertIn("인증 검증 하네스 평가 결과", report_text)
        self.assertIn("전체 정확도", report_text)
        self.assertIn("이상징후 F1", report_text)
        self.assertIn("샘플별 판정 결과", report_text)


if __name__ == "__main__":
    unittest.main()
