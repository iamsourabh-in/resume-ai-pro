import tempfile
from typing import List
from PyPDF2 import PdfReader
from weasyprint import HTML


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as f:
        f.write(pdf_bytes)
        path = f.name
    reader = PdfReader(path)
    texts: List[str] = []
    for page in reader.pages:
        try:
            texts.append(page.extract_text() or '')
        except Exception:
            continue
    return '\n\n'.join(texts)


def html_to_pdf_bytes(html: str) -> str:
    out = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
    out_path = out.name
    out.close()
    HTML(string=html).write_pdf(out_path)
    return out_path
