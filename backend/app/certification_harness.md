# 인증 검증 하네스

이 하네스는 실제 OCR/LLM API를 호출하지 않고도 인증 검증 로직을 반복 평가하기 위한 장치입니다.

## 목적

- 정상, 만료, 기관 불일치, 등록정보 없음, 필수 항목 누락, 위조 의심 샘플을 고정 데이터로 관리합니다.
- OCR/LLM이 반환할 구조화 JSON을 미리 정의합니다.
- 예상 결과와 실제 검증 결과를 비교합니다.
- 전체 정확도, 이상징후 Precision, Recall, F1을 한글 리포트로 출력합니다.

## 입력 데이터

샘플 파일:

`backend/data/cert_validation_samples.json`

각 샘플은 아래 구조를 가집니다.

```json
{
  "id": "sample-valid-001",
  "title": "정상 환경표지 인증서",
  "expected_result": "정상",
  "registry": {
    "cert_number": "EL-2026-0001",
    "issuer": "한국환경산업기술원",
    "cert_type": "환경표지",
    "valid_until": "2028-12-31",
    "product_name": "재생 복사용지 A4",
    "status": "VALID"
  },
  "extracted": {
    "cert_number": "EL-2026-0001",
    "issuer": "한국환경산업기술원",
    "cert_type": "환경표지",
    "valid_until": "2028-12-31",
    "product_name": "재생 복사용지 A4"
  }
}
```

- `registry`: 공개 인증 DB 또는 스냅샷 기준값입니다.
- `extracted`: OCR/LLM이 추출했다고 가정한 값입니다.
- `expected_result`: 평가용 정답 라벨입니다.

## 실행 방법

```powershell
python backend\scripts\run_cert_validation_harness.py
```

Codex 번들 Python을 사용할 경우:

```powershell
& 'C:\Users\방정우\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' backend\scripts\run_cert_validation_harness.py
```

## 판정 결과

현재 하네스는 다음 결과를 반환합니다.

- `정상`
- `만료`
- `기관 불일치`
- `등록정보 없음`
- `필수 항목 누락`
- `위조 의심`

## 다음 단계

실제 OCR/LLM 연동 시에는 OCR/LLM 결과를 `extracted`와 같은 JSON 구조로 변환한 뒤 `validate_extracted_certificate()`에 전달하면 됩니다.  
하네스 자체는 외부 API 호출 없이 유지해서, 회귀 테스트와 품질 평가 기준으로 사용합니다.
