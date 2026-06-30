from __future__ import annotations

from datetime import date


# 탄소계수는 출처 신뢰도 순서대로 적용한다.
# priority 값이 낮을수록 우선 적용되는 출처다.
CARBON_SOURCE_REGISTRY = [
    {
        "id": "keiti-cert-snapshot-2026-06",
        "name": "KEITI 녹색제품 인증 스냅샷",
        "publisher": "한국환경산업기술원",
        "version": "2026.06",
        "retrieved_at": "2026-06-24",
        "url": "https://www.greenproduct.go.kr/",
        "priority": 1,
        "note": "국내 인증 기반 상품 데이터에 가장 우선 적용하는 출처입니다.",
    },
    {
        "id": "me-lca-proxy-2026-06",
        "name": "환경부 LCA 대체계수",
        "publisher": "환경부",
        "version": "2026.06-proxy",
        "retrieved_at": "2026-06-24",
        "url": "https://www.me.go.kr/",
        "priority": 2,
        "note": "상품 단위 계수가 없을 때 카테고리 기준으로 적용하는 MVP 대체계수입니다.",
    },
    {
        "id": "defra-conversion-factors-2026",
        "name": "영국 정부 온실가스 전환계수",
        "publisher": "영국 에너지안보·넷제로부",
        "version": "2026",
        "retrieved_at": "2026-06-24",
        "url": "https://www.gov.uk/government/collections/government-conversion-factors-for-company-reporting",
        "priority": 3,
        "note": "국내 상품 단위 계수가 없을 때 참고하는 공개 전환계수 샘플입니다.",
    },
    {
        "id": "greens-demo-lca-v1",
        "name": "Greens MVP 데모 추정계수",
        "publisher": "Greens",
        "version": "2026.06-mvp",
        "retrieved_at": "2026-06-24",
        "url": "internal://greens/lca/mvp-v1",
        "priority": 4,
        "note": "MVP 카탈로그 완성도를 위한 데모 전용 추정치입니다.",
    },
]

SOURCE_BY_ID = {source["id"]: source for source in CARBON_SOURCE_REGISTRY}

# 상품 원천 행은 사람이 검토하기 쉬운 튜플로 유지하고,
# 아래 _build_products()에서 API/DB용 dict 구조로 확장한다.
PRODUCT_ROWS = [
    ("GP-001", "재생 복사용지 A4", "office", "그린페이퍼", 42000, 6.4, "환경표지", "EL-2026-0001", "keiti-cert-snapshot-2026-06"),
    ("GP-002", "무염소 재생 노트", "office", "에코문구", 18000, 2.1, "환경표지", "EL-2026-0002", "keiti-cert-snapshot-2026-06"),
    ("GP-003", "재생지 파일 폴더", "office", "리페이퍼", 26000, 3.7, "녹색제품", "GP-2026-0003", "me-lca-proxy-2026-06"),
    ("GP-004", "식물성 잉크 리필 펜", "office", "에코라이트", 14500, 1.2, "저탄소제품", "LC-2026-0004", "me-lca-proxy-2026-06"),
    ("GP-005", "재생지 대봉투", "office", "세이브페이퍼", 31000, 4.8, "환경표지", "EL-2026-0005", "keiti-cert-snapshot-2026-06"),
    ("GP-006", "친환경 점착 메모지", "office", "그린노트", 9500, 0.9, "환경표지", "EL-DMO-0006", "greens-demo-lca-v1"),
    ("GP-007", "재생 골판지 택배상자", "packaging", "그린패키지", 52000, 9.8, "환경표지", "EL-2026-0007", "keiti-cert-snapshot-2026-06"),
    ("GP-008", "종이 완충재 롤", "packaging", "페이퍼쿠션", 36000, 5.5, "녹색제품", "GP-2026-0008", "defra-conversion-factors-2026"),
    ("GP-009", "PLA 생분해 테이프", "packaging", "바이오실", 27000, 3.3, "환경성적표지", "EPD-2026-0009", "me-lca-proxy-2026-06"),
    ("GP-010", "재사용 물류박스", "packaging", "순환물류", 16800, 12.6, "저탄소제품", "LC-2026-0010", "defra-conversion-factors-2026"),
    ("GP-011", "종이 냉장 배송팩", "packaging", "콜드그린팩", 74000, 7.1, "환경표지", "EL-2026-0011", "defra-conversion-factors-2026"),
    ("GP-012", "수성잉크 종이봉투", "packaging", "에코프린트", 59000, 6.0, "녹색제품", "GP-DMO-0012", "greens-demo-lca-v1"),
    ("GP-013", "고농축 다목적 세제", "cleaning", "클린그린", 23000, 4.4, "환경표지", "EL-2026-0013", "keiti-cert-snapshot-2026-06"),
    ("GP-014", "리필형 손세정제", "cleaning", "퓨어리필", 19500, 2.9, "환경표지", "EL-2026-0014", "defra-conversion-factors-2026"),
    ("GP-015", "재생 원단 산업용 와이퍼", "cleaning", "리텍스타일", 48000, 8.2, "GR", "GR-2026-0015", "defra-conversion-factors-2026"),
    ("GP-016", "무형광 재생 화장지", "cleaning", "그린티슈", 65000, 10.5, "환경표지", "EL-2026-0016", "keiti-cert-snapshot-2026-06"),
    ("GP-017", "생분해 음식물 봉투", "cleaning", "바이오백", 33000, 3.6, "환경성적표지", "EPD-2026-0017", "me-lca-proxy-2026-06"),
    ("GP-018", "농축 섬유유연제 리필팩", "cleaning", "에코케어", 28000, 2.7, "환경표지", "EL-DMO-0018", "greens-demo-lca-v1"),
    ("GP-019", "사탕수수 펄프 식판", "food_service", "바가스웨어", 44000, 6.9, "환경성적표지", "EPD-2026-0019", "me-lca-proxy-2026-06"),
    ("GP-020", "PLA 투명 컵", "food_service", "바이오컵", 39000, 4.5, "저탄소제품", "LC-2026-0020", "defra-conversion-factors-2026"),
    ("GP-021", "재생 종이컵", "food_service", "그린컵", 31000, 3.8, "환경표지", "EL-2026-0021", "keiti-cert-snapshot-2026-06"),
    ("GP-022", "재생 펄프 냅킨", "food_service", "에코냅", 22000, 2.4, "녹색제품", "GP-2026-0022", "me-lca-proxy-2026-06"),
    ("GP-023", "다회용 컵 세척 서비스", "food_service", "리유즈테이블", 120000, 55.0, "녹색서비스", "GS-2026-0023", "defra-conversion-factors-2026"),
    ("GP-024", "바이오매스 도시락 용기", "food_service", "그린밀팩", 58000, 5.2, "환경성적표지", "EPD-DMO-0024", "greens-demo-lca-v1"),
    ("GP-025", "FSC 회의 테이블", "furniture", "포레스트오피스", 480000, 28.0, "FSC", "FSC-2026-0025", "defra-conversion-factors-2026"),
    ("GP-026", "재활용 플라스틱 사무의자", "furniture", "리체어", 210000, 18.4, "GR", "GR-2026-0026", "defra-conversion-factors-2026"),
    ("GP-027", "저VOC 수성 페인트", "furniture", "클린월", 69000, 7.3, "환경표지", "EL-2026-0027", "keiti-cert-snapshot-2026-06"),
    ("GP-028", "재생 PET 흡음 패널", "furniture", "사운드리사이클", 125000, 16.9, "환경성적표지", "EPD-2026-0028", "me-lca-proxy-2026-06"),
    ("GP-029", "대나무 집성 선반", "furniture", "밤부워크스", 176000, 14.2, "녹색제품", "GP-2026-0029", "me-lca-proxy-2026-06"),
    ("GP-030", "재활용 알루미늄 파티션", "furniture", "알루그린", 245000, 32.5, "저탄소제품", "LC-2026-0030", "defra-conversion-factors-2026"),
    ("GP-031", "고효율 무기 단열재", "facility", "세이브빌드", 98000, 24.8, "환경성적표지", "EPD-2026-0031", "me-lca-proxy-2026-06"),
    ("GP-032", "저탄소 콘크리트 블록", "facility", "카본로우콘", 115000, 62.0, "저탄소제품", "LC-2026-0032", "me-lca-proxy-2026-06"),
    ("GP-033", "재생 고무 바닥재", "facility", "리바닥", 86000, 19.6, "환경표지", "EL-2026-0033", "defra-conversion-factors-2026"),
    ("GP-034", "절수형 수전 세트", "facility", "워터세이브", 132000, 11.2, "환경표지", "EL-2026-0034", "defra-conversion-factors-2026"),
    ("GP-035", "재활용 금속 케이블 트레이", "facility", "메탈순환", 155000, 37.0, "GR", "GR-2026-0035", "defra-conversion-factors-2026"),
    ("GP-036", "고효율 공조 필터", "facility", "클린에어텍", 71000, 8.6, "녹색제품", "GP-DMO-0036", "greens-demo-lca-v1"),
    ("GP-037", "고효율 LED 평판조명", "electrical", "루미그린", 49000, 42.0, "고효율기자재", "HE-2026-0037", "defra-conversion-factors-2026"),
    ("GP-038", "대기전력 차단 멀티탭", "electrical", "에너지컷", 28500, 12.5, "대기전력저감", "STB-2026-0038", "defra-conversion-factors-2026"),
    ("GP-039", "태양광 보안등 모듈", "electrical", "솔라시큐어", 320000, 96.0, "신재생에너지설비", "NRE-2026-0039", "defra-conversion-factors-2026"),
    ("GP-040", "재활용 플라스틱 케이블타이", "electrical", "리케이블", 18500, 1.8, "GR", "GR-2026-0040", "defra-conversion-factors-2026"),
    ("GP-041", "LED 비상구 유도등", "electrical", "세이프라이트", 67000, 18.7, "고효율기자재", "HE-2026-0041", "defra-conversion-factors-2026"),
    ("GP-042", "저전력 IoT 조도 센서", "electrical", "센서그린", 54000, 9.4, "에너지절감장치", "EN-DMO-0042", "greens-demo-lca-v1"),
    ("GP-043", "재생 PET 근무복 상의", "textile", "리웨어", 38000, 5.8, "GR", "GR-2026-0043", "defra-conversion-factors-2026"),
    ("GP-044", "유기농 면 장갑", "textile", "오가닉세이프", 46000, 4.1, "친환경섬유", "TXT-2026-0044", "defra-conversion-factors-2026"),
    ("GP-045", "재활용 원사 안전조끼", "textile", "세이프리젠", 29500, 3.6, "GR", "GR-2026-0045", "defra-conversion-factors-2026"),
    ("GP-046", "저수세 공정 타월", "textile", "블루리스텍스타일", 24000, 2.8, "환경성적표지", "EPD-2026-0046", "me-lca-proxy-2026-06"),
    ("GP-047", "바이오 기반 작업화", "textile", "워크바이오", 89000, 7.9, "저탄소제품", "LC-DMO-0047", "greens-demo-lca-v1"),
    ("GP-048", "만료 인증 복사용지 샘플", "office", "올드페이퍼", 39000, 5.9, "환경표지", "EL-2021-0048", "keiti-cert-snapshot-2026-06"),
    ("GP-049", "기관 불일치 세제 샘플", "cleaning", "미스매치클린", 21000, 3.9, "환경표지", "EL-2026-0049", "keiti-cert-snapshot-2026-06"),
    ("GP-050", "등록번호 누락 완충재 샘플", "packaging", "노레지쿠션", 34000, 5.0, "녹색제품", "", "defra-conversion-factors-2026"),
    ("GP-051", "만료 저탄소 콘크리트 샘플", "facility", "올드콘", 108000, 58.0, "저탄소제품", "LC-2020-0051", "me-lca-proxy-2026-06"),
    ("GP-052", "기관 불일치 고효율 조명 샘플", "electrical", "쉐도우라이트", 47000, 39.0, "고효율기자재", "HE-2026-0052", "defra-conversion-factors-2026"),
]


def _verification_status(index: int, cert_number: str) -> str:
    """MVP 평가용 인증 상태 라벨을 부여한다."""
    if not cert_number:
        return "missing_registration"
    if index in {48, 51}:
        return "expired"
    if index in {49, 52}:
        return "suspicious"
    if "DMO" in cert_number:
        return "demo_unverified"
    return "valid"


def _valid_until(index: int) -> str:
    """만료 샘플은 의도적으로 과거 만료일을 부여한다."""
    if index in {48, 51}:
        return "2024-12-31"
    return "2028-12-31"


def _build_products() -> list[dict]:
    """상품 튜플을 카탈로그/API/계산기가 공통으로 쓰는 dict로 변환한다."""
    products = []
    for index, row in enumerate(PRODUCT_ROWS, start=1):
        sku, name, category, company, price, co2, cert, cert_no, source_id = row
        source = SOURCE_BY_ID[source_id]
        products.append(
            {
                "id": index,
                "sku": sku,
                "name": name,
                "category": category,
                "company": company,
                "price": price,
                "unit": "개",
                "co2_reduction": co2,
                "co2_unit": "kgCO2e/개",
                "carbon_factor": co2,
                "carbon_factor_unit": "kgCO2e/개 감축",
                "carbon_factor_source_id": source_id,
                "carbon_source_name": source["name"],
                "carbon_source_version": source["version"],
                "carbon_source_priority": source["priority"],
                "carbon_estimation_note": f"{source['name']} 기준 MVP 추정치",
                "cert": cert,
                "certification_issuer": "한국환경산업기술원" if cert in {"환경표지", "환경성적표지", "저탄소제품"} else "공개 인증/조달 참조",
                "certification_registration_no": cert_no,
                "certification_valid_from": "2026-01-01",
                "certification_valid_until": _valid_until(index),
                "verification_status": _verification_status(index, cert_no),
                "verified": _verification_status(index, cert_no) == "valid",
                "verification_summary": "MVP 기준 데이터입니다. 인증정보와 탄소계수 출처/버전을 함께 표시합니다.",
            }
        )
    return products


PRODUCT_SNAPSHOT = _build_products()


def validate_data_contract() -> list[str]:
    """상품·인증·탄소 출처 데이터가 MVP 계약을 만족하는지 검증한다."""
    errors = []
    source_ids = {source["id"] for source in CARBON_SOURCE_REGISTRY}
    seen_skus = set()

    if len(PRODUCT_SNAPSHOT) < 50:
        errors.append(f"상품 스냅샷은 최소 50개 이상이어야 합니다. 현재 {len(PRODUCT_SNAPSHOT)}개입니다.")

    for product in PRODUCT_SNAPSHOT:
        label = product.get("sku", "<missing sku>")
        if label in seen_skus:
            errors.append(f"{label}: SKU가 중복되었습니다.")
        seen_skus.add(label)

        if product["carbon_factor_source_id"] not in source_ids:
            errors.append(f"{label}: 알 수 없는 탄소계수 출처입니다. ({product['carbon_factor_source_id']})")
        if not product["carbon_source_version"]:
            errors.append(f"{label}: 탄소계수 출처 버전이 필요합니다.")
        if product["co2_reduction"] <= 0:
            errors.append(f"{label}: 탄소 감축량은 0보다 커야 합니다.")
        if product["verification_status"] in {"valid", "expired", "suspicious"}:
            if not product["certification_registration_no"]:
                errors.append(f"{label}: {product['verification_status']} 상태에는 인증번호가 필요합니다.")

    return errors


def certification_rows_from_products() -> list[dict]:
    """상품 스냅샷에서 인증 검증 기준 DB에 넣을 레코드를 만든다."""
    rows = []
    for product in PRODUCT_SNAPSHOT:
        cert_no = product["certification_registration_no"]
        if not cert_no:
            continue
        rows.append(
            {
                "cert_number": cert_no,
                "issuer": product["certification_issuer"],
                "cert_type": product["cert"],
                "valid_from": date.fromisoformat(product["certification_valid_from"]),
                "valid_until": date.fromisoformat(product["certification_valid_until"]),
                "product_name": product["name"],
                "status": "EXPIRED" if product["verification_status"] == "expired" else "VALID",
            }
        )
    return rows
