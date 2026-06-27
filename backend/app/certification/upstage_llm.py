import json
import os

from openai import OpenAI

from app.certification.schemas import CertificateExtractedData


DEFAULT_UPSTAGE_BASE_URL = "https://api.upstage.ai/v1"
DEFAULT_SOLAR_MODEL = "solar-pro3"

ISSUER_NORMALIZATION = {
    "한국환경산업기술원장": "한국환경산업기술원",
}

CERT_TYPE_NORMALIZATION = {
    "환경표지 인증서": "환경표지",
    "환경표지인증서": "환경표지",
}

CERTIFICATE_RESPONSE_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "certificate_extracted_data",
        "schema": {
            "type": "object",
            "properties": {
                "cert_number": {"type": "string"},
                "issuer": {"type": "string"},
                "cert_type": {"type": "string"},
                "valid_from": {"type": "string"},
                "valid_until": {"type": "string"},
                "product_name": {"type": "string"},
            },
            "required": [
                "cert_number",
                "issuer",
                "cert_type",
                "valid_from",
                "valid_until",
                "product_name",
            ],
            "additionalProperties": False,
        },
    },
}

SYSTEM_PROMPT = """환경표지 인증서에서 다음 6개 필드를 추출하세요.
cert_number, issuer, cert_type, valid_from, valid_until, product_name.
JSON 객체만 반환하세요. 날짜는 반드시 YYYY-MM-DD 형식이어야 합니다.
환경표지 번호 '제 13982 호'는 'EL13982'처럼 EL 접두사 형식으로 변환하세요.
대상제품 'EL321. 화장지'에서는 인증기준 코드를 제거하고 '화장지'만 반환하세요.
별첨 상표명이 여러 개여도 product_name은 첫 페이지의 대상제품명을 사용하세요."""


def parse_certificate_markdown(markdown, api_key=None, model=None, client=None):
    """Document Parse Markdown을 인증 검증용 6개 필드로 구조화합니다."""
    if not markdown or not markdown.strip():
        raise ValueError("Solar Pro3에 전달할 인증서 내용이 비어 있습니다.")

    if client is None:
        api_key = api_key or os.getenv("UPSTAGE_API_KEY")
        if not api_key:
            raise ValueError("UPSTAGE_API_KEY 환경변수가 필요합니다.")
        client = OpenAI(
            api_key=api_key,
            base_url=os.getenv("UPSTAGE_BASE_URL", DEFAULT_UPSTAGE_BASE_URL),
        )

    try:
        response = client.chat.completions.create(
            model=model or os.getenv("UPSTAGE_LLM_MODEL", DEFAULT_SOLAR_MODEL),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": markdown},
            ],
            temperature=0,
            stream=False,
            response_format=CERTIFICATE_RESPONSE_FORMAT,
        )
    except Exception as exc:
        raise RuntimeError("Upstage Solar Pro3 호출 실패") from exc

    content = response.choices[0].message.content
    if not content:
        raise ValueError("Solar Pro3 응답이 비어 있습니다.")

    data = json.loads(content)
    data["issuer"] = ISSUER_NORMALIZATION.get(data.get("issuer"), data.get("issuer"))
    data["cert_type"] = CERT_TYPE_NORMALIZATION.get(
        data.get("cert_type"),
        data.get("cert_type"),
    )
    return CertificateExtractedData(**data).model_dump()
