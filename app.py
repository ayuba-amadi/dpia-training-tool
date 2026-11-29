from __future__ import annotations

import json
from pathlib import Path

import streamlit as st
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent
MAP_PATH = ROOT / "requirements-pack" / "DPIA_Schedule4_Question_and_Screen_Map.xlsx"
SCHEMA_PATH = ROOT / "requirements-pack" / "dpia_training_draft.schema.json"

st.set_page_config(
    page_title="DPIA Training Tool",
    layout="wide",
    initial_sidebar_state="expanded",
)


def load_foundation() -> tuple[int, int, str]:
    workbook = load_workbook(MAP_PATH, read_only=True, data_only=True)
    sheet = workbook["Question Map"]
    headers = [cell.value for cell in sheet[3]]
    rows = [dict(zip(headers, row)) for row in sheet.iter_rows(min_row=4, values_only=True) if row[0]]
    answerable = sum(row.get("Suggested answer control") != "display instruction only" for row in rows)
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    schema_title = schema.get("title", "DPIA training draft")
    workbook.close()
    return len(rows), answerable, schema_title


st.title("Data Privacy Impact Assessment")
st.caption("Practical training tool based on the Nigeria Data Protection Act 2023 and GAID 2025 Schedule 4")

st.warning(
    "Training and drafting only. This application is not legal advice, an NDPC filing, "
    "an NDPC determination, or certified-DPO approval."
)

st.subheader("Project foundation")
st.write(
    "The reviewed Schedule 4 question map and data schema are in place. "
    "The next build stage is the guided assessment screens, followed by draft saving "
    "and generation of a document that follows the template."
)

try:
    map_count, answerable_count, schema_title = load_foundation()
    col1, col2, col3 = st.columns(3)
    col1.metric("Mapped Schedule 4 entries", map_count)
    col2.metric("Answerable fields", answerable_count)
    col3.metric("Draft schema", "Loaded" if schema_title else "Unavailable")
    st.success("The requirements workbook and draft schema loaded successfully.")
except Exception as exc:  # Show a clear setup error without exposing a traceback to learners.
    st.error("The requirements pack could not be loaded. Check the files in requirements-pack/.")
    st.caption(f"Setup detail: {exc}")

with st.expander("Legal and professional review boundary"):
    st.markdown(
        "- Act section 28 and GAID Article 28 are treated as distinct sources.\n"
        "- The app will preserve Schedule 4 prompts, assessment narratives, and ratio fields.\n"
        "- It will not calculate an overall risk score or infer an automatic outcome.\n"
        "- Risk degree and severity of harm will remain separate.\n"
        "- Questions requiring legal or certified-DPO judgement remain for human review."
    )

with st.expander("Official source links"):
    st.markdown(
        "- [Nigeria Data Protection Act 2023](https://ndpc.gov.ng/wp-content/uploads/2024/03/Nigeria_Data_Protection_Act_2023.pdf)\n"
        "- [NDPC GAID 2025](https://ndpc.gov.ng/wp-content/uploads/2025/07/NDP-ACT-GAID-2025-MARCH-20TH.pdf)"
    )

st.sidebar.header("Build status")
st.sidebar.info("Foundation stage — guided questionnaire screens are next.")
st.sidebar.caption("No assessment data is collected or transmitted by this starter screen.")
