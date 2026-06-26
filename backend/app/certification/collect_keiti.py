import os

from app.certification.seed_mock import seed_mock_certifications

try:
    from dotenv import load_dotenv
except ModuleNotFoundError:
    load_dotenv = None

if load_dotenv:
    load_dotenv()


def collect_from_keiti(api_key: str | None = None, seed_mock=seed_mock_certifications) -> dict:
    api_key = api_key if api_key is not None else os.getenv("DATA_GO_KR_API_KEY")

    if not api_key or api_key == "your-data-go-kr-api-key":
        seed_mock()
        return {
            "source": "mock",
            "message": "DATA_GO_KR_API_KEY가 없어 Mock 인증 데이터를 적재했습니다.",
        }

    # 실제 KEITI/data.go.kr 엔드포인트가 확정되기 전까지는 Mock 적재를 안전한 기본값으로 둡니다.
    seed_mock()
    return {
        "source": "mock",
        "message": "공공데이터 API 수집 구현 전이므로 Mock 인증 데이터를 적재했습니다.",
    }


if __name__ == "__main__":
    result = collect_from_keiti()
    print(result["message"])
