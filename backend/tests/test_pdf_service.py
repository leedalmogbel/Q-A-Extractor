import fitz
import os
import tempfile
from app.services.pdf_service import extract_text_from_pdf

def _create_sample_pdf(text: str) -> str:
    path = os.path.join(tempfile.gettempdir(), "test_sample.pdf")
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), text, fontsize=12)
    doc.save(path)
    doc.close()
    return path

def test_extract_text():
    path = _create_sample_pdf("The French Revolution began in 1789. It was a period of radical political change.")
    text = extract_text_from_pdf(path)
    assert "French Revolution" in text
    assert "1789" in text
    os.unlink(path)

def test_extract_empty_pdf():
    path = _create_sample_pdf("")
    text = extract_text_from_pdf(path)
    assert text.strip() == ""
    os.unlink(path)
