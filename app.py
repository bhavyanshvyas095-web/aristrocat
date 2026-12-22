from io import BytesIO
import streamlit as st
from docx import Document

from ocr_extractor import extract_document_text
from domain_classifier import classify_domain, extract_key_details
from consequence_engine import analyze_consequences
from draft_generator import generate_legal_draft


def build_docx_bytes(draft_text: str) -> bytes:
    doc = Document()
    for para in draft_text.split("\n\n"):
        if para.strip():
            doc.add_paragraph(para.strip())
    buf = BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.getvalue()


st.set_page_config(
    page_title="Aristocrat — Offline Legal Analyzer & Drafter",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
    header[data-testid="stHeader"] {
        background: #0B1120 !important;
        visibility: visible !important;
    }
    .stApp {
        background: #0B1120;
        color: #E2E8F0;
    }
    section[data-testid="stSidebar"] {
        background: #0F172A;
        border-right: 1px solid #1E293B;
    }
    .block-container {
        padding-top: 2.2rem;
        max-width: 1320px;
    }
    .aristocrat-hero {
        background: linear-gradient(135deg, #111827 0%, #1E293B 100%);
        border: 1px solid #334155;
        border-left: 4px solid #D4AF37;
        border-radius: 12px;
        padding: 20px 26px;
        margin-bottom: 18px;
    }
    .aristocrat-title {
        font-family: Georgia, "Times New Roman", serif;
        color: #F8FAFC;
        font-size: 1.95rem;
        font-weight: 700;
        letter-spacing: 0.5px;
        margin: 0;
    }
    .aristocrat-gold {
        color: #D4AF37;
    }
    .aristocrat-sub {
        color: #94A3B8;
        font-size: 0.92rem;
        margin: 6px 0 0 0;
    }
    .suite-card {
        background: #111827;
        border: 1px solid #1E293B;
        border-left: 3px solid #D4AF37;
        border-radius: 10px;
        padding: 14px 16px;
        margin-bottom: 12px;
    }
    .suite-label {
        font-family: Georgia, "Times New Roman", serif;
        color: #94A3B8;
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.9px;
        margin-bottom: 4px;
    }
    .suite-value {
        font-family: Georgia, "Times New Roman", serif;
        color: #F8FAFC;
        font-size: 1.25rem;
        font-weight: 700;
    }
    .suite-panel {
        background: #111827;
        border: 1px solid #1E293B;
        border-radius: 10px;
        padding: 16px 18px;
        margin-bottom: 14px;
    }
    button[data-baseweb="tab"] {
        font-family: Georgia, "Times New Roman", serif;
        font-weight: 600;
        color: #94A3B8;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #D4AF37 !important;
    }
    .stButton > button, .stDownloadButton > button {
        background: #D4AF37 !important;
        color: #0B1120 !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.55rem 1.1rem !important;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        background: #E5C158 !important;
    }
    textarea, .stTextInput input {
        background-color: #0F172A !important;
        color: #F8FAFC !important;
        border: 1px solid #334155 !important;
        border-radius: 8px !important;
    }
</style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class="aristocrat-hero">
    <p class="aristocrat-title">ARISTOCRAT <span class="aristocrat-gold">SUITE</span></p>
    <p class="aristocrat-sub">Offline Legal Document Analyzer &amp; Auto-Drafter &bull; 100% Local &bull; Zero API &bull; Zero LLM</p>
</div>
""",
    unsafe_allow_html=True,
)

# Sidebar Input
st.sidebar.header("1. Document Input")
pasted_text = st.sidebar.text_area(
    "Paste legal text here",
    height=140,
    placeholder="Paste notice, agreement, FIR/summons, or legal text here...",
)
uploaded_file = st.sidebar.file_uploader(
    "Upload Image / PDF / DOCX / TXT",
    type=["png", "jpg", "jpeg", "webp", "bmp", "tiff", "pdf", "docx", "txt"],
)
camera_photo = st.sidebar.camera_input("Capture Legal Document")
run_btn = st.sidebar.button("Analyze Document", use_container_width=True)

st.sidebar.divider()
st.sidebar.caption("Local Engine Active • Camera, Upload & Offline OCR Ready")

# Extract Text
extracted_text = ""
if camera_photo is not None:
    extracted_text = extract_document_text(camera_photo)
elif uploaded_file is not None:
    extracted_text = extract_document_text(uploaded_file)
elif pasted_text and pasted_text.strip():
    extracted_text = pasted_text.strip()

if not extracted_text:
    st.markdown(
        """
<div class="suite-panel">
    <div class="suite-label">Ready for Review</div>
    <div>Upload a legal file, capture with camera, or paste document text in the sidebar to run domain classification, risk analysis, and drafting.</div>
</div>
""",
        unsafe_allow_html=True,
    )
    st.stop()

# Core Pipeline
domain_info = classify_domain(extracted_text)
primary_domain = (
    domain_info.get("primary_domain", str(domain_info))
    if isinstance(domain_info, dict)
    else str(domain_info)
)
key_details = extract_key_details(extracted_text)
conseq_info = analyze_consequences(extracted_text, domain=primary_domain)

if isinstance(conseq_info, dict):
    risk_level = conseq_info.get("overall_level", "Moderate")
    risk_score = conseq_info.get("risk_score", 0)
    disclaimer = conseq_info.get("disclaimer", "Offline rule-based analysis; verify with counsel.")
    deadlines = conseq_info.get("deadlines", [])
    risks = conseq_info.get("risks", conseq_info.get("findings", []))
else:
    risk_level = "Review"
    risk_score = 0
    disclaimer = "Offline rule-based analysis; verify with counsel."
    deadlines = []
    risks = [conseq_info]

word_count = len(extracted_text.split())

# Top KPI Cards
m1, m2, m3, m4 = st.columns(4)
for col, label, val in [
    (m1, "Detected Domain", primary_domain),
    (m2, "Risk Level", risk_level),
    (m3, "Risk Score", f"{risk_score}/100"),
    (m4, "Word Count", str(word_count)),
]:
    col.markdown(
        f"""
<div class="suite-card">
    <div class="suite-label">{label}</div>
    <div class="suite-value">{val}</div>
</div>
""",
        unsafe_allow_html=True,
    )

# 4 Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "Legal Consequences & Risks",
    "Extracted Entities & Clauses",
    "Auto Legal Drafter",
    "Extracted Raw Text",
])

with tab1:
    st.caption(disclaimer)
    if deadlines:
        st.subheader("Detected Timelines / Deadlines")
        for item in deadlines:
            st.markdown(f"- {item}")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown('<div class="suite-panel"><div class="suite-label">Summary</div>', unsafe_allow_html=True)
        st.write(conseq_info.get("summary", "No summary available.") if isinstance(conseq_info, dict) else conseq_info)
        st.markdown("</div>", unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="suite-panel"><div class="suite-label">Key Risks</div>', unsafe_allow_html=True)
        st.write(risks)
        st.markdown("</div>", unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="suite-panel"><div class="suite-label">Recommended Actions</div>', unsafe_allow_html=True)
        actions = conseq_info.get("actions", conseq_info.get("recommendations", [])) if isinstance(conseq_info, dict) else []
        st.write(actions or "Review clauses and deadlines manually.")
        st.markdown("</div>", unsafe_allow_html=True)

with tab2:
    st.markdown('<div class="suite-panel"><div class="suite-label">Entities & Clauses</div>', unsafe_allow_html=True)
    if isinstance(key_details, dict):
        st.json(key_details)
    else:
        st.write(key_details)
    st.markdown("</div>", unsafe_allow_html=True)

with tab3:
    draft_instructions = st.text_area(
        "Drafting Instructions / Context",
        height=110,
        placeholder="Specify response type, tone, party names, or reliefs to include...",
    )
    if st.button("Generate Legal Draft", key="gen_draft_btn") or run_btn:
        draft_text = generate_legal_draft(
            extracted_text=extracted_text,
            domain=primary_domain,
            key_details=key_details,
            instructions=draft_instructions,
        )
        st.session_state["aristocrat_draft"] = draft_text

    draft_text = st.session_state.get("aristocrat_draft", "")
    edited_draft = st.text_area("Draft Preview", value=draft_text, height=340)
    if edited_draft.strip():
        st.download_button(
            label="Download Draft (.DOCX)",
            data=build_docx_bytes(edited_draft),
            file_name="aristocrat_legal_draft.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )

with tab4:
    st.markdown('<div class="suite-panel"><div class="suite-label">Raw Extracted Text</div>', unsafe_allow_html=True)
    st.text_area("Extracted Text", value=extracted_text, height=380, label_visibility="collapsed")
    st.markdown("</div>", unsafe_allow_html=True)
