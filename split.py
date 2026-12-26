import fitz  # PyMuPDF
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PDF_FILE = BASE_DIR / "Pierwiastki_chemiczne.pdf"
OUT_DIR = BASE_DIR / "pages_jpg"

OUT_DIR.mkdir(exist_ok=True)

doc = fitz.open(PDF_FILE)

for i, page in enumerate(doc, start=1):
    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # jakość ~300 DPI
    out = OUT_DIR / f"page_{i:03}.jpg"
    pix.save(out)
    print("Zapisano:", out.name)
