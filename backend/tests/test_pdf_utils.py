from app import pdf_utils
from reportlab.pdfgen import canvas
import tempfile


def create_sample_pdf(text: str) -> bytes:
    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as f:
        path = f.name
    c = canvas.Canvas(path)
    c.drawString(100, 750, text)
    c.save()
    with open(path, 'rb') as r:
        return r.read()


def test_extract_text_from_pdf_bytes():
    pdf_bytes = create_sample_pdf('Hello ResumeAI')
    text = pdf_utils.extract_text_from_pdf_bytes(pdf_bytes)
    assert 'Hello' in text
