import os
from typing import Optional


def extract_text_from_txt(path: str) -> str:
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        return f.read()


def extract_text_from_docx(path: str) -> str:
    try:
        from docx import Document
    except Exception as e:
        raise RuntimeError("Missing dependency python-docx. Install with: pip install python-docx")
    doc = Document(path)
    parts = []
    for para in doc.paragraphs:
        parts.append(para.text)
    return "\n".join(parts)


def extract_text_from_pdf(path: str) -> str:
    try:
        import PyPDF2
    except Exception as e:
        raise RuntimeError("Missing dependency PyPDF2. Install with: pip install PyPDF2")
    text_parts = []
    with open(path, 'rb') as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            try:
                text_parts.append(page.extract_text() or "")
            except Exception:
                continue
    return "\n".join(text_parts)


def extract_text(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext == '.txt':
        return extract_text_from_txt(path)
    elif ext in ('.docx', '.doc'):
        return extract_text_from_docx(path)
    elif ext == '.pdf':
        return extract_text_from_pdf(path)
    else:
        # fallback: try to read as text
        return extract_text_from_txt(path)
