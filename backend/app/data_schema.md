# Greens 데이터·AI 파이프라인 MVP 스키마

이 문서는 방정우 담당 범위인 상품·인증·탄소계수 데이터 기반의 MVP 계약을 정리합니다.

## 상품 스냅샷

`app.data_foundation.PRODUCT_SNAPSHOT`은 MVP 카탈로그 seed의 기준 데이터입니다.  
상품 카탈로그, 탄소계산기, 인증 검증, Scope 3 리포트가 모두 이 데이터를 기준으로 연결됩니다.

필수 필드:

- `id`: 상품 고유 숫자 ID.
- `sku`: 상품 코드.
- `name`: 상품명.
- `category`: 조달 카테고리.
- `company`: 공급사 또는 샘플 공급사명.
- `price`: B2B 단가, 원화 기준.
- `unit`: 구매 단위.
- `co2_reduction`: 단위당 탄소 감축량.
- `co2_unit`: 탄소 감축량 표시 단위.
- `carbon_factor`: 탄소계산기에 적용하는 계산 계수.
- `carbon_factor_unit`: 탄소계수 표시 단위.
- `carbon_factor_source_id`: 탄소계수 출처 ID.
- `carbon_source_name`: 화면에 표시할 출처명.
- `carbon_source_version`: 계산기와 리포트에 표시할 출처 버전.
- `carbon_source_priority`: 출처 적용 우선순위. 숫자가 낮을수록 우선 적용합니다.
- `carbon_estimation_note`: 해당 탄소계수를 적용한 이유.
- `cert`: 인증 종류.
- `certification_issuer`: 예상 발급기관.
- `certification_registration_no`: 인증번호 또는 등록번호.
- `certification_valid_from`: 인증 시작일.
- `certification_valid_until`: 인증 만료일.
- `verification_status`: `valid`, `expired`, `suspicious`, `missing_registration`, `demo_unverified` 중 하나.
- `verified`: 카탈로그 표시용 검증 여부.
- `verification_summary`: 화면에 표시할 짧은 검증 요약.

## 탄소계수 출처 우선순위

1. `keiti-cert-snapshot-2026-06`: KEITI 인증 기반 상품·인증 출처.
2. `me-lca-proxy-2026-06`: 환경부 LCA 대체계수.
3. `defra-conversion-factors-2026`: 공개 전환계수 샘플.
4. `greens-demo-lca-v1`: MVP 데모용 내부 추정치.

## API 계약

`GET /api/products`와 `GET /api/products/{product_id}`는 기존 상품 필드에 더해 인증정보와 탄소 출처 필드를 함께 반환합니다.

`GET /api/carbon/simulate`는 기존 계산 결과에 더해 아래 형태의 `carbonData`를 반환합니다.

```json
{
  "carbonData": {
    "factor": 6.4,
    "unit": "kgCO2e/개 감축",
    "sourceId": "keiti-cert-snapshot-2026-06",
    "sourceName": "KEITI 녹색제품 인증 스냅샷",
    "sourceVersion": "2026.06",
    "sourcePriority": 1,
    "estimationNote": "KEITI 녹색제품 인증 스냅샷 기준 MVP 추정치"
  }
}
```

## MVP 주의사항

- 현재 탄소값은 MVP seed 또는 대체계수입니다. 법적 효력이나 회계감사 수준의 최종 LCA 값이 아닙니다.
- AI 인증 검증은 `verification_status`를 평가 라벨로 사용합니다. 이 값이 자동 최종 판정이라는 뜻은 아닙니다.
- 다음 단계에서 공개 API 동기화, OCR, LLM 파싱 결과가 이 데이터셋을 보강하거나 대체할 수 있습니다.
