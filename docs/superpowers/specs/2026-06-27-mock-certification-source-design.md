# Mock 인증 데이터 강제 모드 설계

## 목적

KEITI 공공데이터 API가 502 오류로 불안정한 동안 외부 API 응답을 기다리지 않고 Mock 인증 데이터 20건으로 인증 검증 개발을 계속한다.

## 동작 방식

- `CERTIFICATION_DATA_SOURCE=mock`이면 KEITI API를 호출하지 않고 Mock 데이터를 즉시 Supabase에 적재한다.
- `CERTIFICATION_DATA_SOURCE=api`이면 KEITI API를 호출한다.
- API 호출에 실패하면 기존 동작을 유지하여 Mock 데이터로 대체한다.
- 설정값을 생략하면 기존 호환성을 위해 `api` 모드로 동작한다.

## 변경 범위

- `collect_keiti.py`: 데이터 소스 설정을 읽고 Mock 강제 모드를 분기한다.
- `.env.example`: `CERTIFICATION_DATA_SOURCE` 사용 예시와 한글 설명을 추가한다.
- 수집기 테스트: Mock 모드에서 API가 호출되지 않고 Mock 적재가 실행되는지 검증한다.

## 오류 처리

- 지원하지 않는 데이터 소스 값은 조용히 무시하지 않고 명확한 오류로 처리한다.
- API 모드의 기존 실패 사유와 Mock 대체 메시지는 유지한다.

## 완료 기준

- Mock 모드 실행 시 네트워크 호출 없이 Mock 인증 데이터가 적재된다.
- API 모드 및 기존 fallback 테스트가 함께 통과한다.
- 모든 콘솔 메시지와 환경설정 설명은 한국어로 제공한다.
