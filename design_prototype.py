"""DPIA Training Tool — Static Visual Screen Prototype (Design Review Only).

Run with:
    streamlit run design_prototype.py

This is a clearly labelled, non-production visual prototype demonstrating the
proposed full Schedule 4 assessment layout across all 91 answerable Map IDs
using purely fictional/synthetic data. It does NOT persist drafts, export
documents, calculate scores, or produce legal conclusions.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import streamlit as st

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from dpia_tool.question_map import load_question_map

MAP_PATH = ROOT / "requirements-pack" / "DPIA_Schedule4_Question_and_Screen_Map.xlsx"

# ---------------------------------------------------------------------------
# Navigation model (all 15 screens in Schedule 4 order)
# ---------------------------------------------------------------------------
SCREENS: list[tuple[str, str]] = [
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

SECTION_PAGE_REFS: dict[str, str] = {
    "01": "Schedule 4 PDF p. 1 (printed p. 82)",
    "02": "Schedule 4 PDF pp. 2–3 (printed pp. 83–84)",
    "03": "Schedule 4 PDF p. 4 (printed p. 85)",
    "04": "Schedule 4 PDF p. 5 (printed p. 86)",
    "05": "Schedule 4 PDF p. 6 (printed p. 87)",
    "06": "Schedule 4 PDF pp. 7–8 (printed pp. 88–89)",
    "06A": "Schedule 4 PDF pp. 8–10 (printed pp. 89–91)",
    "07": "Schedule 4 PDF p. 11 (printed p. 92)",
    "08": "Schedule 4 PDF pp. 12–14 (printed pp. 93–95)",
    "09": "Schedule 4 PDF pp. 15–16 (printed pp. 96–97)",
    "10": "Schedule 4 PDF pp. 17–18 (printed pp. 98–99)",
    "10A": "Schedule 4 PDF pp. 18–19 (printed pp. 99–100)",
}

# Full verbatim Schedule 4 PDF assessment instructions (restoring section-specific
# E.g. sentences truncated in Question Map; source typos preserved verbatim).
VERBATIM_ASSESSMENT_PROMPTS: dict[str, str] = {
    "01.ASSESSMENT": (
        "State in the column below whether or not the information available is adequate. "
        "Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale "
        "of 1 to 10) in relation to what is reasonably required. E.g. if lack of material "
        "information on purpose limitation should make the processing score low in this "
        "particular metric on the scale of 1 to 10."
    ),
    "02.ASSESSMENT": (
        "State in the column below whether or not the information available is adequate. "
        "Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale "
        "of 1 to10) in relation to what is reasonably required. E.g. lack of material information "
        "on purpose limitation should make the processing score low on the scale of 1 to 10. "
        "E.g. lack of information on the capabilities or the processing medium in terms of "
        "collection of data, storage, access to data points or personal data files should make "
        "the processing score low in this particular metric on the scale of 1 to 10."
    ),
    "03.ASSESSMENT": (
        "State in the column below whether or not the information available is adequate. "
        "Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale "
        "of 1 to 10) in relation to what is reasonably required. E.g. lack of clear lawful basis "
        "and description of data subjects should make the processing score low in this particular "
        "metric on the scale of 1 to 10."
    ),
    "04.ASSESSMENT": (
        "State in the column below whether or not the information available is adequate. "
        "Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale "
        "of 1 to 10) in relation to what is reasonably required. E.g. lack of clear lawful basis "
        "and description of data subjects should make the processing score low in this particular "
        "metric on the scale of 1 to 10."
    ),
    "05.ASSESSMENT": (
        "State in the column below whether or not the information available is adequate. "
        "Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale "
        "of 1 to 10) in relation to what is reasonably required. E.g. lack of rigorous "
        "consultation on the Confidentiality, Integrity and Availability of data should make "
        "the processing score low in this particular metric on the scale of 1 to 10."
    ),
    "06.ASSESSMENT": (
        "State in the column below whether or not the information available is adequate. "
        "Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale "
        "of 1 to 10) in relation to what is reasonably required. Deficiency in the principles of "
        "data privacy and protection or lack of prompt remediation of data subjects’ complaints "
        "or resilient disaster recovery plan should be treated as high vulnerability. This should "
        "make the processing score very low in this particular metric on the scale of 1 to 10."
    ),
    "07.ASSESSMENT": (
        "State in the column below whether or not the information available is adequate. "
        "Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale "
        "of 1 to 10) in relation to what is reasonably required. E.g. if lack of material "
        "information on the intersection of the processing with other fundamental rights and "
        "freedoms that are closely associated with the processing should make the processing "
        "score low in this particular metric on the scale of 1 to 10."
    ),
    "08.ASSESSMENT": (
        "State in the column below whether or not the information available is adequate. "
        "Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale "
        "of 1 to 10) in relation to what is reasonably required. E.g. lack of material "
        "information on the enjoyment of fundamental freedoms in line with international bill "
        "of rights should make the processing score low in this particular metric on the scale "
        "of 1 to 10."
    ),
    "09.ASSESSMENT": (
        "State in the column below whether or not the information available is adequate. "
        "Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale "
        "of 1 to 10) in relation to what is reasonably required, e.g. lack of material "
        "information on how EACH of the principles and rights operates within the context of "
        "the processing should make the processing score low in this particular metric on the "
        "scale of 1 to 10."
    ),
    "10.ASSESSMENT": (
        "State in the column below whether or not the information available in all the steps "
        "above is adequate. Provide succinct and cogent reasons for your assessment. Provide "
        "ratio (on the scale of 1 to 10) in relation to what is reasonably required, e.g. if "
        "lack of material information on purpose limitation should make the processing score "
        "low in this particular metric on the scale of 1 to 10."
    ),
}

# Authoritative Schedule 4 PDF display order for grouped single-choice options
RISK_OPTION_ORDER = ["06.RISK.REMOTE", "06.RISK.POSSIBLE", "06.RISK.PROBABLE"]
HARM_OPTION_ORDER = ["06.HARM.MARGINAL", "06.HARM.SIGNIFICANT", "06.HARM.GRAVE"]
FINAL_OPTION_ORDER = ["10.FINAL.GO_AHEAD", "10.FINAL.MODIFY", "10.FINAL.STOP"]
REVIEW_OPTION_ORDER = [
    "10.REVIEW.MONTHLY",
    "10.REVIEW.BI_MONTHLY",
    "10.REVIEW.QUARTERLY",
    "10.REVIEW.2_TIMES_IN_A_YEAR",
    "10.REVIEW.ANNUALLY",
    "10.REVIEW.ONCE_IN_2_YEARS",
    "10.REVIEW.ONCE_IN_THE_LIFECYCLE_OF_THE_DATA_PROCESSING",
]
SECTION_08_CONDITIONAL_IDS = [f"08.{i:02d}" for i in range(2, 14)]

# Concise learner-facing answer labels (distinct from verbatim Schedule 4 prompts)
LEARNER_LABELS: dict[str, str] = {
    "01.01": "Organisation overview and reasons for carrying out this DPIA",
    "02.01": "Processing mode",
    "02.02": "Areas or broad categories of data processed",
    "02.03": "Categories of data subjects",
    "02.04": "Risk of exceeding intended scope",
    "02.05": "Third-party involvement",
    "02.06": "Cross-border data transfer indicated",
    "02.07": "Transfer legal justification (summary)",
    "02.08": "Potential risks to data subjects",
    "02.09": "Specific data elements processed",
    "02.10": "Estimated number of affected individuals",
    "02.11": "Comparable reference or basis for estimate",
    "03.01": "Lawful basis and justification",
    "03.02": "Prior relationship and target class of data subjects",
    "04.01": "Why this processing method is essential",
    "04.02": "How processing directly achieves the goal",
    "04.03": "Security and privacy safeguards during processing",
    "04.04": "Relevant democratic-society data protection practices",
    "04.05": "Alternative methods considered",
    "04.06": "Why alternatives would not be effective",
    "05.01": "Stakeholders consulted or identified",
    "05.02": "Consultation methods, OEM reviews, and CIA findings",
    "06.01": "Identified risks (including user inadvertence and CIA risks)",
    "06.02": "Applicable Data Subjects’ Vulnerability Indexes (DSVI)",
    "06.03": "Remediation promptness and disaster recovery efficiency",
    "06.04": "Technical capacity and training of personnel",
    "06.05": "Handling of urgent data subject requests",
    "06.RISK.REASONS": "Reasons for selected Degree of Risk",
    "06.HARM.REASONS": "Reasons for selected Severity of Harm",
    "07.01": "Intersection with human dignity and other rights (and mitigations)",
    "07.02": "Assessment of stigmatisation or disparate impact on disadvantaged groups",
    "07.03": "Surveillance, chilling-effect, or privacy/expression trade-offs",
    "08.01": "Will data be transferred outside Nigeria?",
    "08.02": "Destination countries",
    "08.03": "Legal justification under NDP Act ss. 41–42",
    "08.04": "Transfer to non-adequacy country (incomplete source prompt — record notes/clarification)",
    "08.05": "Legal and technical human-rights safeguards in destination countries",
    "08.06": "Equal data protection rights for non-citizens",
    "08.07": "Documented systemic discrimination against vulnerable groups",
    "08.08": "Additional applicable regional or foreign laws",
    "08.09": "Cross-border grievance redress mechanisms",
    "08.10": "Data sovereignty and public-service / governmental function considerations",
    "08.11": "Assessment of factors (i), (ii), and (iii) on national norms, sovereign data, and remedies",
    "08.12": "Notes on Chapter II Constitutional guidance (if applicable)",
    "08.13": "Data security risks from state or non-state actors in transfer jurisdictions",
    "09.01": "Itemised data protection principles and data subjects’ rights",
    "09.02": "Operation of each principle and right in this processing",
    "09.03": "Application of lawfulness, fairness, transparency, and any lawful derogations",
    "09.04": "NDPC registration and annual Compliance Audit Returns accountability",
    "10.01": "Identified privacy risks list",
    "10.02": "Mitigation measures table",
    "10.03": "Insurance and liability notes",
    "10.04": "Residual-risk response and incident remediation commitment",
    "10.05": "Sandbox testing evaluation (Optional)",
    "10.REVIEW.REASONS": "Reasons for chosen review frequency",
}

# Separately labelled teaching guidance (NOT legal requirements)
TEACHING_GUIDANCE: dict[str, str] = {
    "01.01": "Describe what the organisation does, how this processing fits into that work, and why a DPIA is being undertaken.",
    "02.01": "'Both' and 'Unknown' are application convenience options for mixed or undetermined cases, not quoted Schedule 4 categories.",
    "02.02": "List the functional domains or broad categories of data involved (e.g., patient intake, payroll, customer support).",
    "02.03": "Identify the specific groups of individuals whose data will be processed, noting any minors or vulnerable groups.",
    "02.04": "Consider function creep, secondary analytics, or unapproved sharing beyond the original purpose.",
    "02.05": "Include cloud hosts, SMS gateways, contractors, or analytics vendors handling personal data on your behalf.",
    "02.06": "Consider remote hosting, overseas support teams, or foreign API providers. Section 08 still remains visible regardless of this answer.",
    "02.07": "Summarise the transfer basis (e.g., adequacy decision, contractual safeguards). Full cross-border analysis occurs in Section 08.",
    "02.08": "Identify realistic harms or privacy risks arising from how data is collected, stored, or used.",
    "02.09": "Enumerate concrete data fields (e.g., full name, phone number, appointment timestamp).",
    "02.10": "Enter a whole-number estimate of affected data subjects, or leave blank and cite a benchmark in 02.11.",
    "02.11": "Explain any comparable pilot or rollout used to estimate volume when exact numbers do not yet exist.",
    "03.01": "Identify the applicable NDP Act 2023 lawful basis and explain why it fits this processing rather than another basis.",
    "03.02": "Describe any existing relationship with the data subjects and their reasonable expectations.",
    "04.01": "Connect the specific processing method directly to the stated lawful purpose.",
    "04.02": "Give a concise operational explanation of how the data flow delivers the intended outcome.",
    "04.03": "Outline technical and organisational safeguards (encryption, access controls, data minimisation, retention limits).",
    "04.04": "Note recognised democratic-society safeguards such as transparency notices, oversight, and redress channels.",
    "04.05": "Record any less intrusive alternatives evaluated (e.g., paper cards, manual verification, local-only storage).",
    "04.06": "Give concrete operational or legal reasons why less intrusive alternatives would not achieve the lawful purpose.",
    "05.01": "Add one row per stakeholder or group. Role and consultation status are optional training fields not mandated by Schedule 4.",
    "05.02": "Document how stakeholders or OEMs were consulted and what was learned about failure modes and Confidentiality, Integrity, and Availability.",
    "06.01": "Include data-subject inadvertence (e.g., shared handsets, weak passwords) alongside technical CIA risks.",
    "06.02": "Note any GAID vulnerability factors affecting the data subjects (e.g., age, disability, economic dependence).",
    "06.03": "Evaluate complaint-handling turnaround times, escalation paths, and backup/disaster-recovery resilience.",
    "06.04": "Assess whether staff and operators have the technical and organisational competence required for their role.",
    "06.05": "Explain how urgent rectification or access requests (medical, travel, education, fraud-prevention) are prioritised.",
    "07.01": "Consider non-privacy rights such as human dignity and non-discrimination, and how harms can be mitigated.",
    "07.02": "Reflect on whether well-intentioned collection could inadvertently stigmatise or disadvantage specific groups.",
    "07.03": "Address whether monitoring or security tools (such as CCTV or tracking) could chill expression or infringe privacy.",
    "08.01": "Section 08 always stays visible. Toggle between 'No' and 'Yes'/'Unknown' to preview Not Applicable rationale vs. all 12 transfer follow-ups.",
    "08.02": "List every destination country, including cloud regions and sub-processor locations.",
    "08.03": "Identify the statutory transfer basis under sections 41–42 of the NDP Act 2023 and supporting instruments.",
    "08.04": "Source issue: this sentence is incomplete in the supplied Schedule 4 PDF. Record relevant notes and flag for human legal review; do not infer a legal test.",
    "08.05": "Describe enforceable legal protections and technical controls protecting human rights in the destination jurisdiction(s).",
    "08.06": "Select Yes / No / Unknown and note the legal basis or source checked for non-citizen data protection rights.",
    "08.07": "Select Yes / No / Unknown and cite any credible human-rights reports or evidence reviewed.",
    "08.08": "List any regional treaties or foreign data protection laws that apply alongside the NDP Act 2023.",
    "08.09": "Explain how an affected individual in Nigeria can raise and resolve a complaint regarding transferred data.",
    "08.10": "Assess whether keeping data within Nigeria is feasible or required, especially for public-service or governmental functions.",
    "08.11": "Address all three sub-points (i), (ii), and (iii) explicitly in your response.",
    "08.12": "Record how Chapter II of the 1999 Constitution was considered in relation to public good and national norms, if relevant.",
    "08.13": "Consider both cyber threats from non-state actors and statutory access powers by foreign state authorities.",
    "09.01": "List the applicable NDP Act 2023 data protection principles and data subject rights.",
    "09.02": "Briefly explain how each itemised principle and right operates in practice for this processing activity.",
    "09.03": "Explain how notice is provided before, during, and after processing, and document any statutory derogation or oversight.",
    "09.04": "Select Yes / No / Unknown and briefly note NDPC registration and annual Compliance Audit Return (CAR) status where known.",
    "10.01": "Record each distinct privacy risk identified across Sections 01–09. (Unclosed parenthesis in Schedule 4 source preserved verbatim.)",
    "10.02": "Pair each risk with a practical minimum-necessary control. Listing a control does not automatically establish sufficiency.",
    "10.03": "Note any cyber-insurance or contractual liability cover, while confirming primary data-protection accountability remains.",
    "10.04": "Describe containment, breach notification, indemnity, and remediation steps if residual risk materialises.",
    "10.05": "Optional field per Schedule 4: evaluate whether piloting in a simulated environment would be beneficial.",
}

# Purely fictional/synthetic demo values (zero real or identifying data)
SYNTHETIC_VALUES: dict[str, Any] = {
    "01.01": (
        "Fictional training scenario: Sunrise Community Clinic (fictional) operates an outpatient "
        "clinic and plans to introduce an automated SMS appointment reminder list. A DPIA is being "
        "practised because patient phone numbers and appointment dates are processed at scale."
    ),
    "01.ASSESSMENT": "Fictional example: Background summary identifies the clinic's core service and DPIA trigger, but retention schedule details remain pending.",
    "01.RATIO": 6,
    "02.01": "both",
    "02.02": "Fictional example: Outpatient appointment scheduling and SMS reminder logs.",
    "02.03": "Fictional example: Adult outpatient attendees who opt in at the reception desk.",
    "02.04": "Yes",
    "02.04__exp": "Fictional note: Staff could repurpose reminder phone lists for general health broadcasts without separate notice.",
    "02.05": "Yes",
    "02.05__list": [
        {"Third-Party Name (fictional)": "NaijaText Local SMS Gateway (fictional)", "Role": "SMS delivery processor", "Notes": "Hosted in Lagos (fictional)"},
    ],
    "02.06": "No",
    "02.08": "Fictional example: Unauthorised staff lookup of patient phone numbers; inadvertent disclosure on shared household handsets.",
    "02.09": "Fictional example: Patient first name, mobile phone number, appointment date/time.",
    "02.11": "Fictional example: Comparable pilot at a sister fictional clinic served ~1,200 outpatient reminders per quarter.",
    "03.01": "Fictional example: Explicit patient opt-in consent collected on the intake card, with a free SMS STOP opt-out.",
    "03.ASSESSMENT": "Fictional example: Consent basis is stated, but prior-relationship details (03.02) remain unanswered.",
    "03.RATIO": 5,
    "04.01": "Fictional example: SMS reminders reach outpatient attendees without requiring smartphones or internet data.",
    "04.02": "Fictional example: Sending one reminder 24 hours before an appointment directly reduces missed follow-ups.",
    "04.03": "Fictional example: Role-based logins, encrypted database storage, generic SMS text omitting clinical specialty, 90-day log deletion.",
    "05.01": [
        {"Stakeholder / Group": "Outpatient representatives (fictional)", "Role (optional)": "Data subjects", "Consultation status (optional)": "Short paper survey planned"},
        {"Stakeholder / Group": "Clinic Records Lead (fictional)", "Role (optional)": "Internal manager", "Consultation status (optional)": "Interviewed"},
    ],
    "05.ASSESSMENT": "Fictional example: Internal records lead consulted; data-subject survey and OEM review (05.02) not yet completed.",
    "05.RATIO": 4,
    "06.01": "Fictional example: Shared household mobile phones could expose clinic visits if SMS messages name sensitive specialties; weak staff passwords could expose contact lists.",
    "06.RISK.SELECTED": "06.RISK.REMOTE",
    "06.RISK.REASONS": "Fictional example: SMS reminders contain only appointment date/time and generic clinic name; no passwords, tokens, or diagnostic details are transmitted.",
    "06.HARM.SELECTED": None,
    "06.HARM.REASONS": "",
    "07.01": "Fictional example: Generic reminder wording avoids disclosing sensitive clinic departments on shared family phones, protecting patient dignity.",
    "08.01": "No",
    "08.NA_RATIONALE": "Fictional example: All clinic appointment records and SMS gateway routing remain strictly on servers hosted within Nigeria.",
    "08.ASSESSMENT": "Fictional example: No cross-border transfer indicated; local-hosting rationale recorded for review.",
    "09.04": "Unknown",
    "09.04__exp": "Fictional example: Registration and annual Compliance Audit Return (CAR) status to be confirmed with the fictional clinic's DPO.",
    "10.01": [
        {"Identified Privacy Risk": "Unauthorised staff access to patient phone list (fictional)"},
        {"Identified Privacy Risk": "Disclosure of clinic visit via shared family handset (fictional)"},
    ],
    "10.02": [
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
    "10.ASSESSMENT": "Fictional example: Core mitigations listed; insurance/liability (10.03), residual-risk commitment (10.04), and optional sandbox (10.05) remain open.",
    "10.RATIO": 6,
    "10.FINAL.SELECTED": "10.FINAL.MODIFY",
    "10.REVIEW.SELECTED": "10.REVIEW.ANNUALLY",
    "10.REVIEW.REASONS": "Fictional example: Annual review aligns with the clinic's yearly audit cycle, with an earlier ad-hoc review if SMS vendor or data fields change.",
}


# ---------------------------------------------------------------------------
# Data-driven catalogue helpers (usable both by Streamlit UI and coverage checks)
# ---------------------------------------------------------------------------
def build_prototype_catalogue(map_path: Path = MAP_PATH) -> dict[str, list[dict[str, Any]]]:
    """Group all Question Map rows onto their assigned prototype screen keys in Schedule 4 order."""
    rows = load_question_map(map_path)
    by_id = {row["Map ID"]: row for row in rows}
    screens: dict[str, list[dict[str, Any]]] = {k: [] for k in SCREEN_KEYS}

    for row in rows:
        mid = row["Map ID"]
        sec = row["Schedule 4 section / position"]
        if mid.startswith("06.RISK.") or mid.startswith("06.HARM."):
            continue
        if mid.startswith("10.FINAL.") or mid.startswith("10.REVIEW."):
            continue
        if sec in screens:
            screens[sec].append(row)

    # Order 06A strictly per Schedule 4 PDF (Degree of Risk first, then Severity of Harm)
    screens["06A"] = [
        by_id["06.RISK.INSTRUCTION"],
        *(by_id[m] for m in RISK_OPTION_ORDER),
        by_id["06.RISK.REASONS"],
        by_id["06.HARM.INSTRUCTION"],
        *(by_id[m] for m in HARM_OPTION_ORDER),
        by_id["06.HARM.REASONS"],
    ]

    # Order 10A strictly per Schedule 4 PDF (Final Assessment first, then Frequency of Review)
    screens["10A"] = [
        by_id["10.FINAL.INSTRUCTION"],
        *(by_id[m] for m in FINAL_OPTION_ORDER),
        by_id["10.REVIEW.INSTRUCTION"],
        *(by_id[m] for m in REVIEW_OPTION_ORDER),
        by_id["10.REVIEW.REASONS"],
    ]
    return screens


def prototype_answerable_map_ids(map_path: Path = MAP_PATH) -> dict[str, list[str]]:
    """Return every answerable Map ID assigned to each prototype screen."""
    catalogue = build_prototype_catalogue(map_path)
    return {
        screen_key: [
            row["Map ID"]
            for row in screen_rows
            if row.get("Suggested answer control") != "display instruction only"
        ]
        for screen_key, screen_rows in catalogue.items()
        if screen_rows
    }


def is_human_judgement(row: dict[str, Any]) -> bool:
    val = str(row.get("Legal / professional judgement?") or "")
    return val.lower().startswith("yes")


def manual_review_reason(row: dict[str, Any]) -> str | None:
    val = row.get("Unresolved source / legal issue flag and reason (not routine human judgement)")
    if val and str(val).strip():
        return str(val).strip()
    return None


def verbatim_prompt(row: dict[str, Any]) -> str:
    mid = row["Map ID"]
    if mid in VERBATIM_ASSESSMENT_PROMPTS:
        return VERBATIM_ASSESSMENT_PROMPTS[mid]
    return str(row.get("Exact source prompt or instruction") or mid)


# ---------------------------------------------------------------------------
# Streamlit UI helpers
# ---------------------------------------------------------------------------
def _inject_styles() -> None:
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
            padding: 0.5rem 0.75rem;
            border-radius: 4px;
            font-size: 0.84rem;
            color: #1E3A8A;
            margin-top: 0.55rem;
        }
        .badge {
            display: inline-block;
            padding: 0.14rem 0.5rem;
            border-radius: 999px;
            font-size: 0.74rem;
            font-weight: 600;
            margin-right: 0.35rem;
            margin-bottom: 0.3rem;
        }
        .badge-id { background: #E2E8F0; color: #334155; font-family: monospace; }
        .badge-answered { background: #CCFBF1; color: #115E59; border: 1px solid #5EEAD4; }
        .badge-unanswered { background: #F1F5F9; color: #475569; border: 1px solid #94A3B8; }
        .badge-na { background: #F8FAFC; color: #64748B; border: 1px dashed #64748B; }
        .badge-mr { background: #FEF3C7; color: #92400E; border: 1px solid #F59E0B; }
        .badge-hj { background: #E0E7FF; color: #3730A3; border: 1px solid #A5B4FC; }
        .badge-opt { background: #F3E8FF; color: #6B21A8; border: 1px solid #D8B4FE; }
        .section-assessment-box {
            background: #FFFBEB;
            border: 1px solid #FDE68A;
            border-radius: 6px;
            padding: 0.85rem 1rem;
            margin-top: 0.85rem;
            margin-bottom: 0.75rem;
        }
        .block-divider {
            border-top: 2px solid #CBD5E1;
            margin: 1.15rem 0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_badges(
    map_id: str,
    state: str,
    *,
    manual_review: str | None = None,
    human_judgement: bool = False,
    optional: bool = False,
) -> None:
    parts = [f'<span class="badge badge-id">Map ID: {map_id}</span>']
    if state == "answered":
        parts.append('<span class="badge badge-answered">● Answered</span>')
    elif state == "unanswered":
        parts.append('<span class="badge badge-unanswered">○ Unanswered</span>')
    elif state == "na":
        parts.append('<span class="badge badge-na">⊘ Not applicable</span>')
    elif state == "instruction":
        parts.append('<span class="badge badge-unanswered">Instruction only</span>')
    if optional:
        parts.append('<span class="badge badge-opt">Optional</span>')
    if human_judgement:
        parts.append('<span class="badge badge-hj">Human judgement required</span>')
    if manual_review:
        parts.append('<span class="badge badge-mr">⚑ Manual review: source/methodology ambiguity</span>')
    st.markdown("".join(parts), unsafe_allow_html=True)
    if manual_review:
        st.caption(f"⚑ Manual review note: {manual_review}")


def render_prompt_columns(
    row: dict[str, Any],
    state: str,
    *,
    optional: bool = False,
):
    """Render Schedule 4 WHAT TO NOTE on the left and MATERIAL INFORMATION on the right."""
    mid = row["Map ID"]
    source_text = verbatim_prompt(row)
    guidance = TEACHING_GUIDANCE.get(
        mid,
        str(row.get("Short learner explanation") or "Record the factual position and source evidence."),
    )
    mr = manual_review_reason(row)
    hj = is_human_judgement(row)

    left, right = st.columns([5, 7], gap="medium")
    with left:
        st.markdown(
            f"""
            <div class="prompt-card">
                <div class="prompt-heading">Schedule 4 — What to Note (Verbatim)</div>
                <div>{source_text}</div>
                <div class="guidance-box">
                    <strong>Teaching guidance (not a legal requirement):</strong> {guidance}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right:
        render_badges(mid, state, manual_review=mr, human_judgement=hj, optional=optional)
    return right


def render_data_driven_field(row: dict[str, Any], *, is_na: bool = False, na_note: str = "") -> Any:
    """Render one non-assessment, non-grouped Question Map row using its specified control type."""
    mid = row["Map ID"]
    control = str(row.get("Suggested answer control") or "long text")
    label = LEARNER_LABELS.get(mid, str(row.get("Learner-facing question or instruction") or mid))
    is_optional = str(row.get("Status") or "").strip().lower() == "optional"
    default_val = SYNTHETIC_VALUES.get(mid)

    if is_na:
        right = render_prompt_columns(row, "na", optional=is_optional)
        with right:
            st.info(na_note or "Not applicable based on your selection above; verbatim Schedule 4 prompt is retained in export.")
            if mid == "02.07":
                st.text_area(
                    "Learner rationale for marking 02.07 Not applicable",
                    value=str(SYNTHETIC_VALUES.get("02.07.NA_RATIONALE", "")),
                    height=75,
                    key="proto_02.07_na_rationale",
                    placeholder="Explain why no transfer legal justification applies, based on the answer to 02.06.",
                )
        return None

    # Determine initial state for badge display from current session or synthetic default
    wkey = f"proto_{mid}"
    current = st.session_state.get(wkey, default_val)
    if isinstance(current, list):
        has_val = len(current) > 0
    elif isinstance(current, str):
        has_val = bool(current.strip()) and current != "Select an answer"
    else:
        has_val = current is not None
    state = "answered" if has_val else "unanswered"

    right = render_prompt_columns(row, state, optional=is_optional)
    with right:
        if control.startswith("single choice:"):
            choices = [item.strip() for item in control.split(":", 1)[1].split("/")]
            opts = [None, *choices]
            idx = opts.index(default_val) if default_val in opts else 0
            val = st.selectbox(
                label,
                options=opts,
                index=idx,
                format_func=lambda x: "Select an answer" if x is None else x.title(),
                key=wkey,
            )
            if val == "unknown":
                st.caption("Clarification cue: If Unknown, invite the learner to clarify; do not infer a processing mode.")
            return val

        if control == "number":
            return st.number_input(
                label,
                min_value=0,
                step=1,
                value=None if default_val is None else int(default_val),
                key=wkey,
            )

        if control.startswith("yes-no-unknown"):
            opts = [None, "Yes", "No", "Unknown"]
            idx = opts.index(default_val) if default_val in opts else 0
            val = st.selectbox(
                label,
                options=opts,
                index=idx,
                format_func=lambda x: "Select an answer" if x is None else x,
                key=wkey,
            )
            # Conditional sub-controls per Question Map
            if mid == "02.04" and val in {"Yes", "Unknown"}:
                st.text_area(
                    "Explain the scope-creep risk or uncertainty",
                    value=SYNTHETIC_VALUES.get("02.04__exp", ""),
                    height=80,
                    key="proto_02.04_exp",
                )
            elif mid == "02.05" and val in {"Yes", "Unknown"}:
                st.data_editor(
                    SYNTHETIC_VALUES.get(
                        "02.05__list",
                        [{"Third-Party Name (fictional)": "", "Role": "", "Notes": ""}],
                    ),
                    num_rows="dynamic",
                    use_container_width=True,
                    key="proto_02.05_list",
                )
            elif control == "yes-no-unknown + explanation":
                st.text_area(
                    "Short explanation or source note",
                    value=SYNTHETIC_VALUES.get(f"{mid}__exp", ""),
                    height=75,
                    key=f"{wkey}_exp",
                )
            elif control == "yes-no-unknown + evidence note":
                st.text_area(
                    "Evidence note or sources reviewed",
                    value=SYNTHETIC_VALUES.get(f"{mid}__exp", ""),
                    height=75,
                    key=f"{wkey}_exp",
                )
            return val

        if control == "repeatable stakeholder list":
            rows_data = default_val or [
                {"Stakeholder / Group": "", "Role (optional)": "", "Consultation status (optional)": ""}
            ]
            return st.data_editor(rows_data, num_rows="dynamic", use_container_width=True, key=wkey)

        if control == "repeatable risk list":
            rows_data = default_val or [{"Identified Privacy Risk": ""}]
            return st.data_editor(rows_data, num_rows="dynamic", use_container_width=True, key=wkey)

        if control == "repeatable mitigation table":
            rows_data = default_val or [
                {
                    "Linked Risk": "",
                    "Technical / Organisational Measure": "",
                    "Residual-Problem Response": "",
                    "Evidence Ref": "",
                }
            ]
            return st.data_editor(rows_data, num_rows="dynamic", use_container_width=True, key=wkey)

        # Default: long text
        return st.text_area(
            label,
            value=str(default_val or ""),
            height=105,
            key=wkey,
            placeholder="Record factual information and source evidence...",
        )


def render_section_assessment_block(
    sec: str,
    assessment_row: dict[str, Any],
    ratio_row: dict[str, Any],
) -> None:
    st.markdown('<div class="block-divider"></div>', unsafe_allow_html=True)
    st.subheader(f"Section {sec} — Assessment and Ratio (Schedule 4)")
    st.markdown(
        f"""
        <div class="section-assessment-box">
            <div class="prompt-heading">Schedule 4 — Assessment Instruction (Verbatim)</div>
            <div>{verbatim_prompt(assessment_row)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    col_a, col_r = st.columns([8, 4], gap="medium")
    with col_a:
        a_id = assessment_row["Map ID"]
        a_default = str(SYNTHETIC_VALUES.get(a_id, ""))
        a_val = st.session_state.get(f"proto_{a_id}", a_default)
        render_badges(
            a_id,
            "answered" if str(a_val).strip() else "unanswered",
            manual_review=manual_review_reason(assessment_row),
            human_judgement=is_human_judgement(assessment_row),
        )
        st.text_area(
            f"Section {sec} adequacy assessment narrative",
            value=a_default,
            height=110,
            key=f"proto_{a_id}",
            placeholder="State whether the information available is adequate and give succinct, cogent reasons...",
        )
    with col_r:
        r_id = ratio_row["Map ID"]
        r_default = SYNTHETIC_VALUES.get(r_id)
        r_val = st.session_state.get(f"proto_{r_id}", r_default)
        render_badges(
            r_id,
            "answered" if r_val is not None else "unanswered",
            manual_review=manual_review_reason(ratio_row),
            human_judgement=is_human_judgement(ratio_row),
        )
        options = [None, *range(1, 11)]
        st.selectbox(
            "RATIO (If applicable) — Scale 1 to 10",
            options=options,
            index=0 if r_default is None else int(r_default),
            format_func=lambda x: "Blank / If applicable" if x is None else f"{x} / 10 (independent)",
            key=f"proto_{r_id}",
        )
        st.caption("Teaching guidance (not a legal requirement): Independent section figure only. Never summed or averaged.")


def render_cross_border_consistency_notice() -> None:
    """Show a non-blocking warning when the two transfer answers differ."""
    answer_02 = st.session_state.get("proto_02.06", SYNTHETIC_VALUES.get("02.06"))
    answer_08 = st.session_state.get("proto_08.01", SYNTHETIC_VALUES.get("08.01"))
    if answer_02 in {"Yes", "No", "Unknown"} and answer_08 in {"Yes", "No", "Unknown"} and answer_02 != answer_08:
        st.warning(
            f"Consistency check: 02.06 is **{answer_02}** while 08.01 is **{answer_08}**. "
            "Review whether these answers are consistent with the actual data flows. "
            "This notice does not change either answer or block navigation."
        )


def render_standard_section(sec: str, section_rows: list[dict[str, Any]]) -> None:
    heading = str(section_rows[0].get("Exact Schedule 4 heading") or SCREEN_LABELS[sec])
    st.title(f"{sec} · {heading}")
    st.caption(f"{SECTION_PAGE_REFS[sec]} · Displaying all {len(section_rows)} Schedule 4 Map IDs for Section {sec}")

    assessment_row = next(r for r in section_rows if r["Map ID"].endswith(".ASSESSMENT"))
    ratio_row = next(r for r in section_rows if r["Map ID"].endswith(".RATIO"))
    body_rows = [r for r in section_rows if not r["Map ID"].endswith((".ASSESSMENT", ".RATIO"))]

    if sec == "02":
        xb_val = SYNTHETIC_VALUES.get("02.06")
        for row in body_rows:
            mid = row["Map ID"]
            if mid == "02.06":
                xb_val = render_data_driven_field(row)
            elif mid == "02.07":
                is_na = xb_val == "No"
                render_data_driven_field(
                    row,
                    is_na=is_na,
                    na_note=(
                        "Not applicable because 02.06 is 'No'. The verbatim source prompt is preserved in export, "
                        "and Section 08 still remains visible in the assessment flow."
                    ),
                )
            else:
                render_data_driven_field(row)
        render_cross_border_consistency_notice()
    elif sec == "08":
        s08_01_row = body_rows[0]
        transfer_val = render_data_driven_field(s08_01_row)
        render_cross_border_consistency_notice()
        follow_up_rows = body_rows[1:]
        if transfer_val == "No":
            st.info(
                "You selected **No** for `08.01`. Section 08 stays visible in the assessment flow and export. "
                "All 12 transfer-specific follow-up prompts (`08.02`–`08.13`) are shown below in **Not applicable** state "
                "with their verbatim wording and your recorded rationale."
            )
            st.text_area(
                "Not-applicable rationale for transfer-specific follow-ups (08.02–08.13)",
                value=str(SYNTHETIC_VALUES.get("08.NA_RATIONALE", "")),
                height=85,
                key="proto_08_na_rationale",
            )
            for row in follow_up_rows:
                render_data_driven_field(
                    row,
                    is_na=True,
                    na_note="Not applicable — 08.01 is 'No' (rationale recorded above; verbatim source prompt retained in export).",
                )
        else:
            for row in follow_up_rows:
                render_data_driven_field(row)
    else:
        for row in body_rows:
            render_data_driven_field(row)

    render_section_assessment_block(sec, assessment_row, ratio_row)


def render_screen_06a(rows_06a: list[dict[str, Any]]) -> None:
    by_id = {r["Map ID"]: r for r in rows_06a}
    st.title("06A · Degree of Risk and Severity of Harm")
    st.caption(f"{SECTION_PAGE_REFS['06A']} · Two strictly separate selection blocks; never combined or scored")

    # Block A: Degree of Risk
    st.subheader("Block A — Degree of Risk and Potential Harm to Data Subjects - taking into consideration the protocols to be followed in the processing.")
    risk_inst = by_id["06.RISK.INSTRUCTION"]
    render_badges(
        "06.RISK.INSTRUCTION",
        "instruction",
        manual_review=manual_review_reason(risk_inst),
        human_judgement=is_human_judgement(risk_inst),
    )
    st.info(f"**Schedule 4 Instruction (Verbatim):** {verbatim_prompt(risk_inst)}")

    risk_default = SYNTHETIC_VALUES.get("06.RISK.SELECTED")
    risk_idx = RISK_OPTION_ORDER.index(risk_default) if risk_default in RISK_OPTION_ORDER else None
    risk_choice = st.radio(
        "Select one Degree of Risk option (Map IDs: 06.RISK.REMOTE / 06.RISK.POSSIBLE / 06.RISK.PROBABLE)",
        options=RISK_OPTION_ORDER,
        index=risk_idx,
        format_func=lambda m: f"[{m}] {verbatim_prompt(by_id[m])}",
        key="proto_06_risk_group",
    )
    risk_reasons_row = by_id["06.RISK.REASONS"]
    rr_default = str(SYNTHETIC_VALUES.get("06.RISK.REASONS", ""))
    rr_val = st.session_state.get("proto_06.RISK.REASONS", rr_default)
    render_badges(
        "06.RISK.REASONS",
        "answered" if str(rr_val).strip() else "unanswered",
        human_judgement=is_human_judgement(risk_reasons_row),
    )
    st.text_area(
        f"{verbatim_prompt(risk_reasons_row)} (Degree of Risk)",
        value=rr_default,
        height=90,
        key="proto_06.RISK.REASONS",
    )

    st.markdown('<div class="block-divider"></div>', unsafe_allow_html=True)

    # Block B: Severity of Harm (strictly separate)
    st.subheader("Block B — Severity of harm")
    harm_inst = by_id["06.HARM.INSTRUCTION"]
    render_badges(
        "06.HARM.INSTRUCTION",
        "instruction",
        manual_review=manual_review_reason(harm_inst),
        human_judgement=is_human_judgement(harm_inst),
    )
    st.info(f"**Schedule 4 Instruction (Verbatim):** {verbatim_prompt(harm_inst)}")

    harm_default = SYNTHETIC_VALUES.get("06.HARM.SELECTED")
    harm_idx = HARM_OPTION_ORDER.index(harm_default) if harm_default in HARM_OPTION_ORDER else None
    harm_choice = st.radio(
        "Select one Severity of Harm option (Map IDs: 06.HARM.MARGINAL / 06.HARM.SIGNIFICANT / 06.HARM.GRAVE)",
        options=HARM_OPTION_ORDER,
        index=harm_idx,
        format_func=lambda m: f"[{m}] {verbatim_prompt(by_id[m])}",
        key="proto_06_harm_group",
    )
    harm_reasons_row = by_id["06.HARM.REASONS"]
    hr_default = str(SYNTHETIC_VALUES.get("06.HARM.REASONS", ""))
    hr_val = st.session_state.get("proto_06.HARM.REASONS", hr_default)
    render_badges(
        "06.HARM.REASONS",
        "answered" if str(hr_val).strip() else "unanswered",
        human_judgement=is_human_judgement(harm_reasons_row),
    )
    st.text_area(
        f"{verbatim_prompt(harm_reasons_row)} (Severity of Harm)",
        value=hr_default,
        height=90,
        key="proto_06.HARM.REASONS",
        placeholder="Explain potential harm to data subjects independently from Degree of Risk...",
    )
    _ = (risk_choice, harm_choice)


def render_screen_10a(rows_10a: list[dict[str, Any]]) -> None:
    by_id = {r["Map ID"]: r for r in rows_10a}
    st.title("10A · Final Assessment and Frequency of Review")
    st.caption(SECTION_PAGE_REFS["10A"])

    st.warning(
        "**Training-draft limitation:** Selecting an option below records your draft view only. "
        "It is **not** NDPC approval, legal advice, or certified-DPO vetting. Under **NDP Act 2023 s.28(2)**, "
        "prior consultation with the NDPC is a statutory obligation where high risk remains despite mitigation measures."
    )

    final_inst = by_id["10.FINAL.INSTRUCTION"]
    st.subheader(verbatim_prompt(final_inst))
    render_badges("10.FINAL.INSTRUCTION", "instruction", human_judgement=is_human_judgement(final_inst))
    f_default = SYNTHETIC_VALUES.get("10.FINAL.SELECTED")
    f_idx = FINAL_OPTION_ORDER.index(f_default) if f_default in FINAL_OPTION_ORDER else None
    st.radio(
        "Select one Final Assessment option",
        options=FINAL_OPTION_ORDER,
        index=f_idx,
        format_func=lambda m: f"[{m}] {verbatim_prompt(by_id[m])}",
        key="proto_10_final_group",
    )

    st.markdown('<div class="block-divider"></div>', unsafe_allow_html=True)

    rev_inst = by_id["10.REVIEW.INSTRUCTION"]
    st.subheader(verbatim_prompt(rev_inst))
    render_badges("10.REVIEW.INSTRUCTION", "instruction", human_judgement=is_human_judgement(rev_inst))
    r_default = SYNTHETIC_VALUES.get("10.REVIEW.SELECTED")
    r_idx = REVIEW_OPTION_ORDER.index(r_default) if r_default in REVIEW_OPTION_ORDER else None
    st.radio(
        "Select one Review Frequency option (all 7 Schedule 4 choices)",
        options=REVIEW_OPTION_ORDER,
        index=r_idx,
        format_func=lambda m: f"{verbatim_prompt(by_id[m])}  [{m}]",
        key="proto_10_review_group",
    )

    rev_reasons_row = by_id["10.REVIEW.REASONS"]
    rr_default = str(SYNTHETIC_VALUES.get("10.REVIEW.REASONS", ""))
    rr_val = st.session_state.get("proto_10.REVIEW.REASONS", rr_default)
    render_badges(
        "10.REVIEW.REASONS",
        "answered" if str(rr_val).strip() else "unanswered",
        human_judgement=is_human_judgement(rev_reasons_row),
    )
    st.text_area(
        verbatim_prompt(rev_reasons_row),
        value=rr_default,
        height=90,
        key="proto_10.REVIEW.REASONS",
    )


def render_nav_footer(current_key: str) -> None:
    idx = SCREEN_KEYS.index(current_key)
    st.markdown('<div class="block-divider"></div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns([2, 3, 2])
    with c1:
        if idx > 0:
            prev_key = SCREEN_KEYS[idx - 1]
            st.button(
                f"← Back ({prev_key})",
                on_click=lambda k=prev_key: st.session_state.__setitem__("proto_screen", k),
                use_container_width=True,
            )
    with c2:
        st.button("Save Draft (disabled in static prototype)", disabled=True, use_container_width=True)
    with c3:
        if idx < len(SCREEN_KEYS) - 1:
            next_key = SCREEN_KEYS[idx + 1]
            st.button(
                f"Continue ({next_key}) →",
                on_click=lambda k=next_key: st.session_state.__setitem__("proto_screen", k),
                type="primary",
                use_container_width=True,
            )


def main() -> None:
    st.set_page_config(
        page_title="DPIA Training Tool — Design Prototype",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    _inject_styles()

    if "proto_screen" not in st.session_state:
        st.session_state.proto_screen = "02"

    catalogue = build_prototype_catalogue(MAP_PATH)
    answerable_by_screen = prototype_answerable_map_ids(MAP_PATH)
    total_answerable = sum(len(v) for v in answerable_by_screen.values())

    st.markdown(
        """
        <div class="proto-banner">
            <strong>STATIC VISUAL PROTOTYPE — SYNTHETIC TRAINING DATA ONLY</strong><br/>
            <strong>Training Draft — Not an official NDPC form, legal advice, NDPC filing, NDPC determination, or certified-DPO approval.</strong>
            No selection made in this interface authorises data processing. Draft persistence, export generation, and automated scoring are intentionally omitted.
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.markdown("### DPIA Training Tool")
        st.caption(f"Design Prototype · All {total_answerable} Answerable Map IDs")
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
        st.progress(0.32, text=f"Synthetic demo · {total_answerable} answerable fields mapped")
        st.caption("All 10 Schedule 4 ratios remain independent. Section 08 always stays visible.")

    cur = st.session_state.proto_screen
    if cur == "00":
        st.title("00 · Start & Training Status")
        st.caption("Application start screen · Distinct legal sources: NDP Act 2023 s.28 and GAID 2025 Art.28")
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
        st.text_input(
            "Source version metadata (read-only)",
            value="NDP Act 2023 s.28 | GAID 2025 Art.28 & Schedule 4 (pp. 82–100)",
            disabled=True,
        )
    elif cur == "06A":
        render_screen_06a(catalogue["06A"])
    elif cur == "10A":
        render_screen_10a(catalogue["10A"])
    elif cur in {"01", "02", "03", "04", "05", "06", "07", "08", "09", "10"}:
        render_standard_section(cur, catalogue[cur])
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
            st.write("Examples of unanswered applicable fields in the synthetic demo:")
            st.markdown("- `02.10` — Estimated number of affected individuals")
            st.markdown("- `03.02` — Prior relationship and target class of data subjects")
            st.markdown("- `06.HARM.*` / `06.HARM.REASONS` — Severity of harm selection & reasons")
        with t2:
            st.write("Conditional fields marked Not Applicable when transfer is 'No' (verbatim prompts retained in export):")
            st.markdown("- `02.07` — Transfer legal justification (`02.06 == No`)")
            st.markdown("- `08.02`–`08.13` — All 12 cross-border follow-ups (`08.01 == No`; learner rationale recorded)")
        with t3:
            st.write("Routine professional/legal judgement items (distinct from unresolved-source warnings):")
            st.markdown("- `03.01` Lawful basis · `04.01`–`04.06` Necessity & proportionality · `09.01`–`09.04` Principles & rights · `10.FINAL.*` Final assessment")
        with t4:
            st.warning(
                "**Genuine unresolved source / methodology ambiguities requiring human review:**\n"
                "- `01.ASSESSMENT`–`10.ASSESSMENT` & `01.RATIO`–`10.RATIO`: Schedule 4 does not define 'adequate', 'reasonably required', 'if applicable', or any ratio aggregation rule.\n"
                "- `06A`: Schedule 4 provides risk/harm descriptors without a weighting or decision algorithm.\n"
                "- `08.04`: Incomplete sentence in supplied Schedule 4 PDF.\n"
                "- GAID Art.28(4),(12): Certified-DPO vetting and NDPC filing applicability require human confirmation."
            )
        st.subheader("Independent Section Ratios (01–10; Never Aggregated)")
        st.table([
            {"Section": f"{i:02d}", "Map ID": f"{i:02d}.RATIO", "Ratio": str(SYNTHETIC_VALUES.get(f"{i:02d}.RATIO") or "Blank (If applicable)")}
            for i in range(1, 11)
        ])
    elif cur == "E":
        st.title("E · Export Training Draft (Preview)")
        st.caption("Local document generation only · Never submits to the NDPC")
        st.warning(
            "This static prototype does not generate or save files. Review the static DOCX and PDF templates in "
            "`templates/DPIA_Schedule4_Training_Draft.docx` and `templates/DPIA_Schedule4_Training_Draft.pdf`."
        )
        st.markdown(
            "- Preserves all 10 Schedule 4 headings and all 91 answerable Map IDs in exact sequence (including Section 08).\n"
            "- Preserves separate Degree of Risk and Severity of Harm blocks.\n"
            "- Preserves all 3 Final Assessment options and all 7 Review Frequency choices.\n"
            "- Appends Exceptions / Review Appendix (unanswered Map IDs & manual-review flags).\n"
            "- Leaves Certified-DPO vetting, accreditation, signature, and date fields **blank** for human completion."
        )

    render_nav_footer(cur)


if __name__ == "__main__":
    main()
