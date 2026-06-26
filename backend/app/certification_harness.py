from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parents[1]
SAMPLE_PATH = BACKEND_DIR / "data" / "cert_validation_samples.json"

REQUIRED_FIELDS = ("cert_number", "issuer", "cert_type", "valid_until", "product_name")
NORMAL_RESULT = "정상"


def load_validation_samples(path: Path | None = None) -> list[dict]:
    """OCR/LLM 추출 결과를 흉내 낸 평가 샘플을 읽는다."""
    sample_path = path or SAMPLE_PATH
    with sample_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def _normalize(value: str | None) -> str:
    """기관명과 상품명 비교를 위해 공백을 제거한다."""
    return re.sub(r"\s+", "", value or "")


def _parse_date(value: str) -> date | None:
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def _has_required_fields(extracted: dict) -> bool:
    return all(str(extracted.get(field) or "").strip() for field in REQUIRED_FIELDS)


def _has_valid_cert_number_format(cert_number: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9-]{4,40}", cert_number or ""))


def validate_extracted_certificate(
    extracted: dict,
    registry: dict | None,
    today: date | None = None,
) -> dict:
    """OCR/LLM이 추출한 인증서 JSON을 공개 등록정보 기준값과 비교한다."""
    기준일 = today or date.today()

    if not _has_required_fields(extracted):
        return {
            "result": "필수 항목 누락",
            "reasons": ["인증번호, 발급기관, 인증종류, 만료일, 상품명 중 비어 있는 항목이 있습니다."],
        }

    cert_number = str(extracted["cert_number"]).strip()
    if not _has_valid_cert_number_format(cert_number):
        return {
            "result": "위조 의심",
            "reasons": [f"인증번호 형식이 허용 범위를 벗어났습니다. 추출값: {cert_number}"],
        }

    if not registry:
        return {
            "result": "등록정보 없음",
            "reasons": ["공개 인증 DB 또는 스냅샷 기준 데이터에서 인증번호를 찾지 못했습니다."],
        }

    if cert_number != registry.get("cert_number"):
        return {
            "result": "등록정보 없음",
            "reasons": [
                f"추출 인증번호({cert_number})가 기준 등록번호({registry.get('cert_number')})와 일치하지 않습니다."
            ],
        }

    registry_until = _parse_date(registry.get("valid_until"))
    extracted_until = _parse_date(extracted.get("valid_until"))
    if registry_until is None or extracted_until is None:
        return {
            "result": "필수 항목 누락",
            "reasons": ["인증 만료일을 YYYY-MM-DD 형식으로 해석할 수 없습니다."],
        }

    if registry_until < 기준일 or extracted_until < 기준일:
        return {
            "result": "만료",
            "reasons": [f"인증 유효기간이 만료되었습니다. 기준 만료일: {registry_until.isoformat()}"],
        }

    if registry.get("status") == "REVOKED":
        return {
            "result": "위조 의심",
            "reasons": ["공개 등록정보의 인증 상태가 취소 또는 폐기 상태입니다."],
        }

    if _normalize(extracted.get("issuer")) != _normalize(registry.get("issuer")):
        return {
            "result": "기관 불일치",
            "reasons": [
                f"발급기관이 일치하지 않습니다. 기준: {registry.get('issuer')}, 추출: {extracted.get('issuer')}"
            ],
        }

    if _normalize(extracted.get("cert_type")) != _normalize(registry.get("cert_type")):
        return {
            "result": "위조 의심",
            "reasons": [
                f"인증 종류가 일치하지 않습니다. 기준: {registry.get('cert_type')}, 추출: {extracted.get('cert_type')}"
            ],
        }

    if _normalize(extracted.get("product_name")) != _normalize(registry.get("product_name")):
        return {
            "result": "위조 의심",
            "reasons": [
                f"상품명이 일치하지 않습니다. 기준: {registry.get('product_name')}, 추출: {extracted.get('product_name')}"
            ],
        }

    return {
        "result": NORMAL_RESULT,
        "reasons": ["공개 등록정보와 OCR/LLM 추출값이 일치합니다."],
    }


def _is_anomaly(label: str) -> bool:
    return label != NORMAL_RESULT


def _safe_divide(numerator: int, denominator: int) -> float:
    return numerator / denominator if denominator else 0.0


def evaluate_samples(samples: list[dict] | None = None, today: date | None = None) -> dict:
    """샘플 전체를 평가하고 정확도와 이상징후 탐지 지표를 계산한다."""
    sample_list = samples if samples is not None else load_validation_samples()
    details = []
    정답수 = 0
    tp = fp = fn = tn = 0

    for sample in sample_list:
        validation = validate_extracted_certificate(sample["extracted"], sample.get("registry"), today=today)
        expected = sample["expected_result"]
        predicted = validation["result"]
        correct = expected == predicted
        정답수 += int(correct)

        actual_anomaly = _is_anomaly(expected)
        predicted_anomaly = _is_anomaly(predicted)
        if actual_anomaly and predicted_anomaly:
            tp += 1
        elif not actual_anomaly and predicted_anomaly:
            fp += 1
        elif actual_anomaly and not predicted_anomaly:
            fn += 1
        else:
            tn += 1

        details.append(
            {
                "id": sample["id"],
                "title": sample["title"],
                "expected": expected,
                "predicted": predicted,
                "correct": correct,
                "reasons": validation["reasons"],
            }
        )

    precision = _safe_divide(tp, tp + fp)
    recall = _safe_divide(tp, tp + fn)
    f1 = _safe_divide(2 * precision * recall, precision + recall)

    return {
        "total": len(sample_list),
        "correct": 정답수,
        "accuracy": _safe_divide(정답수, len(sample_list)),
        "anomaly_precision": precision,
        "anomaly_recall": recall,
        "anomaly_f1": f1,
        "confusion": {"TP": tp, "FP": fp, "FN": fn, "TN": tn},
        "details": details,
    }


def _percent(value: float) -> str:
    return f"{value * 100:.1f}%"


def format_evaluation_report(report: dict) -> str:
    """콘솔에서 바로 읽을 수 있는 한글 평가 리포트를 만든다."""
    lines = [
        "=== 인증 검증 하네스 평가 결과 ===",
        f"전체 샘플 수: {report['total']}개",
        f"정답 수: {report['correct']}개",
        f"전체 정확도: {_percent(report['accuracy'])}",
        f"이상징후 Precision: {_percent(report['anomaly_precision'])}",
        f"이상징후 Recall: {_percent(report['anomaly_recall'])}",
        f"이상징후 F1: {_percent(report['anomaly_f1'])}",
        (
            "혼동행렬: "
            f"TP={report['confusion']['TP']}, "
            f"FP={report['confusion']['FP']}, "
            f"FN={report['confusion']['FN']}, "
            f"TN={report['confusion']['TN']}"
        ),
        "",
        "[샘플별 판정 결과]",
    ]

    for detail in report["details"]:
        status = "성공" if detail["correct"] else "실패"
        lines.append(
            f"- {detail['id']} | {detail['title']} | 예상={detail['expected']} | "
            f"판정={detail['predicted']} | {status}"
        )
        for reason in detail["reasons"]:
            lines.append(f"  - 이유: {reason}")

    return "\n".join(lines)
