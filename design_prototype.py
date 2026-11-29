"""DPIA Training Tool — Static Visual Screen Prototype (Design Review Only).

Run with:
    streamlit run design_prototype.py

This is a clearly labelled, non-production visual prototype demonstrating the
proposed full Schedule 4 assessment layout using purely fictional/synthetic data.
It does NOT persist drafts, calculate scores, or produce legal conclusions.
"""
from __future__ import annotations

import streamlit as st

st.set_page_config(
    page_title="DPIA Training Tool — Design Prototype",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Styling: clean desktop-first 2-column Schedule 4 layout + clear state badges
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    .proto-banner {
        background: #FEF3C7;
        border: 1px solid #D97706;
        border-left: 6px solid #B45309;
        color: #78350F;
        padding: 0.75rem 1rem;
        border-radius: 6px;
        margin-bottom: 1rem;
        font-size: 0.92rem;
    }
    .prompt-card {
        background: #F8FAFC;
        border: 1px solid #CBD5E1;
        border-radius: 6px;
        padding: 0.85rem 1rem;
        margin-bottom: 0.5rem;
    }
    .prompt-heading {
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: #475569;
        margin-bottom: 0.35rem;
    }
    .guidance-box {
        background: #EFF6FF;
        border-left: 4px solid #2563EB;
        padding: 0.55rem 0.8rem;
        border-radius: 4px;
        font-size: 0.86rem;
        color: #1E3A8A;
        margin-top: 0.6rem;
    }
    .badge {
        display: inline-block;
        padding: 0.15rem 0.5rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-right: 0.35rem;
        margin-bottom: 0.35rem;
    }
    .badge-id { background: #E2E8F0; color: #334155; font-family: monospace; }
    .badge-answered { background: #CCFBF1; color: #115E59; border: 1px solid #5EEAD4; }
    .badge-unanswered { background: #F1F5F9; color: #475569; border: 1px solid #94A3B8; }
    .badge-na { background: #F8FAFC; color: #64748B; border: 1px dashed #64748B; }
    .badge-mr { background: #FEF3C7; color: #92400E; border: 1px solid #F59E0B; }
    .badge-hj { background: #E0E7FF; color: #3730A3; border: 1px solid #A5B4FC; }
    .section-assessment-box {
        background: #FFFBEB;
        border: 1px solid #FDE68A;
        border-radius: 6px;
        padding: 0.9rem 1rem;
        margin-top: 1rem;
        margin-bottom: 0.75rem;
    }
    .block-divider {
        border-top: 2px solid #CBD5E1;
        margin: 1.25rem 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Navigation model (all 14 screens in Schedule 4 order)
# ---------------------------------------------------------------------------
SCREENS = [
    ("00", "00 · Start & Training Status"),
    ("01", "01 · General Background"),
    ("02", "02 · Nature of Processing"),
    ("03", "03 · Lawful Basis & Context"),
    ("04", "04 · Necessity & Proportionality"),
    ("05", "05 · Consultation of Stakeholders"),
    ("06", "06 · Identified / Potential Vulnerabilities"),
    ("06A", "06A · Degree of Risk & Severity of Harm"),
    ("07", "07 · Potential Disparate Outcomes"),
    ("08", "08 · Cross-Border Data Transfer"),
    ("09", "09 · Principles & Data Subjects' Rights"),
    ("10", "10 · Mitigation Recommendations"),
    ("10A", "10A · Final Assessment & Review"),
    ("R", "R · Review Before Export"),
    ("E", "E · Export Preview"),
]
SCREEN_KEYS = [k for k, _ in SCREENS]
SCREEN_LABELS = dict(SCREENS)

if "proto_screen" not in st.session_state:
    st.session_state.proto_screen = "02"


def go_to(screen_key: str) -> None:
    st.session_state.proto_screen = screen_key


# ---------------------------------------------------------------------------
# Helper renderers
# ---------------------------------------------------------------------------
def render_badges(
    map_id: str,
    state: str,
    manual_review: str | None = None,
    human_judgement: bool = False,
) -> None:
    parts = [f'<span class="badge badge-id">Map ID: {map_id}</span>']
    if state == "answered":
        parts.append('<span class="badge badge-answered">● Answered</span>')
    elif state == "unanswered":
        parts.append('<span class="badge badge-unanswered">○ Unanswered</span>')
    elif state == "na":
        parts.append('<span class="badge badge-na">⊘ Not applicable</span>')
    if human_judgement:
        parts.append('<span class="badge badge-hj">Human judgement required</span>')
    if manual_review:
        parts.append('<span class="badge badge-mr">⚑ Manual review: source/methodology ambiguity</span>')
    st.markdown("".join(parts), unsafe_allow_html=True)
    if manual_review:
        st.caption(f"⚑ Manual review note: {manual_review}")


def render_prompt_row(
    map_id: str,
    source_prompt: str,
    guidance: str,
    state: str,
    manual_review: str | None = None,
    human_judgement: bool = False,
):
    """Render Schedule 4 WHAT TO NOTE on the left and MATERIAL INFORMATION container on the right."""
    left, right = st.columns([5, 7], gap="medium")
    with left:
        st.markdown(
            f"""
            <div class="prompt-card">
                <div class="prompt-heading">Schedule 4 — What to Note (Verbatim)</div>
                <div>{source_prompt}</div>
                <div class="guidance-box">
                    <strong>Teaching guidance (not a legal requirement):</strong> {guidance}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right:
        render_badges(map_id, state, manual_review=manual_review, human_judgement=human_judgement)
    return right


def render_section_assessment(
    sec: str,
    verbatim_assessment_prompt: str,
    sample_narrative: str,
    sample_ratio: int | None,
) -> None:
    st.markdown('<div class="block-divider"></div>', unsafe_allow_html=True)
    st.subheader(f"Section {sec} — Assessment and Ratio (Schedule 4)")
    st.markdown(
        f"""
        <div class="section-assessment-box">
            <div class="prompt-heading">Schedule 4 — Assessment Instruction (Verbatim)</div>
            <div>{verbatim_assessment_prompt}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    col_a, col_r = st.columns([8, 4], gap="medium")
    with col_a:
        render_badges(
            f"{sec}.ASSESSMENT",
            "answered" if sample_narrative else "unanswered",
            manual_review=(
                'Schedule 4 does not define "adequate" or "reasonably required"; '
                "preserve the narrative without inventing a scoring rule."
            ),
            human_judgement=True,
        )
        st.text_area(
            f"Section {sec} adequacy assessment narrative",
            value=sample_narrative,
            height=110,
            key=f"proto_{sec}_assessment",
            placeholder="State whether the information available is adequate and give succinct, cogent reasons...",
        )
    with col_r:
        render_badges(
            f"{sec}.RATIO",
            "answered" if sample_ratio is not None else "unanswered",
            manual_review=(
                'Schedule 4 does not define "if applicable" or ratio interpretation; '
                "ratios are independent and never aggregated."
            ),
            human_judgement=True,
        )
        options = [None, *range(1, 11)]
        st.selectbox(
            "RATIO (If applicable) — Scale 1 to 10",
            options=options,
            index=0 if sample_ratio is None else sample_ratio,
            format_func=lambda x: "Blank / If applicable" if x is None else f"{x} / 10 (independent)",
            key=f"proto_{sec}_ratio",
        )
        st.caption("Teaching guidance: Independent section figure only. Never summed or averaged.")


def render_nav_footer(current_key: str) -> None:
    idx = SCREEN_KEYS.index(current_key)
    st.markdown('<div class="block-divider"></div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns([2, 3, 2])
    with c1:
        if idx > 0:
            prev_key = SCREEN_KEYS[idx - 1]
            st.button(
                f"← Back ({prev_key})",
                on_click=go_to,
                args=(prev_key,),
                use_container_width=True,
            )
    with c2:
        st.button(
            "Save Draft (disabled in static prototype)",
            disabled=True,
            use_container_width=True,
        )
    with c3:
        if idx < len(SCREEN_KEYS) - 1:
            next_key = SCREEN_KEYS[idx + 1]
            st.button(
                f"Continue ({next_key}) →",
                on_click=go_to,
                args=(next_key,),
                type="primary",
                use_container_width=True,
            )


# ---------------------------------------------------------------------------
# Persistent header disclaimer & sidebar navigation
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="proto-banner">
        <strong>STATIC VISUAL PROTOTYPE — SYNTHETIC TRAINING DATA ONLY</strong><br/>
        <strong>Training Draft — Not an official NDPC form, legal advice, NDPC filing, NDPC determination, or certified-DPO approval.</strong>
        No selection made in this interface authorises data processing. Draft persistence and automated scoring are intentionally omitted.
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("### DPIA Training Tool")
    st.caption("Design Prototype · Fictional Exercise")
    st.markdown("**Scenario:** Fictional Community Health Clinic — SMS Appointment Reminder Pilot")
    st.divider()
    selected = st.radio(
        "Assessment screens (Schedule 4 order)",
        options=SCREEN_KEYS,
        index=SCREEN_KEYS.index(st.session_state.proto_screen),
        format_func=lambda k: SCREEN_LABELS[k],
        key="proto_sidebar_radio",
    )
    if selected != st.session_state.proto_screen:
        st.session_state.proto_screen = selected
        st.rerun()
    st.divider()
    st.caption("Completion visibility (not a compliance score)")
    st.progress(0.42, text="Synthetic demo: 38 of 91 fields populated")
    st.caption("All 10 Schedule 4 ratios remain independent. Section 08 always stays visible.")


# ---------------------------------------------------------------------------
# Screen content
# ---------------------------------------------------------------------------
cur = st.session_state.proto_screen

if cur == "00":
    st.title("00 · Start & Training Status")
    st.caption("Application start screen · Source context from NDP Act 2023 s.28 and GAID 2025 Art.28")
    col1, col2 = st.columns(2)
    with col1:
        st.info(
            "**Nigeria Data Protection Act 2023, section 28**\n\n"
            "Establishes the statutory duty to conduct a DPIA where processing is likely to result "
            "in high risk to rights and freedoms. Under **s.28(2)**, prior consultation with the NDPC "
            "is a statutory obligation where high risk remains despite mitigation measures."
        )
    with col2:
        st.info(
            "**GAID 2025, Article 28 & Schedule 4**\n\n"
            "Sets out the operational DPIA template (Schedule 4, printed pp. 82–100) and provisions "
            "on filing, certified-DPO vetting, and signature. Applicability requires human legal/DPO review."
        )
    st.text_input("Draft title (application field)", value="Fictional Exercise — Community Clinic Appointment Reminders")
    st.text_input("Source version metadata (read-only)", value="NDP Act 2023 s.28 | GAID 2025 Art.28 & Schedule 4 (pp. 82–100)", disabled=True)

elif cur == "01":
    st.title("01 · GENERAL BACKGROUND")
    st.caption("Schedule 4 PDF p. 1 (printed p. 82)")
    right = render_prompt_row(
        "01.01",
        "Highlight the central work of the organisation, for processing of personal data and the major reasons for carrying out a DPIA.",
        "Describe what the organisation does, how this processing fits in, and why a DPIA is being undertaken.",
        state="answered",
    )
    with right:
        st.text_area(
            "Organisation overview and reasons for carrying out this DPIA",
            value=(
                "Fictional training scenario: Sunrise Community Clinic (fictional) operates an outpatient "
                "clinic and plans to introduce an automated SMS appointment reminder list. A DPIA is being "
                "practised because patient phone numbers and clinic department labels are processed at scale."
            ),
            height=130,
            key="proto_01_01",
        )
    render_section_assessment(
        "01",
        "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. E.g. if lack of material information on purpose limitation should make the processing score low in this particular metric on the scale of 1 to 10.",
        sample_narrative="Fictional example: Background summary identifies the clinic's core service and DPIA trigger, but retention schedule details are still pending confirmation.",
        sample_ratio=6,
    )

elif cur == "02":
    st.title("02 · NATURE OF ENVISAGED (OR ONGOING) PROCESSING:")
    st.caption("Schedule 4 PDF pp. 2–3 (printed pp. 83–84) · Demonstrates single-choice, yes/no/unknown, conditional follow-up, number, and long-text controls")

    r = render_prompt_row(
        "02.01",
        "Will data be processed automatically (e.g. by software) or manually (e.g. by people)?",
        "Note: 'Both' and 'Unknown' are application convenience options for mixed or undetermined cases, not quoted Schedule 4 categories.",
        state="answered",
    )
    with r:
        st.selectbox("Processing mode", ["Automated", "Manual", "Both", "Unknown"], index=2, key="proto_02_01")

    r = render_prompt_row(
        "02.04",
        "Is there a risk of the processing exceeding this intended scope?",
        "If Yes or Unknown, record a brief explanation of the scope-creep risk.",
        state="answered",
    )
    with r:
        scope_risk = st.selectbox("Risk of exceeding intended scope", ["Select an answer", "Yes", "No", "Unknown"], index=1, key="proto_02_04")
        if scope_risk in {"Yes", "Unknown"}:
            st.text_area(
                "Explain the scope-creep risk or uncertainty",
                value="Fictional note: Staff could repurpose reminder phone lists for general health campaign broadcasts without separate notice.",
                height=80,
                key="proto_02_04_exp",
            )

    r = render_prompt_row(
        "02.06",
        "Will this processing involve sending data to other countries (cross-border transfers)?",
        "Changing this to 'No' marks 02.07 Not Applicable, while Section 08 still remains visible in the assessment flow.",
        state="answered",
    )
    with r:
        xb = st.selectbox("Cross-border data transfer indicated", ["Select an answer", "Yes", "No", "Unknown"], index=2, key="proto_02_06")

    if xb in {"Yes", "Unknown"}:
        r = render_prompt_row(
            "02.07",
            "If data is transferred, what legal justification exists (e.g. contractual safeguard)?",
            "Summarise the transfer basis here; full transfer analysis takes place in Section 08.",
            state="unanswered",
        )
        with r:
            st.text_area("Transfer legal justification (summary)", value="", height=90, key="proto_02_07", placeholder="Enter transfer justification...")
    else:
        r = render_prompt_row(
            "02.07",
            "If data is transferred, what legal justification exists (e.g. contractual safeguard)?",
            "Marked Not Applicable because 02.06 is 'No'. The source prompt is still preserved in the export.",
            state="na",
        )
        with r:
            st.info("Not applicable — 02.06 is 'No'. Section 08 still remains visible in the assessment flow and export.")

    r = render_prompt_row(
        "02.10",
        "How many people will be affected by this data processing (estimated number)?",
        "Enter a whole-number estimate, or leave blank and reference a comparable situation in 02.11.",
        state="unanswered",
    )
    with r:
        st.number_input("Estimated number of affected individuals", min_value=0, step=1, value=None, key="proto_02_10")

    render_section_assessment(
        "02",
        "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to10) in relation to what is reasonably required. E.g. lack of material information on purpose limitation should make the processing score low on the scale of 1 to 10. E.g. lack of information on the capabilities or the processing medium in terms of collection of data, storage, access to data points or personal data files should make the processing score low in this particular metric on the scale of 1 to 10.",
        sample_narrative="",
        sample_ratio=None,
    )

elif cur == "03":
    st.title("03 · THE LAWFUL BASIS AND CONTEXT OF PROCESSING")
    st.caption("Schedule 4 PDF p. 4 (printed p. 85)")
    r = render_prompt_row(
        "03.01",
        "State the lawful basis for processing personal data such as consent, legal obligation, vital interest, legitimate interest and public interest. Give reasons for choosing your lawful basis for the processing.",
        "Identify the NDP Act 2023 lawful basis and justify why it applies here.",
        state="answered",
        human_judgement=True,
    )
    with r:
        st.text_area(
            "Lawful basis and justification",
            value="Fictional example: Explicit patient opt-in consent collected on the intake card, with an easy SMS opt-out.",
            height=110,
            key="proto_03_01",
        )
    r = render_prompt_row(
        "03.02",
        "Additional information as to any prior relationship with the data subject will be helpful. Describe the class of data subjects targeted by the processing.",
        "Describe any existing relationship and the data subject group.",
        state="unanswered",
    )
    with r:
        st.text_area("Prior relationship and target class of data subjects", value="", height=100, key="proto_03_02")
    render_section_assessment(
        "03",
        "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. E.g. lack of clear lawful basis and description of data subjects should make the processing score low in this particular metric on the scale of 1 to 10.",
        sample_narrative="Fictional example: Consent basis is stated, but prior-relationship details remain unanswered.",
        sample_ratio=5,
    )

elif cur == "04":
    st.title("04 · NECESSITY AND PROPORTIONALITY:")
    st.caption("Schedule 4 PDF p. 5 (printed p. 86) · Showing representative prompts (all 6 prompts + assessment/ratio specified in SCREEN_DESIGN.md)")
    r = render_prompt_row(
        "04.01",
        "Explain why the chosen processing method is essential for achieving the legal reason you have for using the data.",
        "Connect the processing method directly to the lawful purpose.",
        state="answered",
        human_judgement=True,
    )
    with r:
        st.text_area("Why this processing method is essential", value="Fictional example: SMS reminders reach outpatient attendees without requiring smartphone apps.", height=90, key="proto_04_01")
    r = render_prompt_row(
        "04.05",
        "Briefly state if you considered alternative methods.",
        "Record less intrusive alternatives evaluated.",
        state="unanswered",
        human_judgement=True,
    )
    with r:
        st.text_area("Alternative methods considered", value="", height=90, key="proto_04_05")
    render_section_assessment(
        "04",
        "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. E.g. lack of clear lawful basis and description of data subjects should make the processing score low in this particular metric on the scale of 1 to 10.",
        sample_narrative="",
        sample_ratio=None,
    )

elif cur == "05":
    st.title("05 · CONSULTATION OF STAKEHOLDERS:")
    st.caption("Schedule 4 PDF p. 6 (printed p. 87) · Demonstrates repeatable stakeholder list layout")
    r = render_prompt_row(
        "05.01",
        "Who are the stakeholders? The data subjects, Nigeria Data Protection Commission and the internal managers of the data processing (e.g. the Management level decision makers, Chief Information Security Officers, Data Protection Officers and users of the data processing medium).",
        "Add one stakeholder per row. Role and consultation status are optional training fields.",
        state="answered",
    )
    with r:
        st.data_editor(
            [
                {"Stakeholder / Group": "Outpatient representatives (fictional)", "Role (optional)": "Data subjects", "Consultation status (optional)": "Short paper survey planned"},
                {"Stakeholder / Group": "Clinic Records Lead (fictional)", "Role (optional)": "Internal manager", "Consultation status (optional)": "Interviewed"},
            ],
            num_rows="dynamic",
            use_container_width=True,
            key="proto_05_01",
        )
    render_section_assessment(
        "05",
        "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. E.g. lack of rigorous consultation on the Confidentiality, Integrity and Availability of data should make the processing score low in this particular metric on the scale of 1 to 10.",
        sample_narrative="Fictional example: Internal records lead consulted; data-subject survey not yet completed.",
        sample_ratio=4,
    )

elif cur == "06":
    st.title("06 · IDENTIFIED/POTENTIAL VULNERABILITIES")
    st.caption("Schedule 4 PDF pp. 7–8 (printed pp. 88–89)")
    r = render_prompt_row(
        "06.01",
        "Account for every possible risk including but not limited to possible inadvertence on the part of data subjects. State the risks to Data Confidentiality, Integrity and Availability.",
        "Include user inadvertence alongside Confidentiality, Integrity, and Availability threats.",
        state="answered",
    )
    with r:
        st.text_area(
            "Identified risks (including user inadvertence and CIA risks)",
            value="Fictional example: Shared household mobile phones could expose clinic appointment dates if SMS messages name sensitive specialties.",
            height=100,
            key="proto_06_01",
        )
    r = render_prompt_row(
        "06.02",
        "State the Data Subjects’ Vulnerability Indexes (DSVI) under the NDP ACT-GAID that may apply in the processing.",
        "Identify any applicable GAID vulnerability indexes.",
        state="unanswered",
    )
    with r:
        st.text_area("Applicable Data Subjects’ Vulnerability Indexes (DSVI)", value="", height=90, key="proto_06_02")
    render_section_assessment(
        "06",
        "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. Deficiency in the principles of data privacy and protection or lack of prompt remediation of data subjects’ complaints or resilient disaster recovery plan should be treated as high vulnerability. This should make the processing score very low in this particular metric on the scale of 1 to 10.",
        sample_narrative="",
        sample_ratio=None,
    )

elif cur == "06A":
    st.title("06A · Degree of Risk and Severity of Harm")
    st.caption("Schedule 4 PDF pp. 8–10 (printed pp. 89–91) · Two strictly separate selection blocks; never combined or scored")

    # Block A: Degree of Risk
    st.subheader("Block A — Degree of Risk and Potential Harm to Data Subjects - taking into consideration the protocols to be followed in the processing.")
    render_badges(
        "06.RISK.INSTRUCTION",
        "answered",
        manual_review="Schedule 4 provides descriptors but no decision algorithm or weighting. Keep Degree of Risk separate from Severity of Harm.",
        human_judgement=True,
    )
    st.info(
        "**Schedule 4 Instruction (Verbatim):** Choose the fact that approximates to your assessment of risk.\n\n"
        "**NOTE:** *Under NDP Act-GAID Ultimate or decisive credential means any information such as a password or a token. "
        "Once provided, it completes a transaction such as opening an email account, access to bank account or access to secure records.*"
    )
    risk_options = [
        ("06.RISK.REMOTE", "REMOTE – because personally identifiable information is: lawfully in the public domain/it is limited to nominal contact information (name, phone number and email address)/contains no sensitive personal data/ adequate measures have been put in place to guarantee its Confidentiality, Integrity and Availability and it contains no decisive or ultimate credential for authenticating valuable transactions."),
        ("06.RISK.POSSIBLE", "POSSIBLE - it contains decisive or ultimate credential for authenticating valuable transactions. PII may be accessed through extra-ordinary measures. Extra-Ordinary measures are measures that are beyond the state of the art or contained in directives given under public interest to address a clear and present danger or measures given under vital interest of a data subject or a third party."),
        ("06.RISK.PROBABLE", "PROBABLE - because it involves covert or over access to personally identifiable information. May or may not contain decisive or ultimate credential for authenticating valuable transactions. PII may be accessed through simple or complex measures. Simple or complex measures are measures that are available through existing software or through directives that are issued under a routine legal obligation."),
    ]
    st.radio(
        "Select one Degree of Risk option (Map IDs: 06.RISK.REMOTE / POSSIBLE / PROBABLE)",
        options=[code for code, _ in risk_options],
        index=0,
        format_func=lambda code: f"[{code}] {dict(risk_options)[code]}",
        key="proto_06_risk",
    )
    render_badges("06.RISK.REASONS", "answered", human_judgement=True)
    st.text_area(
        "Give succinct and cogent reasons for your choice: (Degree of Risk)",
        value="Fictional example: SMS reminders contain only appointment date/time and generic clinic name; no passwords, tokens, or diagnostic details are transmitted.",
        height=90,
        key="proto_06_risk_reasons",
    )

    st.markdown('<div class="block-divider"></div>', unsafe_allow_html=True)

    # Block B: Severity of Harm (strictly separate)
    st.subheader("Block B — Severity of harm")
    render_badges(
        "06.HARM.INSTRUCTION",
        "unanswered",
        manual_review="Schedule 4 provides descriptors but no decision algorithm or weighting. Keep Severity of Harm separate from Degree of Risk.",
        human_judgement=True,
    )
    st.info("**Schedule 4 Instruction (Verbatim):** Choose the fact that approximates to your assessment of harm to data subjects.")
    harm_options = [
        ("06.HARM.MARGINAL", "MARGINAL OR LOW – because the data processing does not involve sensitive personal data. The processing may not create any avenue through which the data subject may lose his or her life or livelihoods."),
        ("06.HARM.SIGNIFICANT", "SIGNIFICANT OR MODERATE – because the data processing involves sensitive personal data or the processing may create avenue through which the data subject may lose some marginal fraction of his or her valuables."),
        ("06.HARM.GRAVE", "GRAVE OR EXTREME OR ENORMOUS - because the data processing involves sensitive personal data, ultimate or decisive credentials. The processing may create an avenue through which the data subject may lose her life, all or substantial part of his or her livelihood."),
    ]
    st.radio(
        "Select one Severity of Harm option (Map IDs: 06.HARM.MARGINAL / SIGNIFICANT / GRAVE)",
        options=[code for code, _ in harm_options],
        index=None,
        format_func=lambda code: f"[{code}] {dict(harm_options)[code]}",
        key="proto_06_harm",
    )
    render_badges("06.HARM.REASONS", "unanswered", human_judgement=True)
    st.text_area(
        "Give succinct and cogent reasons for your choice: (Severity of Harm)",
        value="",
        height=90,
        key="proto_06_harm_reasons",
        placeholder="Explain the potential harm to data subjects independently from Degree of Risk...",
    )

elif cur == "07":
    st.title("07 · POTENTIAL DISPARATE OUTCOMES:")
    st.caption("Schedule 4 PDF p. 11 (printed p. 92)")
    r = render_prompt_row(
        "07.01",
        "Consider how data processing might intersect with other rights, particularly the right to human dignity. How can you mitigate risks to these rights?",
        "Examine intersections with dignity, non-discrimination, and other fundamental rights.",
        state="answered",
    )
    with r:
        st.text_area("Intersection with human dignity and other rights", value="Fictional example: Generic reminder wording avoids disclosing sensitive clinic departments on shared family phones.", height=100, key="proto_07_01")
    render_section_assessment(
        "07",
        "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. E.g. if lack of material information on the intersection of the processing with other fundamental rights and freedoms that are closely associated with the processing should make the processing score low in this particular metric on the scale of 1 to 10.",
        sample_narrative="",
        sample_ratio=None,
    )

elif cur == "08":
    st.title("08 · CROSS-BORDER DATA TRANSFER")
    st.caption("Schedule 4 PDF pp. 12–14 (printed pp. 93–95) · Always visible in flow; toggle 08.01 to preview conditional follow-ups and incomplete source prompt 08.04")

    r = render_prompt_row(
        "08.01",
        "Will Data Be Transferred Outside Nigeria?",
        "Section 08 always stays visible. Toggle between 'No' and 'Yes' to preview Not Applicable rationale vs. active transfer follow-ups.",
        state="answered",
    )
    with r:
        s08_transfer = st.selectbox("Will data be transferred outside Nigeria?", ["Yes", "No", "Unknown"], index=1, key="proto_08_01")

    if s08_transfer == "No":
        st.info(
            "You selected **No** for `08.01`. Section 08 remains visible in the assessment and export. "
            "Follow-up prompts `08.02`–`08.13` are marked **Not applicable** with your rationale below, and their verbatim wording is preserved in the exported document."
        )
        render_badges("08.02–08.13", "na")
        st.text_area(
            "Not-applicable rationale for transfer-specific follow-ups (08.02–08.13)",
            value="Fictional example: All clinic appointment records and SMS gateway routing remain strictly on servers hosted within Nigeria.",
            height=90,
            key="proto_08_na_rationale",
        )
    else:
        r = render_prompt_row(
            "08.02",
            "If yes, specify the countries where the data may be transferred.",
            "List every destination country, including cloud regions and sub-processors.",
            state="unanswered",
        )
        with r:
            st.text_area("Destination countries", value="", height=80, key="proto_08_02")

        r = render_prompt_row(
            "08.04",
            "If transferring to a country in respect of which the Commission has not made an adequacy decision.",
            "Source issue: this sentence is incomplete in the supplied Schedule 4 PDF. Preserve wording verbatim and record clarification for human legal review.",
            state="unanswered",
            manual_review="Schedule 4 source sentence is incomplete. Preserve its wording and request human clarification; do not infer a legal test.",
            human_judgement=True,
        )
        with r:
            st.text_area("Transfer to non-adequacy country (record notes / clarification)", value="", height=90, key="proto_08_04")

        r = render_prompt_row(
            "08.06",
            "Mention if non-citizens have the same data protection rights as citizens in those countries.",
            "Select Yes / No / Unknown and add a short explanation.",
            state="unanswered",
        )
        with r:
            st.selectbox("Equal data protection rights for non-citizens", ["Select an answer", "Yes", "No", "Unknown"], key="proto_08_06")
            st.text_input("Explanation / source note", key="proto_08_06_exp")

    render_section_assessment(
        "08",
        "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. E.g. lack of material information on the enjoyment of fundamental freedoms in line with international bill of rights should make the processing score low in this particular metric on the scale of 1 to 10.",
        sample_narrative="Fictional example: No cross-border transfer indicated; local-hosting rationale recorded.",
        sample_ratio=None,
    )

elif cur == "09":
    st.title("09 · GENERAL EVALUATION OF THE INTERPLAY OF DATA PROCESSING, PRINCIPLES OF DATA PROTECTION AND DATA SUBJECTS’ RIGHTS")
    st.caption("Schedule 4 PDF pp. 15–16 (printed pp. 96–97)")
    r = render_prompt_row(
        "09.04",
        "It is important to state whether or not the data controller or data processor is accountable to NDPC by way of registration and by filing annual NDP Act Compliance Audit Returns.",
        "Select Yes / No / Unknown and add explanatory details on registration and annual CAR filing.",
        state="answered",
        human_judgement=True,
    )
    with r:
        st.selectbox("NDPC registration and annual CAR accountability", ["Select an answer", "Yes", "No", "Unknown"], index=3, key="proto_09_04")
        st.text_area("Explanatory details", value="Fictional example: To be confirmed with the organisation's DPO during review.", height=80, key="proto_09_04_exp")
    render_section_assessment(
        "09",
        "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required, e.g. lack of material information on how EACH of the principles and rights operates within the context of the processing should make the processing score low in this particular metric on the scale of 1 to 10.",
        sample_narrative="",
        sample_ratio=None,
    )

elif cur == "10":
    st.title("10 · RECOMMENDATIONS FOR MITIGATION OF IDENTIFIED RISKS")
    st.caption("Schedule 4 PDF pp. 17–18 (printed pp. 98–99) · Demonstrates repeatable risk list and repeatable mitigation table")

    r = render_prompt_row(
        "10.01",
        "Risks: List all the potential problems identified during the DPIA related to data privacy (e.g. data breaches, unauthorised access.",
        "Add one identified privacy risk per row. (Unclosed parenthesis in Schedule 4 source preserved verbatim.)",
        state="answered",
    )
    with r:
        st.data_editor(
            [
                {"Identified Privacy Risk": "Unauthorised staff access to patient phone list (fictional)"},
                {"Identified Privacy Risk": "Disclosure of clinic visit via shared family handset (fictional)"},
            ],
            num_rows="dynamic",
            use_container_width=True,
            key="proto_10_01",
        )

    r = render_prompt_row(
        "10.02",
        "Mitigating Risks (Minimum Necessary): For each risk, explain the simplest and most effective technical and organisational method you will take to reduce the risk (e.g. strong passwords, access controls)",
        "Pair each risk with practical technical/organisational controls and residual-problem steps. No automatic sufficiency conclusion.",
        state="answered",
    )
    with r:
        st.data_editor(
            [
                {
                    "Linked Risk": "Unauthorised staff access (fictional)",
                    "Technical / Organisational Measure": "Role-based login and audit log",
                    "Residual-Problem Response": "Revoke access and notify DPO",
                    "Evidence Ref": "Fictional access policy",
                },
                {
                    "Linked Risk": "Shared handset disclosure (fictional)",
                    "Technical / Organisational Measure": "Omit clinical department from SMS text",
                    "Residual-Problem Response": "Offer opt-out to paper reminder card",
                    "Evidence Ref": "Fictional SMS template",
                },
            ],
            num_rows="dynamic",
            use_container_width=True,
            key="proto_10_02",
        )

    r = render_prompt_row(
        "10.05",
        'Sandboxes (Optional): Evaluate if using a “sandbox” (a simulated environment) to test the data processing activity before full implementation would be beneficial.',
        "Optional field per Schedule 4.",
        state="unanswered",
    )
    with r:
        st.text_area("Sandbox testing evaluation (Optional)", value="", height=80, key="proto_10_05")

    render_section_assessment(
        "10",
        "State in the column below whether or not the information available in all the steps above is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required, e.g. if lack of material information on purpose limitation should make the processing score low in this particular metric on the scale of 1 to 10.",
        sample_narrative="Fictional example: Core mitigations listed; insurance/liability and sandbox evaluation remain to be reviewed.",
        sample_ratio=6,
    )

elif cur == "10A":
    st.title("10A · Final Assessment and Frequency of Review")
    st.caption("Schedule 4 PDF pp. 18–19 (printed pp. 99–100)")

    st.warning(
        "**Training-draft limitation:** Selecting an option below records your draft view only. "
        "It is **not** NDPC approval, legal advice, or certified-DPO vetting. Under **NDP Act 2023 s.28(2)**, "
        "prior consultation with the NDPC is required where high risk remains despite mitigation measures."
    )

    st.subheader("FINAL ASSESSMENT: Select the facts that best align with your assessment")
    render_badges("10.FINAL.INSTRUCTION", "answered", human_judgement=True)
    final_opts = [
        ("10.FINAL.GO_AHEAD", "GO AHEAD: Data Processing may be carried out because the risk is remote and the recommendations are adequate in addressing the risks in the unlikely event of their occurrence. This assessment particularly takes into account the concrete evidence of necessity and proportionality of the processing, the high degree of enjoyment of data subject rights, data subjects may reasonably expect that their personal data may be processed under the lawful basis recognised by the NDP Act."),
        ("10.FINAL.MODIFY", "MODIFY DATA PROCESSING: Data Processing may be carried out subject to fundamental modifications as recommended in the DPIA. This assessment particularly takes into account the concrete evidence of necessity and proportionality of the processing and the high degree of enjoyment of data subject rights. Any derogation falls within the scope permitted under the 1999 Constitution of the Federal Republic of Nigeria or there are no derogations because the data subjects may reasonably expect that their personal data may be processed under the lawful basis recognised by the NDP Act."),
        ("10.FINAL.STOP", "STOP DATA PROCESSING: Data Processing should be stopped on the ground that the general nature of the processing appears to be unnecessary and disproportionate. The derogations may fall outside the scope permitted under 1999 Constitution of the Federal Republic of Nigeria. This assessment also takes into consideration other less intrusive methods of data processing, inherent risks and disparate outcomes of the processing."),
    ]
    st.radio(
        "Select one Final Assessment option",
        options=[k for k, _ in final_opts],
        index=1,
        format_func=lambda k: f"[{k}] {dict(final_opts)[k]}",
        key="proto_10_final",
    )

    st.markdown('<div class="block-divider"></div>', unsafe_allow_html=True)

    st.subheader("FREQUENCY OF REVIEW: State how frequently the DPIA should be reviewed and give succinct and cogent reasons for your choice.")
    render_badges("10.REVIEW.INSTRUCTION", "answered", human_judgement=True)
    review_opts = [
        ("10.REVIEW.MONTHLY", "Monthly"),
        ("10.REVIEW.BI_MONTHLY", "Bi-Monthly"),
        ("10.REVIEW.QUARTERLY", "Quarterly"),
        ("10.REVIEW.2_TIMES_IN_A_YEAR", "2 Times in a Year"),
        ("10.REVIEW.ANNUALLY", "Annually"),
        ("10.REVIEW.ONCE_IN_2_YEARS", "Once in 2 Years"),
        ("10.REVIEW.ONCE_IN_THE_LIFECYCLE_OF_THE_DATA_PROCESSING", "Once in the lifecycle of the Data Processing"),
    ]
    st.radio(
        "Select one Review Frequency option (all 7 Schedule 4 choices)",
        options=[k for k, _ in review_opts],
        index=4,
        format_func=lambda k: f"{dict(review_opts)[k]}  [{k}]",
        key="proto_10_review",
    )
    render_badges("10.REVIEW.REASONS", "answered", human_judgement=True)
    st.text_area(
        "GIVE COGENT AND SUCCINCT REASONS FOR YOUR CHOICE",
        value="Fictional example: Annual review aligns with the clinic's yearly audit cycle, with an earlier ad-hoc review if SMS vendor or data fields change.",
        height=90,
        key="proto_10_review_reasons",
    )

elif cur == "R":
    st.title("R · Review Before Export")
    st.caption("Application feature (not a GAID requirement) · Four separate review groups; no overall score")

    t1, t2, t3, t4 = st.tabs([
        "○ Unanswered Fields",
        "⊘ Not Applicable (Conditional)",
        "Human Judgement Items",
        "⚑ Manual Review (Source Ambiguities)",
    ])
    with t1:
        st.write("Representative unanswered fields in this synthetic demo:")
        st.markdown("- `02.10` — Estimated number of affected individuals")
        st.markdown("- `03.02` — Prior relationship and target class of data subjects")
        st.markdown("- `06.HARM.*` / `06.HARM.REASONS` — Severity of harm selection & reasons")
    with t2:
        st.write("Conditional fields marked Not Applicable (prompts retained in export):")
        st.markdown("- `02.07` — Transfer legal justification (`02.06 == No`)")
        st.markdown("- `08.02`–`08.13` — Cross-border follow-ups (`08.01 == No`; rationale recorded)")
    with t3:
        st.write("Routine professional/legal judgement items (distinct from unresolved-source warnings):")
        st.markdown("- `03.01` Lawful basis · `04.01`–`04.06` Necessity & proportionality · `10.FINAL.*` Final assessment")
    with t4:
        st.warning(
            "**Genuine unresolved source / methodology ambiguities requiring human review:**\n"
            "- `01.ASSESSMENT`–`10.ASSESSMENT` & `01.RATIO`–`10.RATIO`: Schedule 4 does not define 'adequate', 'reasonably required', 'if applicable', or any ratio aggregation rule.\n"
            "- `06A`: Schedule 4 provides risk/harm descriptors without a weighting or decision algorithm.\n"
            "- `08.04`: Incomplete sentence in supplied Schedule 4 PDF.\n"
            "- GAID Art.28(4),(12): Certified-DPO vetting and NDPC filing applicability require human confirmation."
        )

    st.subheader("Independent Section Ratios (Never Aggregated)")
    st.table([
        {"Section": "01", "Ratio": "6"},
        {"Section": "02", "Ratio": "Blank (If applicable)"},
        {"Section": "03", "Ratio": "5"},
        {"Section": "04", "Ratio": "Blank (If applicable)"},
        {"Section": "05", "Ratio": "4"},
        {"Section": "06", "Ratio": "Blank (If applicable)"},
        {"Section": "07", "Ratio": "Blank (If applicable)"},
        {"Section": "08", "Ratio": "Blank (If applicable)"},
        {"Section": "09", "Ratio": "Blank (If applicable)"},
        {"Section": "10", "Ratio": "6"},
    ])

elif cur == "E":
    st.title("E · Export Training Draft (Preview)")
    st.caption("Local document generation only · Never submits to the NDPC")
    st.warning("This prototype does not write files. Review the static DOCX and PDF templates in `templates/DPIA_Schedule4_Training_Draft.docx` and `templates/DPIA_Schedule4_Training_Draft.pdf`.")
    st.markdown(
        "- Preserves all 10 Schedule 4 headings and prompts in exact sequence (including Section 08).\n"
        "- Preserves separate Degree of Risk and Severity of Harm blocks.\n"
        "- Preserves all 3 Final Assessment options and all 7 Review Frequency choices.\n"
        "- Appends Exceptions / Review Appendix (unanswered Map IDs & manual-review flags).\n"
        "- Leaves Certified-DPO vetting, accreditation, signature, and date fields **blank** for human completion."
    )

render_nav_footer(cur)
