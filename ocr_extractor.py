import re
from io import BytesIO
from PIL import Image
import pytesseract
from pypdf import PdfReader
from docx import Document


def clean_text(text: str) -> str:
    if not text:
        return ""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_from_image_bytes(image_bytes: bytes) -> str:
    image = Image.open(BytesIO(image_bytes))
    image = image.convert("RGB")
    raw_text = pytesseract.image_to_string(image)
    return clean_text(raw_text)


def extract_from_pdf_bytes(pdf_bytes: bytes) -> str:
    reader = PdfReader(BytesIO(pdf_bytes))
    pages = []
    for page in reader.pages:
        txt = page.extract_text() or ""
        if txt.strip():
            pages.append(txt)
    return clean_text("\n\n".join(pages))


def extract_from_docx_bytes(docx_bytes: bytes) -> str:
    doc = Document(BytesIO(docx_bytes))
    parts = [p.text for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            row_vals = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if row_vals:
                parts.append(" | ".join(row_vals))
    return clean_text("\n".join(parts))


def extract_document_text(
    uploaded_file=None,
    camera_photo=None,
    pasted_text: str = "",
) -> str:
    outputs = []

    if pasted_text and pasted_text.strip():
        outputs.append(clean_text(pasted_text))

    if camera_photo is not None:
        cam_bytes = camera_photo.getvalue()
        outputs.append(extract_from_image_bytes(cam_bytes))

    if uploaded_file is not None:
        file_bytes = uploaded_file.getvalue()
        name = uploaded_file.name.lower()

        if name.endswith((".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff")):
            outputs.append(extract_from_image_bytes(file_bytes))
        elif name.endswith(".pdf"):
            outputs.append(extract_from_pdf_bytes(file_bytes))
        elif name.endswith(".docx"):
            outputs.append(extract_from_docx_bytes(file_bytes))
        elif name.endswith(".txt"):
            outputs.append(clean_text(file_bytes.decode("utf-8", errors="ignore")))

    return "\n\n---\n\n".join(part for part in outputs if part)