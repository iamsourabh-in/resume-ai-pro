import os
import uuid

STORAGE_DIR = os.getenv('STORAGE_DIR', os.path.join(os.path.dirname(__file__), '..', 'storage'))
os.makedirs(STORAGE_DIR, exist_ok=True)


def save_pdf_bytes(bytes_data: bytes, filename: str = None) -> str:
    fid = str(uuid.uuid4())
    filename = filename or f"{fid}.pdf"
    path = os.path.join(STORAGE_DIR, f"{fid}.pdf")
    with open(path, 'wb') as f:
        f.write(bytes_data)
    return path
