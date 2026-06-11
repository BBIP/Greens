import os

import requests
from dotenv import load_dotenv

from app.certification.seed_mock import seed_mock_certifications

load_dotenv()


def collect_from_keiti():
    api_key = os.getenv("DATA_GO_KR_API_KEY")

    if not api_key or api_key == "your-data-go-kr-api-key":
        print("DATA_GO_KR_API_KEY is not set. Fallback to mock data.")
        seed_mock_certifications()
        return

    # TODO:
    # data.go.kr API 승인 후 실제 KEITI/녹색제품 API endpoint 연결
    # 현재 단계에서는 API 키 승인 지연 상황을 고려하여 mock fallback만 제공
    print("DATA_GO_KR_API_KEY found.")
    print("KEITI API endpoint is not implemented yet. Fallback to mock data.")
    seed_mock_certifications()


if __name__ == "__main__":
    collect_from_keiti()