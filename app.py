from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import streamlit as st

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from dpia_tool.question_map import answerable_rows, load_question_map, visible_in_section

MAP_PATH = ROOT / "requirements-pack" / "DPIA_Schedule4_Question_and_Screen_Map.xlsx"
SCHEMA_PATH = ROOT / "requirements-pack" / "dpia_training_draft.schema.json"

st.set_page_config(
    page_title="DPIA Training Tool",
    layout="wide",
    initial_sidebar_state="expanded",
)


def new_draft() -> dict[str, Any]:
    return {"status": "training_draft", "answers": {}}


def get_value(draft: dict[str, Any], map_id: str) -> Any:
    return draft["answers"].get(map_id, {}).get("value")


def set_answer(draft: dict[str, Any], map_id: str, value: Any, explanation: str | None = None) -> None:
    entry = draft["answers"].setdefault(map_id, {"map_id": map_id, "value": None, "answered": False})
    entry["value"] = value
    entry["answered"] = value is not None and value != ""
    if explanation is not None:
        entry["explanation"] = explanation
    elif value in {None, "No"}:
        entry.pop("explanation", None)


def render_field(row: dict[str, Any], draft: dict[str, Any]) -> None:
    map_id = row["Map ID"]
    prompt = str(row.get("Learner-facing question or instruction") or row.get("Exact source prompt or instruction") or map_id)
    source_prompt = str(row.get("Exact source prompt or instruction") or "")
    guidance = str(row.get("Short learner explanation") or "")
    control = str(row.get("Suggested answer control") or "long text")
    current = get_value(draft, map_id)
    widget_key = f"answer_{map_id}"

    st.markdown(f"**{prompt}**")
    if guidance and guidance != prompt:
        st.caption(guidance)
    if source_prompt and source_prompt.strip() != prompt.strip():
        with st.expander("Schedule 4 source wording"):
            st.write(source_prompt)

    if control == "display instruction only":
        st.info(source_prompt)
        return

    if control == "number":
        if map_id.endswith(".RATIO"):
            value = st.selectbox(
                "Ratio (1–10), if applicable",
                options=[None, *range(1, 11)],
                index=0 if current is None else int(current),
                format_func=lambda item: "Select a ratio" if item is None else str(item),
                key=widget_key,
            )
        else:
            value = st.number_input(
                "Estimated number of people",
                min_value=0,
                step=1,
                value=None if current is None else int(current),
                key=widget_key,
            )
        set_answer(draft, map_id, value)
        return

    if control == "yes-no-unknown" or control.startswith("yes-no-unknown "):
        value = st.selectbox(
            "Select one",
            options=[None, "Yes", "No", "Unknown"],
            index=0 if current is None else [None, "Yes", "No", "Unknown"].index(current),
            format_func=lambda item: "Select an answer" if item is None else item,
            key=widget_key,
        )
        explanation = None
        if value in {"Yes", "Unknown"} and (map_id in {"02.04", "02.05", "02.06"}):
            explanation = st.text_area(
                "Add details or evidence (if known)",
                value=draft["answers"].get(map_id, {}).get("explanation", ""),
                key=f"explanation_{map_id}",
            )
        set_answer(draft, map_id, value, explanation)
        return

    if control.startswith("single choice:"):
        choices = [item.strip() for item in control.split(":", 1)[1].split("/")]
        value = st.selectbox(
            "Select one",
            options=[None, *choices],
            index=0 if current is None else ([None, *choices].index(current)),
            format_func=lambda item: "Select an answer" if item is None else item.title(),
            key=widget_key,
        )
        set_answer(draft, map_id, value)
        return

    if control.startswith("repeatable stakeholder") or control.startswith("repeatable risk"):
        text = st.text_area(
            "Enter one item per line",
            value="\n".join(current or []),
            key=widget_key,
            help="The saved value will be a list of separate entries.",
        )
        value = [line.strip() for line in text.splitlines() if line.strip()]
        set_answer(draft, map_id, value if value else None)
        return

    value = st.text_area(
        "Your response",
        value=current or "",
        key=widget_key,
        height=120,
    )
    set_answer(draft, map_id, value if value.strip() else None)


@st.cache_data(show_spinner=False)
def load_assets() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows = load_question_map(MAP_PATH)
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    return rows, schema


if "draft" not in st.session_state:
    st.session_state.draft = new_draft()

st.title("Data Privacy Impact Assessment")
st.caption("Practical training tool based on the Nigeria Data Protection Act 2023 and GAID 2025 Schedule 4")
st.warning(
    "Training and drafting only. This application is not legal advice, an NDPC filing, "
    "an NDPC determination, or certified-DPO approval."
)
st.info("For this first build stage, answers stay in the current Streamlit session. Draft saving and export come later.")

try:
    rows, schema = load_assets()
except Exception as exc:
    st.error("The requirements pack could not be loaded. Check the files in requirements-pack/.")
    st.caption(f"Setup detail: {exc}")
    st.stop()

section_titles = {
    "01": "01 — General Background",
    "02": "02 — Nature of Processing",
}
section = st.sidebar.radio("Assessment section", options=list(section_titles), format_func=section_titles.get)
st.sidebar.caption("Sections 03–10 will be added in the next implementation stages.")
st.sidebar.caption("No answer is submitted to the NDPC or sent to an external service.")

if section == "02" and get_value(st.session_state.draft, "02.06") == "No":
    st.session_state.draft["answers"].pop("02.07", None)

section_rows = answerable_rows(rows, section)
visible_rows = [row for row in section_rows if visible_in_section(row, st.session_state.draft["answers"])]
heading = next((row.get("Exact Schedule 4 heading") for row in section_rows if row.get("Exact Schedule 4 heading")), section_titles[section])
st.header(str(heading))
st.caption(f"Section {section} of 10 · {len(visible_rows)} prompts currently displayed")

for row in visible_rows:
    render_field(row, st.session_state.draft)

if section == "02" and get_value(st.session_state.draft, "02.06") == "No":
    st.info("You indicated no cross-border transfer. Section 08 will still appear in the full assessment and export; transfer-specific details will be marked not applicable with your rationale.")

answered = sum(
    bool(st.session_state.draft["answers"].get(row["Map ID"], {}).get("answered"))
    for row in visible_rows
)
st.progress(answered / len(visible_rows) if visible_rows else 0.0, text=f"{answered} of {len(visible_rows)} displayed fields answered")

with st.expander("Legal and professional review boundary"):
    st.markdown(
        "- Act section 28 and GAID Article 28 are treated as distinct sources.\n"
        "- Schedule 4 assessment ratios are kept separate; no overall score is calculated.\n"
        "- Degree of risk and severity of harm will remain separate.\n"
        "- Human legal and certified-DPO review remains necessary where applicable."
    )

with st.expander("Official source links"):
    st.markdown(
        "- [Nigeria Data Protection Act 2023](https://ndpc.gov.ng/wp-content/uploads/2024/03/Nigeria_Data_Protection_Act_2023.pdf)\n"
        "- [NDPC GAID 2025](https://ndpc.gov.ng/wp-content/uploads/2025/07/NDP-ACT-GAID-2025-MARCH-20TH.pdf)"
    )
