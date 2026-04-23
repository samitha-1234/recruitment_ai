import re

def extract_text_from_resume(file):
    """Extract plain text from an uploaded resume file (PDF/DOCX)."""
    text = ""
    if file.name.endswith(".pdf"):
        from PyPDF2 import PdfReader
        pdf = PdfReader(file)
        text = " ".join(page.extract_text() for page in pdf.pages if page.extract_text())
    elif file.name.endswith(".docx"):
        import docx
        doc = docx.Document(file)
        text = " ".join([p.text for p in doc.paragraphs])
    else:
        text = file.read().decode(errors="ignore")
    return text


def parse_resume(text):
    """Basic regex-based parser (can be extended)."""
    parsed = {}
    parsed["full_name"] = None
    parsed["email"] = re.findall(r"[\w\.-]+@[\w\.-]+", text)[0] if re.findall(r"[\w\.-]+@[\w\.-]+", text) else None
    parsed["phone"] = re.findall(r"\+?\d[\d -]{8,}\d", text)[0] if re.findall(r"\+?\d[\d -]{8,}\d", text) else None
    # Very simple: look for keywords
    skills = []
    for kw in ["Python", "Java", "Django", "ML", "SQL", "AWS"]:
        if kw.lower() in text.lower():
            skills.append(kw)
    parsed["skills"] = ", ".join(skills)
    parsed["education"] = None
    parsed["experience"] = None
    parsed["experience_years"] = 0
    return parsed
