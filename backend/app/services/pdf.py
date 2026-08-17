"""PDF text extraction.

Tries PyMuPDF → pdfplumber → pypdf in order; raises a clear error if none of
the optional parsers are installed.
"""
import re


def extract_pdf_text(data: bytes) -> str:
    errors: list[str] = []
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(stream=data, filetype="pdf")
        text = "\n".join(page.get_text() for page in doc)
        doc.close()
        if text.strip():
            return text
    except Exception as exc:  # pragma: no cover
        errors.append(f"pymupdf: {exc}")

    try:
        import pdfplumber

        with pdfplumber.open(stream=data) as pdf:
            text = "\n".join((page.extract_text() or "") for page in pdf.pages)
        if text.strip():
            return text
    except Exception as exc:  # pragma: no cover
        errors.append(f"pdfplumber: {exc}")

    try:
        from pypdf import PdfReader

        reader = PdfReader(stream=data)
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
        if text.strip():
            return text
    except Exception as exc:  # pragma: no cover
        errors.append(f"pypdf: {exc}")

    raise ValueError(
        "No PDF parser available. Install optional dependencies "
        "(`pip install -r requirements-ml.txt`) or upload the paper as metadata.",
    )


def guess_metadata(text: str) -> dict:
    lines = [ln.strip() for ln in (text or "").splitlines() if ln.strip()]
    title = lines[0][:480] if lines else "Untitled"
    year_match = re.search(r"(19|20)\d{2}", text)
    return {"title": title, "year": int(year_match.group(0)) if year_match else None}
