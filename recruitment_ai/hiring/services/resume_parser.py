# hiring/services/resume_parser.py
from pathlib import Path
import PyPDF2
import docx

def _text_from_pdf(path: str) -> str:
    text = ""
    with open(path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            text += page.extract_text() or ""
    return text

def _text_from_docx(path: str) -> str:
    doc = docx.Document(path)
    return "\n".join(p.text for p in doc.paragraphs if p.text)

def extract_resume_text(file_path: str) -> str:
    """Return plain text from a PDF or DOCX resume."""
    suffix = Path(file_path).suffix.lower()
    try:
        if suffix == ".pdf":
            return _text_from_pdf(file_path).strip()
        elif suffix == ".docx":
            return _text_from_docx(file_path).strip()
        else:
            # Unknown type; return empty string so caller can handle it
            return ""
    except Exception as e:
        print(f"[ERROR] Failed to parse resume {file_path}: {e}")
        return ""
