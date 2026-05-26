import pdfplumber
from docx import Document as DocxDocument
from pptx import Presentation
import os
import re
import io
from PIL import Image

easyocr_reader = None
HAS_EASYOCR = False
try:
    import easyocr as _easyocr
    HAS_EASYOCR = True
except ImportError:
    pass


def get_ocr_reader():
    global easyocr_reader
    if not HAS_EASYOCR:
        return None
    if easyocr_reader is None:
        easyocr_reader = _easyocr.Reader(["en"], gpu=False)
    return easyocr_reader


def clean_text(text: str) -> str:
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'[ \t]{2,}', ' ', text)
    text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.MULTILINE)
    text = re.sub(r'(?i)^(page\s*\d+|header|footer).*$', '', text, flags=re.MULTILINE)
    return text.strip()


def extract_pdf(file_path: str) -> tuple[str, int]:
    text_parts = []
    page_count = 0
    with pdfplumber.open(file_path) as pdf:
        page_count = len(pdf.pages)
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text and page_text.strip():
                text_parts.append(page_text)
            else:
                try:
                    ocr = get_ocr_reader()
                    if ocr:
                        img = page.to_image(resolution=200).original
                        import numpy as np
                        results = ocr.readtext(np.array(img))
                        ocr_text = " ".join([r[1] for r in results])
                        if ocr_text.strip():
                            text_parts.append(ocr_text)
                except Exception:
                    pass
    return clean_text("\n\n".join(text_parts)), page_count


def extract_docx(file_path: str) -> tuple[str, int]:
    doc = DocxDocument(file_path)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return clean_text("\n\n".join(paragraphs)), len(paragraphs)


def extract_pptx(file_path: str) -> tuple[str, int]:
    prs = Presentation(file_path)
    slide_texts = []
    for slide in prs.slides:
        parts = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                for para in shape.text_frame.paragraphs:
                    text = para.text.strip()
                    if text:
                        parts.append(text)
        if parts:
            slide_texts.append("\n".join(parts))
    return clean_text("\n\n".join(slide_texts)), len(prs.slides)


def extract_text(file_path: str, file_type: str) -> tuple[str, int]:
    file_type = file_type.lower()
    if file_type == "pdf":
        return extract_pdf(file_path)
    elif file_type == "docx":
        return extract_docx(file_path)
    elif file_type == "pptx":
        return extract_pptx(file_path)
    elif file_type == "txt":
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()
        return clean_text(text), text.count("\n") + 1
    else:
        raise ValueError(f"Unsupported file type: {file_type}")
