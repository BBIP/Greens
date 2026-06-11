from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def create_sample_pdf():
    sample_dir = Path("samples")
    sample_dir.mkdir(exist_ok=True)

    pdf_path = sample_dir / "sample_cert.pdf"

    c = canvas.Canvas(str(pdf_path), pagesize=A4)

    c.setFont("Helvetica", 16)
    c.drawString(100, 760, "Environmental Label Certificate")

    c.setFont("Helvetica", 12)
    c.drawString(100, 710, "cert_number: EL10001")
    c.drawString(100, 685, "issuer: Korea Environmental Industry & Technology Institute")
    c.drawString(100, 660, "cert_type: Environmental Label")
    c.drawString(100, 635, "valid_from: 2024-01-01")
    c.drawString(100, 610, "valid_until: 2026-01-01")
    c.drawString(100, 585, "product_name: Recycled Copy Paper")

    c.save()

    print(f"Sample PDF created: {pdf_path}")


if __name__ == "__main__":
    create_sample_pdf()