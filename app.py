from io import BytesIO
import streamlit as st
st.set-page_config(page_title="Aristrocate . legal Document Analyser & Drafter", layout="wide",)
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
)

st.title("Aristocrat — Legal Document Analyzer & Auto-Drafter")
st.caption("100% Local & Offline • No API • No LLM • Camera, Upload, Paste & Draft")

st.sidebar.header("1. Document Input")
pasted_text = st.sidebar.text_area(
    "Paste legal text here",
    height=140,
    placeholder="यहाँ notice, agreement, FIR/summons या legal text paste करें...",
)

uploaded_file = st.sidebar.file_uploader(
    "Upload Image / PDF / DOCX / TXT",
    type=["png", "jpg", "jpeg", "webp", "bmp", "tiff", "pdf", "docx", "txt"],
)

camera_photo = st.sidebar.camera_input("Or capture via Camera")

run_btn = st.sidebar.button("Analyze Document", type="primary", use_container_width=True)

if "extracted_text" not in st.session_state:
    st.session_state.extracted_text = ""

if run_btn:
    with st.spinner("Extracting & analyzing locally..."):
        text = extract_document_text(
            uploaded_file=uploaded_file,
            camera_photo=camera_photo,
            pasted_text=pasted_text,
        )
        st.session_state.extracted_text = text

extracted_text = st.session_state.extracted_text

if not extracted_text.strip():
    st.info(
        "Sidebar से text paste करें, image/PDF/DOCX upload करें, या camera से photo लें—और **Analyze Document** पर click करें।"
    )
    st.stop()

domain_info = classify_domain(extracted_text)
details = extract_key_details(extracted_text)
conseq_info = analyze_consequences(extracted_text, domain=domain_info["primary_domain"])

m1, m2, m3, m4 = st.columns(4)
m1.metric("Detected Domain", domain_info["primary_domain"])
m2.metric("Risk Level", conseq_info["overall_level"])
m3.metric("Risk Score", f"{conseq_info['risk_score']}/100")
m4.metric("Word Count", len(extracted_text.split()))

tab1, tab2, tab3, tab4 = st.tabs([
    "Legal Consequences & Risks",
    "Extracted Entities & Clauses",
    "Auto Legal Drafter",
    "Extracted Raw Text",
])

with tab1:
    st.caption(conseq_info["disclaimer"])

    if conseq_info["deadlines"]:
        st.subheader("Detected Timelines / Deadlines")
        for d in conseq_info["deadlines"]:
            st.write(f"- {d}")

    st.subheader("Consequence & Risk Breakdown")
    if not conseq_info["findings"]:
        st.success("High-risk consequence keywords auto-detect नहीं हुए।")
    else:
        for item in conseq_info["findings"]:
            with st.expander(f"[{item['risk']}] {item['category']}"):
                st.write(f"**Potential Consequence:** {item['consequence']}")
                st.write(f"**Suggested Action:** {item['action']}")
                st.write("**Matched Sentences:**")
                for cl in item["clauses"]:
                    st.write(f"- {cl}")

with tab2:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Dates")
        st.write(details["dates"] or "None detected")

        st.subheader("Amounts")
        st.write(details["amounts"] or "None detected")

    with c2:
        st.subheader("Sections / Provisions")
        st.write(details["sections"] or "None detected")

        st.subheader("Reference / Case / Notice Nos.")
        st.write(details["ref_numbers"] or "None detected")

with tab3:
    st.subheader("Generate Legal Draft (Rule-Based Template)")
    draft_type = st.selectbox(
        "Select Draft Type",
        [
            "Reply to Legal Notice",
            "Bail / Police Notice Response (Criminal)",
            "Contract Breach / Termination / Counter-Draft",
            "General Legal Submission / Note",
        ],
    )

    col_a, col_b = st.columns(2)
    with col_a:
        party_one = st.text_input("Party 1 / Applicant / Client Name")
        ref_no = st.text_input(
            "Reference / Case / Notice No.",
            value=details["ref_numbers"][0] if details["ref_numbers"] else "",
        )
    with col_b:
        party_two = st.text_input("Party 2 / Opposite Party / Authority")
        date_ref = st.text_input(
            "Document / Incident Date",
            value=details["dates"][0] if details["dates"] else "",
        )

    default_points = "\n".join(
        f"- {f['category']}: {f['action']}" for f in conseq_info["findings"][:4]
    )
    facts_or_points = st.text_area(
        "Key Facts / Clauses / Relief Points",
        value=default_points,
        height=130,
    )

    draft_output = generate_legal_draft(
        draft_type=draft_type,
        party_one=party_one,
        party_two=party_two,
        ref_no=ref_no,
        date_ref=date_ref,
        facts_or_points=facts_or_points,
        domain=domain_info["primary_domain"],
    )

    st.text_area("Generated Draft", value=draft_output, height=320)

    st.download_button(
        label="Download Draft (.txt)",
        data=draft_output.encode("utf-8"),
        file_name="aristocrat_legal_draft.txt",
        mime="text/plain",
        use_container_width=True,
    )
    st.download_button(
        label="Download Draft (.docx)",
        data=build_docx_bytes(draft_output),
        file_name="aristocrat_legal_draft.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        use_container_width=True,
    )

with tab4:
    st.text_area("Extracted Text", value=extracted_text, height=400)
