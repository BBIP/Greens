# Upstage 인증서 추출 파이프라인 설계

## 목적

인증서 PDF를 Upstage Document Parse로 문자화하고 Solar Pro3로 고정된 6개 필드 JSON을 생성한다. 단위 테스트는 실제 API 키와 네트워크 호출 없이 실행한다.

## 처리 흐름

1. `extract(pdf_path)`가 인증서 PDF 경로를 받는다.
2. Upstage Document Parse 어댑터가 PDF를 전송하고 응답의 `content.markdown`을 반환한다.
3. Solar Pro3 파서가 JSON Schema에 맞춰 문서 내용을 인증서 JSON으로 변환한다.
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

- `upstage_document.py`: PDF 요청 생성, Bearer 인증, Document Parse 응답의 Markdown 추출을 담당한다.
- `upstage_llm.py`: Markdown과 프롬프트를 Solar Pro3에 전달하고 JSON Schema 응답을 파싱한다.
- `extract.py`: Document Parse와 Solar 단계를 순서대로 연결하며 외부 함수를 주입할 수 있게 한다.
- `schemas.py`: 임태규 `validate()` 입력 계약인 6개 필드와 날짜 형식을 유지한다.

## API 계약

### Document Parse

- URL: `https://api.upstage.ai/v1/document-digitization`
- 인증: `Authorization: Bearer <UPSTAGE_API_KEY>`
- 전송: `multipart/form-data`
- 필드: `document`, `model=document-parse`, `ocr=force`, `output_formats=['markdown']`
- 사용 결과: `content.markdown`

### Solar Pro3

- Base URL: `https://api.upstage.ai/v1`
- Endpoint: `/chat/completions`
- 모델: `solar-pro3`
- OpenAI 호환 Chat Completions 클라이언트를 사용한다.
- `response_format.type=json_schema`로 6개 필드와 추가 필드 금지를 요청한다.
- Solar Pro3의 JSON Schema 호환성은 실제 API 키 통합 테스트에서 최종 확인한다.
- 응답 JSON을 다시 Pydantic으로 검증하여 날짜 형식까지 확인한다.
- `https://api.upstage.ai/v2`의 Files API는 파일 업로드 전용이므로 이번 MVP 범위에서 사용하지 않는다.

## 환경설정

```dotenv
UPSTAGE_API_KEY=your-upstage-api-key
UPSTAGE_DOCUMENT_PARSE_URL=https://api.upstage.ai/v1/document-digitization
UPSTAGE_BASE_URL=https://api.upstage.ai/v1
UPSTAGE_LLM_MODEL=solar-pro3
```

비밀값은 코드, `.env.example`, 로그에 기록하지 않는다.

## 오류 처리

- PDF가 없으면 `FileNotFoundError`를 반환한다.
- 필수 환경변수가 없으면 누락된 변수명을 포함한 한국어 설정 오류를 반환한다.
- Document Parse 또는 Solar Pro3 호출 실패 시 단계명과 상태를 포함하되 API 키와 전체 문서 내용은 출력하지 않는다.
- Document Parse의 Markdown이나 Solar Pro3 응답이 비어 있으면 명확한 한국어 오류를 반환한다.
- Solar 응답이 JSON이 아니거나 계약과 다르면 JSON 또는 Pydantic 검증 오류를 반환한다.

## 테스트 전략

### 기본 단위 테스트

- 실제 API 키를 읽거나 네트워크를 호출하지 않는다.
- 가짜 Document Parse 응답으로 `content.markdown` 추출을 검증한다.
- 가짜 Solar 응답으로 JSON Schema 요청과 6개 필드 JSON 파싱을 검증한다.
- 가짜 Document Parse 및 Solar 함수를 주입하여 `extract()` 전체 흐름을 검증한다.
- 파일 없음, 빈 Markdown, 잘못된 JSON, 잘못된 날짜와 같은 실패 경로를 검증한다.

### 선택 통합 테스트

- `UPSTAGE_API_KEY`가 있을 때만 실행한다.
- 키가 없으면 실패하지 않고 건너뛴다.
- `tmp/pdfs/environment_label_cert_13982.pdf`를 사용해 예상 JSON과 비교한다.

## 완료 기준

- 키가 없는 환경에서 모든 단위 테스트가 통과한다.
- 단위 테스트 중 외부 API 호출이 발생하지 않는다.
- 실제 API 호출 경계가 독립 모듈로 분리된다.
- 최종 출력이 `CertificateExtractedData` 6개 필드를 정확히 만족한다.
