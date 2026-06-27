# Supabase 인증정보 교차 검증 설계

## 목적

Upstage 파이프라인이 인증서 PDF에서 추출한 6개 필드를 Supabase `certifications` 기준정보와 비교하여 정상, 만료, 기관 불일치, 등록정보 없음 등의 판정 결과를 반환한다.

## 처리 흐름

1. `extract(pdf_path)`가 PDF를 정형 JSON으로 변환한다.
2. 추출된 `cert_number`로 Supabase `certifications` 테이블을 조회한다.
3. 조회 결과를 기존 `validate_extracted_certificate()`에 전달한다.
4. 추출값, 기준값, 판정 결과를 하나의 응답으로 반환한다.

```text
PDF
→ Upstage Document Parse
→ Solar Pro3
→ 6개 필드 JSON
→ Supabase 인증번호 조회
→ 이상징후 판정
```

## 결과 계약

```json
{
  "extracted": {
    "cert_number": "EL13982",
    "issuer": "한국환경산업기술원",
    "cert_type": "환경표지",
    "valid_from": "2024-06-30",
    "valid_until": "2027-06-29",
    "product_name": "화장지"
  },
  "registry": {
    "cert_number": "EL13982",
    "issuer": "한국환경산업기술원",
    "cert_type": "환경표지",
    "valid_from": "2024-06-30",
    "valid_until": "2027-06-29",
    "product_name": "화장지",
    "status": "VALID"
  },
  "validation": {
    "result": "정상",
    "reasons": ["공개 등록정보와 OCR/LLM 추출값이 일치합니다."]
  }
}
```

## 기준 데이터 추가

공개된 실제 환경표지 인증서 샘플을 기준정보에 추가한다.

```json
{
  "cert_number": "EL13982",
  "issuer": "한국환경산업기술원",
  "cert_type": "환경표지",
  "valid_from": "2024-06-30",
  "valid_until": "2027-06-29",
  "product_name": "화장지",
  "status": "VALID"
}
```

`seed_mock_certifications()`의 기존 upsert 동작을 사용하므로 여러 번 실행해도 중복 행이 생성되지 않는다.

## 모듈 경계

- `registry.py`: 인증번호로 Supabase 기준정보를 한 건 조회하고 날짜를 ISO 문자열로 변환한다.
- `verification_pipeline.py`: 추출, 기준정보 조회, 기존 검증 함수를 순서대로 연결한다.
- `certification_harness.py`: 기존 순수 판정 로직을 변경 없이 재사용한다.
- `seed_mock.py`: `EL13982` 기준정보를 추가한다.

DB 세션 팩토리는 함수 인자로 주입할 수 있게 한다. 단위 테스트에서는 가짜 세션을 사용하고, 실제 실행 시에만 `SessionLocal`을 지연 import하여 환경변수와 DB 연결에 의존한다.

## 판정 규칙

기존 하네스의 우선순위를 유지한다.

1. 필수 항목 누락
2. 인증번호 형식 오류
3. 등록정보 없음
4. 인증 만료
5. 취소 또는 폐기 상태
6. 발급기관 불일치
7. 인증유형 불일치
8. 상품명 불일치
9. 모든 조건 일치 시 정상

## 오류 처리

- 인증번호 조회 결과가 없으면 `registry`를 `null`로 반환하고 `등록정보 없음`으로 판정한다.
- DB 연결 또는 쿼리 실패는 미등록으로 숨기지 않고 `인증 기준정보 조회 실패` 오류로 구분한다.
- API 키, DB URL, 인증서 전체 원문은 오류 메시지나 로그에 포함하지 않는다.
- DB의 `DATE` 값은 검증 함수에 전달하기 전에 `YYYY-MM-DD` 문자열로 변환한다.

## 테스트 전략

### 단위 테스트

- Mock 기준정보에 `EL13982`가 포함되고 계약을 만족하는지 검증한다.
- 가짜 DB 세션으로 기준정보 조회 성공과 미등록을 검증한다.
- DB 예외가 미등록으로 변환되지 않고 조회 오류로 전달되는지 검증한다.
- 가짜 추출기와 기준정보 조회 함수를 사용해 정상, 기관 불일치, 등록정보 없음 판정을 검증한다.
- 단위 테스트에서는 Upstage API와 Supabase를 호출하지 않는다.

### 선택 통합 테스트

- `RUN_SUPABASE_INTEGRATION=1`일 때 `EL13982` upsert와 조회를 실제 Supabase에서 검증한다.
- `RUN_CERTIFICATION_E2E=1`일 때 실제 PDF를 Upstage로 추출하고 Supabase와 비교하여 `정상` 판정을 검증한다.
- 실행 플래그나 필요한 비밀값이 없으면 테스트를 실패시키지 않고 건너뛴다.

## 완료 기준

- 모든 단위 테스트가 외부 호출 없이 통과한다.
- 실제 Supabase에 `EL13982` 기준정보가 upsert되고 동일하게 조회된다.
- 실제 PDF End-to-End 실행 결과가 `정상`이다.
- 기존 OCR/LLM 및 검증 하네스 테스트에 회귀가 없다.
