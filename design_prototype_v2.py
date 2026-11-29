"""DPIA Training Tool — Schedule 4 continuous-layout pilot.

Run with:
    streamlit run design_prototype_v2.py

This is a visual training prototype for Schedule 4 Sections 01 through 06A. It does
not save, score, export, file, approve, or provide legal advice.
"""
from __future__ import annotations

import streamlit as st


st.set_page_config(
    page_title="DPIA Training Tool — Schedule 4 pilot",
    page_icon="▦",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown(
    """
    <style>
    :root { --ink: #17212b; --muted: #52606d; --line: #82998a; --green: #245f49; --pale: #f3f5dc; --assessment: #f7f1c9; }
    .stApp { background: #ffffff; color: var(--ink); }
    .block-container { max-width: 1500px; padding-top: 2rem; padding-bottom: 4rem; }
    h1, h2, h3 { color: var(--green); letter-spacing: -0.02em; }
    .page-title { box-sizing: border-box; width: 100%; margin: 0 auto .35rem !important; color: var(--green); font-size: 2rem !important; line-height: 1.2; text-align: center !important; }
    .intro-line { color: var(--muted); font-size: 12pt; line-height: 1.4; margin: 0 0 1.7rem; text-align: center; }
    .section-table { margin-top: 2rem; }
    html, body, [data-testid="stAppViewContainer"] { scroll-padding-top: 4.5rem; }
    #section-01, #section-02, #section-03, #section-04, #section-05, #section-06, #section-06a { scroll-margin-top: 4.5rem; }
    .section-title { box-sizing: border-box; width: 100%; min-height: 2.8rem; display: flex; align-items: center; justify-content: center !important; background: var(--green); color: white; font-weight: 700; font-size: 14pt !important; line-height: 1.25; padding: .65rem .8rem; text-align: center !important; overflow-wrap: anywhere; }
    .section-title span, .column-head span, .sn span { display: block; width: 100%; text-align: center !important; }
    .column-head { box-sizing: border-box; width: 100%; background: var(--pale); color: var(--green); font-weight: 700; font-size: 12pt !important; min-height: 2.45rem; padding: .62rem .8rem; display: flex; align-items: center; justify-content: center !important; text-align: center !important; }
    .column-head p, .section-title p { margin: 0; }
    .prompt, .assessment, .ratio-label, .stMarkdown, .stCaption { font-size: 12pt; }
    .prompt { box-sizing: border-box; width: 100%; padding: .45rem .7rem; line-height: 1.45; color: var(--ink); overflow-wrap: anywhere; word-break: normal; white-space: normal; text-align: justify; text-justify: inter-word; }
    .sn { box-sizing: border-box; width: 100%; min-height: 3rem; display: flex; align-items: center; justify-content: center !important; font-weight: 700; color: var(--green); padding: .45rem .35rem; text-align: center !important; font-size: 12pt !important; }
    .row-rule { display: none; }
    .assessment { background: var(--assessment); border: 1px solid var(--line); padding: .75rem .85rem; margin-top: 1rem; line-height: 1.45; }
    .assessment-title { font-weight: 700; color: var(--green); margin-bottom: .35rem; font-size: 12pt; }
    .ratio-label { font-weight: 700; color: var(--green); padding: .65rem .7rem; }
    /* Streamlit columns form the table cells. Remove their built-in gutters and close every cell edge. */
    div[data-testid="stHorizontalBlock"] { --column-gap: 0rem !important; display: flex !important; align-items: stretch !important; gap: 0rem !important; column-gap: 0rem !important; row-gap: 0rem !important; }
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] { box-sizing: border-box; display: flex !important; flex-direction: column !important; align-self: stretch !important; border: 1px solid var(--line) !important; border-radius: 0 !important; min-width: 0; margin: 0 !important; padding: 0 !important; overflow: visible !important; }
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:not(:last-child) { border-right: 0 !important; }
    div[data-testid="stColumn"] > div { min-width: 0; width: 100%; }
    div[data-testid="stColumn"] > div[data-testid="stVerticalBlock"] { flex: 1 1 auto; }
    div[data-testid="stTextArea"] textarea, div[data-testid="stNumberInput"] input, div[data-testid="stSelectbox"] input, div[data-testid="stRadio"] label p, div[data-testid="stRadio"] label span { font-size: 12pt !important; }
    div[data-testid="stRadio"] { padding: .35rem .7rem; }
    div[data-testid="stSidebar"] { background: #f7f9fa; }
    .dpia-sidebar-title { margin: 0 0 .2rem; color: var(--green); font-size: 1.35rem; line-height: 1.15; }
    .dpia-sidebar-description { margin: 0 0 1rem; color: var(--muted); font-size: .86rem; line-height: 1.4; }
    .dpia-sidebar-nav { display: flex; flex-direction: column; gap: .45rem; }
    div[data-testid="stSidebar"] a.dpia-nav-card {
        box-sizing: border-box;
        display: flex;
        align-items: center;
        width: 100%;
        min-height: 2.75rem;
        padding: .62rem .7rem;
        border: 1px solid var(--line);
        border-radius: .35rem;
        background: #ffffff;
        color: var(--green);
        font-size: .91rem;
        font-weight: 650;
        line-height: 1.25;
        text-decoration: none;
        overflow-wrap: anywhere;
        transition: background-color .15s ease, border-color .15s ease, box-shadow .15s ease, color .15s ease;
    }
    div[data-testid="stSidebar"] a.dpia-nav-card:hover {
        background: var(--pale);
        border-color: var(--green);
        color: var(--green);
    }
    div[data-testid="stSidebar"] a.dpia-nav-card:focus-visible {
        outline: 3px solid #8bb8a0;
        outline-offset: 2px;
        background: var(--pale);
        border-color: var(--green);
    }
    body:has(#section-01:target) div[data-testid="stSidebar"] a[href="#section-01"],
    body:has(#section-02:target) div[data-testid="stSidebar"] a[href="#section-02"],
    body:has(#section-03:target) div[data-testid="stSidebar"] a[href="#section-03"],
    body:has(#section-04:target) div[data-testid="stSidebar"] a[href="#section-04"],
    body:has(#section-05:target) div[data-testid="stSidebar"] a[href="#section-05"],
    body:has(#section-06:target) div[data-testid="stSidebar"] a[href="#section-06"],
    body:has(#section-06a:target) div[data-testid="stSidebar"] a[href="#section-06a"] {
        background: var(--pale);
        border-color: var(--green);
        box-shadow: inset .25rem 0 0 var(--green);
    }
    @media (max-width: 900px) {
        .block-container { padding-left: .75rem; padding-right: .75rem; }
        div[data-testid="stHorizontalBlock"] { flex-direction: column !important; align-items: stretch !important; }
        div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] { flex: 1 1 100% !important; width: 100% !important; max-width: 100% !important; border: 1px solid var(--line) !important; border-radius: 0 !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def table_header(anchor: str, number: str, heading: str) -> None:
    section_number, section_heading = st.columns([0.10, 0.90], gap=None, border=True)
    with section_number:
        st.markdown(f'<div id="{anchor}" class="section-title"><span>{number}</span></div>', unsafe_allow_html=True)
    with section_heading:
        st.markdown(f'<div class="section-title"><span>{heading}</span></div>', unsafe_allow_html=True)
    left, middle, right = st.columns([0.10, 0.42, 0.48], gap=None, border=True)
    for column, label in zip((left, middle, right), ("S/N", "WHAT TO NOTE", "MATERIAL INFORMATION")):
        with column:
            st.markdown(f'<div class="column-head"><span>{label}</span></div>', unsafe_allow_html=True)


def text_row(number: str, prompt: str, label: str, *, height: int = 110) -> None:
    left, middle, right = st.columns([0.10, 0.42, 0.48], gap=None, border=True)
    with left:
        st.markdown(f'<div class="sn"><span>{number}</span></div>', unsafe_allow_html=True)
    with middle:
        st.markdown(f'<div class="prompt">{prompt}</div>', unsafe_allow_html=True)
    with right:
        st.text_area(label, height=height, label_visibility="collapsed", key=label)
    st.markdown('<div class="row-rule"></div>', unsafe_allow_html=True)


def choice_row(number: str, prompt: str, label: str, options: list[str], *, horizontal: bool = True) -> str | None:
    left, middle, right = st.columns([0.10, 0.42, 0.48], gap=None, border=True)
    with left:
        st.markdown(f'<div class="sn"><span>{number}</span></div>', unsafe_allow_html=True)
    with middle:
        st.markdown(f'<div class="prompt">{prompt}</div>', unsafe_allow_html=True)
    with right:
        value = st.radio(label, options, index=None, horizontal=horizontal, label_visibility="collapsed", key=label)
    st.markdown('<div class="row-rule"></div>', unsafe_allow_html=True)
    return value


def assessment_block(instruction: str, key: str) -> None:
    st.markdown(f'<div class="assessment"><div class="assessment-title">ASSESSMENT</div>{instruction}</div>', unsafe_allow_html=True)
    left, middle, right = st.columns([0.10, 0.42, 0.48], gap=None, border=True)
    with right:
        st.text_area("Assessment narrative", height=130, label_visibility="collapsed", key=f"{key}.assessment")
    st.markdown('<div class="row-rule"></div>', unsafe_allow_html=True)
    ratio_left, ratio_middle, ratio_right = st.columns([0.10, 0.42, 0.48], gap=None, border=True)
    with ratio_middle:
        st.markdown('<div class="ratio-label">RATIO (If applicable)</div>', unsafe_allow_html=True)
    with ratio_right:
        st.selectbox("Ratio", ["", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10"], index=0, label_visibility="collapsed", key=f"{key}.ratio")
    st.markdown('<div class="row-rule"></div>', unsafe_allow_html=True)


with st.sidebar:
    st.markdown('<h2 class="dpia-sidebar-title">DPIA Demo</h2>', unsafe_allow_html=True)
    st.markdown(
        '<p class="dpia-sidebar-description">Based on NDPA 2023, section 28, and GAID 2025, Article 28 and Schedule 4.</p>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '''
        <nav class="dpia-sidebar-nav" aria-label="DPIA sections">
            <a class="dpia-nav-card" href="#section-01">01 · General Background</a>
            <a class="dpia-nav-card" href="#section-02">02 · Nature of Envisaged (or Ongoing) Processing</a>
            <a class="dpia-nav-card" href="#section-03">03 · The Lawful Basis and Context of Processing</a>
            <a class="dpia-nav-card" href="#section-04">04 · Necessity and Proportionality</a>
            <a class="dpia-nav-card" href="#section-05">05 · Consultation of Stakeholders</a>
            <a class="dpia-nav-card" href="#section-06">06 · Identified/Potential Vulnerabilities</a>
            <a class="dpia-nav-card" href="#section-06a">06A · Degree of Risk and Potential Harm</a>
        </nav>
        ''',
        unsafe_allow_html=True,
    )


st.markdown('<h1 class="page-title">Data Privacy Impact Assessment</h1>', unsafe_allow_html=True)
st.markdown(
    '<div class="intro-line">A practical DPIA demonstration based on Section 28 of the NDPA 2023, Article 28 and Schedule 4 of the GAID 2025.</div>',
    unsafe_allow_html=True,
)

table_header("section-01", "01", "GENERAL BACKGROUND")
text_row(
    "01",
    "Highlight the central work of the organisation, for processing of personal data and the major reasons for carrying out a DPIA.",
    "General background response",
    height=150,
)
assessment_block(
    "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. E.g. if lack of material information on purpose limitation should make the processing score low in this particular metric on the scale of 1 to 10.",
    "section-01",
)

table_header("section-02", "02", "NATURE OF ENVISAGED (OR ONGOING) PROCESSING:")
choice_row(
    "02",
    "Will data be processed automatically (e.g. by software) or manually (e.g. by people)?",
    "Processing mode",
    ["Automated", "Manual", "Both", "Unknown"],
)
text_row("", "What specific areas or types of data will be processed (e.g. customer data, employee data)?", "Areas or types of data")
text_row("", "Who will this data be about (e.g. all customers, specific employee groups)?", "Data subjects")

scope_answer = choice_row("", "Is there a risk of the processing exceeding this intended scope?", "Scope risk", ["Yes", "No", "Unknown"])
if scope_answer in {"Yes", "Unknown"}:
    text_row("", "Explain the scope risk or uncertainty.", "Scope risk details", height=90)

third_party_answer = choice_row("", "Will any third-party companies be involved in processing the data?", "Third-party involvement", ["Yes", "No", "Unknown"])
if third_party_answer in {"Yes", "Unknown"}:
    text_row("", "Provide details of the third-party companies involved.", "Third-party details", height=90)

transfer_answer = choice_row("", "Will this processing involve sending data to other countries (cross-border transfers)?", "Cross-border transfer", ["Yes", "No", "Unknown"])
if transfer_answer in {"Yes", "Unknown"}:
    text_row("", "If data is transferred, what legal justification exists (e.g. contractual safeguard)?", "Transfer legal justification", height=100)
elif transfer_answer == "No":
    left, middle, right = st.columns([0.10, 0.42, 0.48], gap=None, border=True)
    with middle:
        st.markdown('<div class="prompt"><strong>If data is transferred, what legal justification exists (e.g. contractual safeguard)?</strong></div>', unsafe_allow_html=True)
    with right:
        st.info("Not applicable because 02.06 is No.")
        st.text_area("Not applicable rationale", height=90, label_visibility="collapsed", key="Transfer legal justification rationale")
    st.markdown('<div class="row-rule"></div>', unsafe_allow_html=True)
else:
    left, middle, right = st.columns([0.10, 0.42, 0.48], gap=None, border=True)
    with middle:
        st.markdown('<div class="prompt"><strong>If data is transferred, what legal justification exists (e.g. contractual safeguard)?</strong></div>', unsafe_allow_html=True)
    with right:
        st.caption("Select Yes, No, or Unknown above to determine whether this response applies.")
    st.markdown('<div class="row-rule"></div>', unsafe_allow_html=True)

text_row("", "Considering the processing method and data types, what are the potential risks to data subjects (e.g. unauthorised access, discrimination)?", "Potential risks", height=130)
text_row("", "What specific types of data will be processed (e.g., names, email addresses, financial data)?", "Specific data types")

left, middle, right = st.columns([0.10, 0.42, 0.48], gap=None, border=True)
with middle:
    st.markdown('<div class="prompt">How many people will be affected by this data processing (estimated number)?</div>', unsafe_allow_html=True)
with right:
    st.number_input("Estimated affected people", min_value=0, step=1, value=None, label_visibility="collapsed", key="Estimated affected people")
st.markdown('<div class="row-rule"></div>', unsafe_allow_html=True)

text_row("", "You can reference similar situations if there are no existing numbers.", "Comparable situation reference", height=90)
assessment_block(
    "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to10) in relation to what is reasonably required. E.g. lack of material information on purpose limitation should make the processing score low on the scale of 1 to 10. E.g. lack of information on the capabilities or the processing medium in terms of collection of data, storage, access to data points or personal data files should make the processing score low in this particular metric on the scale of 1 to 10.",
    "section-02",
)

table_header("section-03", "03", "THE LAWFUL BASIS AND CONTEXT OF PROCESSING")
text_row(
    "01",
    "State the lawful basis for processing personal data such as consent, legal obligation, vital interest, legitimate interest and public interest. Give reasons for choosing your lawful basis for the processing.",
    "Lawful basis and reasons",
    height=150,
)
text_row(
    "02",
    "Additional information as to any prior relationship with the data subject will be helpful. Describe the class of data subjects targeted by the processing.",
    "Prior relationship and data subjects",
    height=130,
)
assessment_block(
    "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. E.g. lack of clear lawful basis and description of data subjects should make the processing score low in this particular metric on the scale of 1 to 10.",
    "section-03",
)

table_header("section-04", "04", "NECESSITY AND PROPORTIONALITY:")
text_row(
    "01",
    "Explain why the chosen processing method is essential for achieving the legal reason you have for using the data.",
    "Essential processing method",
    height=130,
)
text_row(
    "02",
    "Briefly explain how it directly helps you achieve your goal.",
    "Direct contribution to goal",
    height=110,
)
text_row(
    "03",
    "Describe how you will keep data secure and respect people’s privacy while processing it.",
    "Security and privacy",
    height=130,
)
text_row(
    "04",
    "Mention practices common in democratic societies for data protection.",
    "Democratic data-protection practices",
    height=110,
)
text_row(
    "05",
    "Briefly state if you considered alternative methods.",
    "Alternative methods considered",
    height=110,
)
text_row(
    "06",
    "Explain why these other methods would not be effective in achieving your legal purpose.",
    "Why other methods would not be effective",
    height=130,
)
assessment_block(
    "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. E.g. lack of clear lawful basis and description of data subjects should make the processing score low in this particular metric on the scale of 1 to 10.",
    "section-04",
)

table_header("section-05", "05", "CONSULTATION OF STAKEHOLDERS:")
text_row(
    "",
    "Who are the stakeholders? The data subjects, Nigeria Data Protection Commission and the internal managers of the data processing (e.g. the Management level decision makers, Chief Information Security Officers, Data Protection Officers and users of the data processing medium).<br><br>You may rely on surveys, carry out assessment, review instructions from Original Equipment Manufacturers and where necessary interact with them. Seek information on what can make the medium function optimally or malfunction. Seek information as to data Confidentiality, Integrity and Availability.",
    "Stakeholder consultation response",
    height=250,
)
assessment_block(
    "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. E.g. lack of rigorous consultation on the Confidentiality, Integrity and Availability of data should make the processing score low in this particular metric on the scale of 1 to 10.",
    "section-05",
)

table_header("section-06", "06", "IDENTIFIED/POTENTIAL VULNERABILITIES")
text_row(
    "",
    "Account for every possible risk including but not limited to possible inadvertence on the part of data subjects. State the risks to Data Confidentiality, Integrity and Availability.<br><br>State the Data Subjects’ Vulnerability Indexes (DSVI) under the NDP ACT-GAID that may apply in the processing.<br><br>Examine efficiency or promptness in remediation process for data subjects and disaster recovery. Efficiency may be measured by the time it takes a complaint to be resolved, the satisfaction of the data subject and usefulness of the resolution taking into consideration the urgency of the complaint at the material time.<br><br>Examine the technical capacity of persons involved in data processing - whether they are conversant with technical and organisational measures for data protection that are relevant to the level of their involvement.<br><br>E.g. data rectification or data subject access request towards: admission into university, travelling, seeking medical service or preventing fraud or alleviating deprivation should be addressed urgently. A resolution which fails to address the urgency in cases such as the above lacks merit.",
    "Vulnerability assessment response",
    height=430,
)
assessment_block(
    "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. Deficiency in the principles of data privacy and protection or lack of prompt remediation of data subjects’ complaints or resilient disaster recovery plan should be treated as high vulnerability. This should make the processing score very low in this particular metric on the scale of 1 to 10.",
    "section-06",
)

table_header("section-06a", "06A", "DEGREE OF RISK AND POTENTIAL HARM TO DATA SUBJECTS - TAKING INTO CONSIDERATION THE PROTOCOLS TO BE FOLLOWED IN THE PROCESSING.")
choice_row(
    "",
    "Choose the fact that approximates to your assessment of risk<br><br>NOTE: Under NDP Act-GAID Ultimate or decisive credential means any information such as a password or a token. Once provided, it completes a transaction such as opening an email account, access to bank account or access to secure records.",
    "Degree of risk",
    [
        "REMOTE – because personally identifiable information is: lawfully in the public domain/it is limited to nominal contact information (name, phone number and email address)/contains no sensitive personal data/adequate measures have been put in place to guarantee its Confidentiality, Integrity and Availability and it contains no decisive or ultimate credential for authenticating valuable transactions. Mark here if this is your choice",
        "POSSIBLE - it contains decisive or ultimate credential for authenticating valuable transactions. PII may be accessed through extra-ordinary measures. Extra-Ordinary measures are measures that are beyond the state of the art or contained in directives given under public interest to address a clear and present danger or measures given under vital interest of a data subject or a third party. Mark here if this is your choice:",
        "PROBABLE - because it involves covert or over access to personally identifiable information. May or may not contain decisive or ultimate credential for authenticating valuable transactions. PII may be accessed through simple or complex measures. Simple or complex measures are measures that are available through existing software or through directives that are issued under a routine legal obligation. Mark here if this is your choice:",
    ],
    horizontal=False,
)
text_row("", "Give succinct and cogent reasons for your choice:", "Degree of risk reasons", height=130)

choice_row(
    "",
    "Choose the fact that approximates to your assessment of harm to data subjects.",
    "Severity of harm",
    [
        "MARGINAL OR LOW – because the data processing does not involve sensitive personal data. The processing may not create any avenue through which the data subject may lose his or her life or livelihoods. Mark here if this is your choice:",
        "SIGNIFICANT OR MODERATE – because the data processing involves sensitive personal data or the processing may create avenue through which the data subject may lose some marginal fraction of his or her valuables. Mark here if this is your choice:",
        "GRAVE OR EXTREME OR ENORMOUS - because the data processing involves sensitive personal data, ultimate or decisive credentials. The processing may create an avenue through which the data subject may lose her life, all or substantial part of his or her livelihood. Mark here if this is your choice:",
    ],
    horizontal=False,
)
text_row("", "Give succinct and cogent reasons for your choice:", "Severity of harm reasons", height=130)
