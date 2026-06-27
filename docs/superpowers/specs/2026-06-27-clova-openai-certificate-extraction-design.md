# Clova OCR 및 OpenAI 인증서 추출 설계

## 목적

인증서 PDF를 Clova OCR로 문자화하고 OpenAI Structured Outputs로 고정된 6개 필드 JSON을 생성한다. 단위 테스트는 실제 API 키와 네트워크 호출 없이 실행한다.

## 처리 흐름

1. `extract(pdf_path)`가 인증서 PDF 경로를 받는다.
2. Clova General OCR 어댑터가 PDF를 전송하고 페이지별 인식 텍스트를 하나로 합친다.
3. OpenAI LLM 파서가 OCR 텍스트를 `CertificateExtractedData` 구조로 변환한다.
4. Pydantic이 필수 필드와 `YYYY-MM-DD` 날짜 형식을 검증한다.
5. 검증된 사전 데이터를 반환한다.

## 인터페이스

최종 결과 필드는 변경하지 않는다.

```json
{
  "cert_number": "EL13982",
  "issuer": "한국환경산업기술원",
  "cert_type": "환경표지",
  "valid_from": "2024-06-30",
  "valid_until": "2027-06-29",
  "product_name": "화장지"
}
```

- `제 13982 호`는 인증 마스터 DB 형식에 맞춰 `EL13982`로 정규화한다.
- `EL321. 화장지`는 인증기준 코드를 제거하여 `화장지`로 반환한다.
- 별첨 상표명이 여러 개여도 단일 계약의 `product_name`에는 첫 페이지의 대상제품명을 사용한다.

## 모듈 경계

- `clova_ocr.py`: PDF 요청 생성, `X-OCR-SECRET` 인증, OCR 응답의 텍스트 병합을 담당한다.
- `llm_parser.py`: OCR 텍스트와 프롬프트를 OpenAI에 전달하고 Pydantic 구조 결과를 반환한다.
- `extract.py`: OCR과 LLM 단계를 순서대로 연결하며 외부 클라이언트를 주입할 수 있게 한다.
- `schemas.py`: 임태규 `validate()` 입력 계약인 6개 필드와 날짜 형식을 유지한다.

## 환경설정

- `CLOVA_OCR_API_URL`: Clova OCR Builder에서 생성한 Invoke URL
- `CLOVA_OCR_SECRET`: Clova OCR Client Secret
- `OPENAI_API_KEY`: OpenAI API 인증키
- `OPENAI_MODEL`: 기본값 `gpt-4o-mini`, 환경변수로 교체 가능

비밀값은 코드, `.env.example`, 로그에 기록하지 않는다.

## 오류 처리

- PDF가 없으면 `FileNotFoundError`를 반환한다.
- 필수 환경변수가 없으면 누락된 변수명을 포함한 한국어 설정 오류를 반환한다.
- Clova 또는 OpenAI 호출 실패 시 단계명과 상태를 포함하되 비밀키와 전체 인증서 텍스트는 출력하지 않는다.
- OCR 결과가 비어 있거나 LLM 구조 결과가 없으면 명확한 한국어 오류를 반환한다.
- 구조 결과가 계약과 다르면 Pydantic 검증 오류를 유지한다.

## 테스트 전략

### 기본 단위 테스트

- 실제 API 키를 읽거나 네트워크를 호출하지 않는다.
- 가짜 Clova 응답으로 페이지별 텍스트 병합을 검증한다.
- 가짜 OpenAI 응답으로 6개 필드 구조화를 검증한다.
- 가짜 OCR 및 LLM 함수를 주입하여 `extract()` 전체 흐름을 검증한다.
- 누락 설정, 빈 OCR, 잘못된 날짜와 같은 실패 경로를 검증한다.

### 선택 통합 테스트

- `CLOVA_OCR_API_URL`, `CLOVA_OCR_SECRET`, `OPENAI_API_KEY`가 모두 있을 때만 실행한다.
- 키가 없으면 실패하지 않고 건너뛴다.
- `tmp/pdfs/environment_label_cert_13982.pdf`를 사용해 예상 JSON과 비교한다.

## 완료 기준

- 키가 없는 환경에서 모든 단위 테스트가 통과한다.
- 테스트 중 외부 API 호출이 발생하지 않는다.
- 실제 API 호출 경계가 독립 모듈로 분리된다.
- 최종 출력이 `CertificateExtractedData` 6개 필드를 정확히 만족한다.
