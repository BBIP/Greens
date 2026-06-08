from sqlalchemy import text

from app.certification.db import engine


MOCK_CERTIFICATIONS = [
    {
        "cert_number": "EL10001",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2024-01-01",
        "valid_until": "2026-01-01",
        "product_name": "재생 복사용지",
        "status": "VALID",
    },
    {
        "cert_number": "EL10002",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2024-02-01",
        "valid_until": "2026-02-01",
        "product_name": "친환경 종이컵",
        "status": "VALID",
    },
    {
        "cert_number": "EL10003",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2024-03-01",
        "valid_until": "2026-03-01",
        "product_name": "저독성 세제",
        "status": "VALID",
    },
    {
        "cert_number": "EL10004",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2024-04-01",
        "valid_until": "2026-04-01",
        "product_name": "재활용 화장지",
        "status": "VALID",
    },
    {
        "cert_number": "EL10005",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2024-05-01",
        "valid_until": "2026-05-01",
        "product_name": "친환경 페인트",
        "status": "VALID",
    },
    {
        "cert_number": "EL10006",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2024-06-01",
        "valid_until": "2026-06-01",
        "product_name": "절수형 수도꼭지",
        "status": "VALID",
    },
    {
        "cert_number": "EL10007",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2024-07-01",
        "valid_until": "2026-07-01",
        "product_name": "고효율 LED 조명",
        "status": "VALID",
    },
    {
        "cert_number": "EL10008",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2024-08-01",
        "valid_until": "2026-08-01",
        "product_name": "친환경 바닥재",
        "status": "VALID",
    },
    {
        "cert_number": "EL10009",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2024-09-01",
        "valid_until": "2026-09-01",
        "product_name": "재생 플라스틱 의자",
        "status": "VALID",
    },
    {
        "cert_number": "EL10010",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2024-10-01",
        "valid_until": "2026-10-01",
        "product_name": "친환경 사무용 책상",
        "status": "VALID",
    },
    {
        "cert_number": "GR20001",
        "issuer": "한국자원순환산업진흥협회",
        "cert_type": "GR",
        "valid_from": "2024-01-01",
        "valid_until": "2026-01-01",
        "product_name": "재활용 골재",
        "status": "VALID",
    },
    {
        "cert_number": "GR20002",
        "issuer": "한국자원순환산업진흥협회",
        "cert_type": "GR",
        "valid_from": "2024-02-01",
        "valid_until": "2026-02-01",
        "product_name": "재활용 플라스틱 원료",
        "status": "VALID",
    },
    {
        "cert_number": "GR20003",
        "issuer": "한국자원순환산업진흥협회",
        "cert_type": "GR",
        "valid_from": "2024-03-01",
        "valid_until": "2026-03-01",
        "product_name": "재생 아스콘",
        "status": "VALID",
    },
    {
        "cert_number": "GR20004",
        "issuer": "한국자원순환산업진흥협회",
        "cert_type": "GR",
        "valid_from": "2024-04-01",
        "valid_until": "2026-04-01",
        "product_name": "재활용 고무 블록",
        "status": "VALID",
    },
    {
        "cert_number": "GR20005",
        "issuer": "한국자원순환산업진흥협회",
        "cert_type": "GR",
        "valid_from": "2024-05-01",
        "valid_until": "2026-05-01",
        "product_name": "재활용 유리 제품",
        "status": "VALID",
    },
    {
        "cert_number": "EL90001",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2021-01-01",
        "valid_until": "2023-01-01",
        "product_name": "만료된 친환경 세제",
        "status": "EXPIRED",
    },
    {
        "cert_number": "EL90002",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2021-02-01",
        "valid_until": "2023-02-01",
        "product_name": "만료된 복사용지",
        "status": "EXPIRED",
    },
    {
        "cert_number": "EL90003",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2021-03-01",
        "valid_until": "2023-03-01",
        "product_name": "만료된 페인트",
        "status": "EXPIRED",
    },
    {
        "cert_number": "EL90004",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2021-04-01",
        "valid_until": "2023-04-01",
        "product_name": "만료된 조명기구",
        "status": "EXPIRED",
    },
    {
        "cert_number": "EL90005",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2021-05-01",
        "valid_until": "2023-05-01",
        "product_name": "만료된 바닥재",
        "status": "EXPIRED",
    },
]


def seed_mock_certifications():
    insert_sql = text("""
        INSERT INTO certifications
        (cert_number, issuer, cert_type, valid_from, valid_until, product_name, status)
        VALUES
        (:cert_number, :issuer, :cert_type, :valid_from, :valid_until, :product_name, :status)
        ON CONFLICT (cert_number) DO UPDATE SET
            issuer = EXCLUDED.issuer,
            cert_type = EXCLUDED.cert_type,
            valid_from = EXCLUDED.valid_from,
            valid_until = EXCLUDED.valid_until,
            product_name = EXCLUDED.product_name,
            status = EXCLUDED.status;
    """)

    with engine.begin() as conn:
        conn.execute(insert_sql, MOCK_CERTIFICATIONS)

    print(f"Inserted mock certifications: {len(MOCK_CERTIFICATIONS)}")


if __name__ == "__main__":
    seed_mock_certifications()