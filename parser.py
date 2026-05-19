import re
import pdfplumber


def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    text = text.replace("•", "-")
    return text.strip()


def extract_text_from_pdf(uploaded_file, max_chars: int = 6000) -> str:
    text_parts = []

    with pdfplumber.open(uploaded_file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)

    text = "\n".join(text_parts)
    text = clean_text(text)

    return text[:max_chars]