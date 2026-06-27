import os
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

def register_korean_font():
    """Windows 시스템에서 한글 폰트를 찾아 ReportLab에 등록합니다."""
    font_paths = [
        "C:\\Windows\\Fonts\\malgun.ttf",  # 맑은 고딕
        "C:\\Windows\\Fonts\\gulim.ttc",   # 굴림
        "C:\\Windows\\Fonts\\batang.ttc",  # 바탕
    ]
    for path in font_paths:
        if os.path.exists(path):
            try:
                pdfmetrics.registerFont(TTFont("KoreanFont", path))
                print(f"Registered font: {path}")
                return "KoreanFont"
            except Exception as e:
                print(f"Failed to register font {path}: {e}")
                continue
    print("Warning: No Korean font found. Falling back to Helvetica.")
    return "Helvetica"

def create_pdf(file_path, cert_title, cert_number, issuer, cert_type, valid_from, valid_until, product_name, font_name):
    """지정된 메타데이터로 일관된 레이아웃의 인증서 PDF를 작성합니다."""
    Path(file_path).parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(file_path), pagesize=A4)
    
    # 타이틀 데코레이션
    c.setStrokeColorRGB(0.1, 0.5, 0.1)
    c.setLineWidth(3)
    c.rect(50, 50, A4[0] - 100, A4[1] - 100)
    
    c.setLineWidth(1)
    c.rect(55, 55, A4[0] - 110, A4[1] - 110)

    # 텍스트 그리기
    c.setFont(font_name, 24)
    c.drawCentredString(A4[0] / 2, 750, cert_title)
    
    c.setFont(font_name, 14)
    c.drawString(100, 650, f"인증번호: {cert_number}")
    c.drawString(100, 610, f"인증구분: {cert_type}")
    c.drawString(100, 570, f"발급기관: {issuer}")
    c.drawString(100, 530, f"유효기간: {valid_from} ~ {valid_until}")
    c.drawString(100, 490, f"대상제품: {product_name}")
    
    # 하단 직인 영역
    c.setFont(font_name, 16)
    c.drawCentredString(A4[0] / 2, 200, f"위와 같이 친환경 제품임을 인증합니다.")
    c.setFont(font_name, 18)
    c.drawCentredString(A4[0] / 2, 150, issuer)
    
    c.save()
    print(f"Created PDF: {file_path}")

def generate_all_samples():
    font_name = register_korean_font()
    
    # Greens 루트 기준 tmp/pdfs/eval_samples/ 디렉토리에 파일들을 생성합니다.
    base_dir = Path(__file__).resolve().parents[3] / "tmp" / "pdfs" / "eval_samples"
    
    samples = [
        {
            "filename": "normal_cert.pdf",
            "cert_title": "환 경 표 지 인 증 서",
            "cert_number": "제 EL13982 호",
            "issuer": "한국환경산업기술원",
            "cert_type": "환경표지",
            "valid_from": "2024-06-30",
            "valid_until": "2027-06-29",
            "product_name": "EL321. 화장지",
            "desc": "정상 인증서 (DB에 매칭되는 VALID 데이터 존재)"
        },
        {
            "filename": "expired_cert.pdf",
            "cert_title": "환 경 표 지 인 증 서",
            "cert_number": "제 EL90001 호",
            "issuer": "한국환경산업기술원",
            "cert_type": "환경표지",
            "valid_from": "2021-01-01",
            "valid_until": "2023-01-01",
            "product_name": "EL301. 만료된 친환경 세제",
            "desc": "만료된 인증서 (DB에 매칭되나 유효기간 만료)"
        },
        {
            "filename": "revoked_cert.pdf",
            "cert_title": "환 경 표 지 인 증 서",
            "cert_number": "제 EL80001 호",
            "issuer": "한국환경산업기술원",
            "cert_type": "환경표지",
            "valid_from": "2024-01-01",
            "valid_until": "2027-01-01",
            "product_name": "EL605. 인증 취소 봉투",
            "desc": "취소된 인증서 (DB 상태가 REVOKED -> 위조 의심)"
        },
        {
            "filename": "issuer_mismatch_cert.pdf",
            "cert_title": "환 경 표 지 인 증 서",
            "cert_number": "제 EL10001 호",
            "issuer": "한국자원순환산업진흥협회",  # DB 상의 EL10001 발급기관은 '한국환경산업기술원'
            "cert_type": "환경표지",
            "valid_from": "2024-01-01",
            "valid_until": "2027-01-01",
            "product_name": "EL101. 재생 복사용지",
            "desc": "발급기관 불일치 인증서"
        },
        {
            "filename": "unregistered_cert.pdf",
            "cert_title": "환 경 표 지 인 증 서",
            "cert_number": "제 EL99999 호",
            "issuer": "한국환경산업기술원",
            "cert_type": "환경표지",
            "valid_from": "2024-01-01",
            "valid_until": "2027-01-01",
            "product_name": "EL202. 미등록 마스크",
            "desc": "공개 DB 등록정보 없음 인증서"
        },
        {
            "filename": "suspicious_format_cert.pdf",
            "cert_title": "환 경 표 지 인 증 서",
            "cert_number": "제 EL-FAKE-INVALID-FORMAT-THAT-EXCEEDS-FORTY-CHARACTERS-IN-LENGTH 호",
            "issuer": "한국환경산업기술원",
            "cert_type": "환경표지",
            "valid_from": "2024-01-01",
            "valid_until": "2027-01-01",
            "product_name": "EL202. 위조 마스크",
            "desc": "인증번호 형식 오류 (위조 의심)"
        }
    ]
    
    for s in samples:
        file_path = base_dir / s["filename"]
        create_pdf(
            file_path=file_path,
            cert_title=s["cert_title"],
            cert_number=s["cert_number"],
            issuer=s["issuer"],
            cert_type=s["cert_type"],
            valid_from=s["valid_from"],
            valid_until=s["valid_until"],
            product_name=s["product_name"],
            font_name=font_name
        )

if __name__ == "__main__":
    generate_all_samples()
