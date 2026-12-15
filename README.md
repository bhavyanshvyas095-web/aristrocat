# Aristocrat — Offline Legal Document Analyzer & Auto-Drafter

**Aristocrat** is a 100% local, privacy-focused legal document analysis, risk/consequence evaluation, entity extraction, and rule-based legal drafting application built with Python and Streamlit. It runs completely offline with **zero external API or LLM calls**, keeping sensitive legal text on your own machine.

## Key Features

- **Multi-Source Local Input:** Paste text directly, upload images (`PNG`, `JPG`, `JPEG`, `WEBP`, `BMP`, `TIFF`), `PDF`, `DOCX`, or `TXT` files, or capture documents via camera.
- **Offline OCR & Text Extraction:** Uses Tesseract OCR (`pytesseract` + `Pillow`), `pypdf`, and `python-docx` to extract text locally.
- **Domain Classification & Entity Extraction:** Identifies legal domains and extracts dates, monetary amounts, statutory sections/provisions, and reference/case/notice numbers.
- **Consequence & Risk Engine:** Detects timelines/deadlines, flags potential legal consequences, calculates a risk score (`0–100`), and suggests actionable next steps.
- **Rule-Based Auto Legal Drafter:** Generates structured drafts from templates and exports them directly as `.txt` or `.docx` files.

## Project Structure

```text
ARISTROCAT/
├── app.py                  # Streamlit UI, workflow orchestration, and file export
├── ocr_extractor.py        # Text extraction from pasted text, camera, images, PDF, DOCX, and TXT
├── domain_classifier.py    # Legal domain classification and key entity extraction
├── consequence_engine.py   # Rule-based risk scoring, deadlines, and consequence analysis
├── draft_generator.py      # Template-based legal draft generator
├── requirements.txt        # Python dependencies
├── .gitignore              # Ignored cache, build, and secret files
└── README.md               # Project documentation