"""Deterministic DPIA practice case studies.

The generator deliberately keeps configuration and generated answers in the
active Streamlit session or in an encoded scenario-only URL token. It never
calls an external service and never writes user answers.
"""
from __future__ import annotations

import base64
import binascii
import json
from typing import Any


SECTOR_TEMPLATES: dict[str, dict[str, Any]] = {
    "Healthcare": {
        "organisation_types": ["hospital", "clinic", "diagnostic provider"],
        "organisation": "Regional Hospital",
        "context": "patient registration, appointments, clinical records, diagnostics, referrals, billing, and care operations",
        "subjects": "Patients, prospective patients, caregivers, clinicians, other staff, students, and referral partners",
        "data": "Identity and contact details, appointment and referral details, clinical records, diagnostic results, billing information, staff records, and caregiver contact details",
        "sources": "Patients and caregivers, clinicians, referral partners, laboratory systems, appointment systems, billing records, and staff HR systems",
        "risks": "Unauthorised access to clinical records, mistaken patient matching, disclosure to the wrong referral party, staff over-access, ransomware, and distress or discrimination from inaccurate records",
    },
    "Industrial and oil/gas": {
        "organisation_types": ["industrial operator", "oil-and-gas operator", "energy services contractor"],
        "organisation": "Energy Services Operator",
        "context": "worker and contractor records, site access, safety incidents, training, vehicles, location information, and operational records",
        "subjects": "Employees, contractors, visitors, drivers, site supervisors, emergency contacts, and nearby affected communities where relevant",
        "data": "Identity and contact details, employment and contractor records, access credentials, training records, safety incidents, vehicle and location data, and limited occupational-health information",
        "sources": "Workers and contractors, site managers, access-control systems, training providers, vehicle telematics, incident reports, and occupational-health providers",
        "risks": "Excessive worker monitoring, inaccurate safety flags, unauthorised site access, exposure of health information, location misuse, retaliation concerns, and operational disruption after a cyber incident",
    },
    "Banking": {
        "organisation_types": ["retail bank", "digital bank", "financial-services provider"],
        "organisation": "Community Bank",
        "context": "account onboarding, identity verification, transactions, fraud monitoring, customer support, and credit or eligibility decisions",
        "subjects": "Customers, applicants, authorised representatives, beneficiaries, guarantors, agents, staff, and fraud-reporting contacts",
        "data": "Identity and contact details, identity-verification evidence, account and transaction data, financial information, support records, device and fraud signals, and eligibility information",
        "sources": "Customers and applicants, identity-verification providers, payment networks, transaction systems, customer-support channels, credit-reference sources, and fraud-monitoring vendors",
        "risks": "Account takeover, payment fraud, mistaken identity matching, unfair or opaque eligibility decisions, insider access, disclosure of financial information, and service denial caused by inaccurate signals",
    },
}



# Guided setup choices: configuration is selection-only, with no free-text fields.
_SETUP_COMMON = {
    "locations": ["Nigeria only (confirm provider locations)", "Nigeria and external service-provider locations", "External location not yet established"],
    "transfer_countries": ["No country identified", "United Kingdom", "United States", "European Economic Area", "South Africa", "Ghana", "Other or not yet established"],
    "safeguards": ["Role-based access", "Multi-factor authentication", "Encryption", "Access logging and review", "Backups and recovery", "Staff privacy/security training", "Processor oversight", "Incident response", "Human review of material decisions", "Not yet established"],
}
SETUP_OPTIONS: dict[str, dict[str, list[str]]] = {
    "Healthcare": {
        "purposes": ["Coordinate registration, appointments, referrals, and care", "Maintain clinical records and support diagnosis/treatment", "Provide telehealth and follow-up care", "Coordinate laboratory and diagnostic services", "Manage billing, insurance claims, and payments"],
        "data_subjects": ["Current patients", "Prospective patients", "Former patients", "Caregivers or next of kin", "Clinicians and other staff", "Students or trainees", "Referral partners"],
        "data_categories": ["Identity and contact", "Health and clinical records", "Diagnostic results", "Appointment/referral details", "Billing and payment", "Insurance or benefit", "Staff/employment", "Telehealth/device", "Access logs", "Biometric identifiers (if used)"],
        "data_sources": ["Patients", "Caregivers", "Clinicians", "Referral partners", "Laboratory systems", "Electronic health-record systems", "Payment/insurance providers", "Staff HR systems", "Telehealth devices"],
        "third_parties": ["No third-party processor identified", "Cloud host", "Electronic health-record provider", "Laboratory provider", "Telehealth provider", "Payment processor", "Insurance provider", "Support provider", "Not yet established"],
        "retention": ["Documented clinical-record schedule", "Defined period; evidence unavailable", "Until care or related obligations end", "No schedule confirmed", "Not yet established"],
        "consultation": ["Patients/representatives", "Clinicians", "Caregivers", "Privacy staff", "Security staff", "Service providers", "No consultation completed", "Not yet established"],
        "uncertainties": ["Lawful-basis evidence", "Data-field necessity", "Retention/deletion", "Provider access/location", "Patient notice/rights", "Patient matching/correction", "Transfer mechanism", "Not yet assessed", "No gaps recorded (verify)"],
    },
    "Industrial and oil/gas": {
        "purposes": ["Manage worker and contractor site access", "Record safety training, permits, and competency", "Investigate incidents and coordinate emergency response", "Monitor fleet safety and operational location", "Coordinate contractor onboarding and site operations"],
        "data_subjects": ["Employees", "Contractors", "Site visitors", "Drivers/fleet operators", "Site supervisors", "Emergency contacts", "Nearby community members (if in scope)"],
        "data_categories": ["Identity/contact", "Employment/contractor", "Site-access credentials", "Training/competency", "Safety incidents/permits", "Vehicle/location", "Occupational health (if used)", "Biometric identifiers (if used)", "Access logs", "Emergency contacts"],
        "data_sources": ["Workers/contractors", "Site managers", "Access-control systems", "Training providers", "Vehicle telematics", "Incident reports", "Occupational-health provider", "Emergency-response records"],
        "third_parties": ["No third-party processor identified", "Cloud host", "Access-control provider", "Fleet/telematics provider", "Occupational-health provider", "Contractor-management provider", "Training provider", "Maintenance provider", "Not yet established"],
        "retention": ["Documented employment/safety schedule", "Defined period; evidence unavailable", "Operational or contract lifecycle", "No schedule confirmed", "Not yet established"],
        "consultation": ["Employees", "Contractors", "Worker/union representatives", "Safety staff", "Privacy staff", "Security staff", "Service providers", "No consultation completed", "Not yet established"],
        "uncertainties": ["Lawful-basis evidence", "Need for monitoring/location", "Occupational-health scope", "Retention/deletion", "Worker notice/challenge", "Accuracy of safety flags", "Provider access/location", "Transfer mechanism", "Not yet assessed", "No gaps recorded (verify)"],
    },
    "Banking": {
        "purposes": ["Open/administer customer accounts", "Verify identity and manage onboarding", "Process payments and reconcile transactions", "Detect/investigate suspected fraud", "Assess credit or service eligibility", "Provide customer support and manage complaints"],
        "data_subjects": ["Current customers", "Applicants", "Authorised representatives", "Beneficiaries", "Guarantors", "Agents/merchants", "Employees", "Fraud-reporting contacts"],
        "data_categories": ["Identity/contact", "Identity-verification evidence", "Account/transaction", "Financial information", "Device/fraud signals", "Credit/eligibility", "Customer-support records", "Employment records", "Biometric identifiers (if used)", "Access logs"],
        "data_sources": ["Customers/applicants", "Identity-verification provider", "Payment networks", "Account/transaction systems", "Customer support", "Credit-reference source", "Fraud-monitoring provider", "Agents/merchants", "Staff HR systems"],
        "third_parties": ["No third-party processor identified", "Cloud host", "Identity-verification provider", "Payment processor/network", "Credit-reference provider", "Fraud-monitoring provider", "Customer-support provider", "Agent/merchant platform", "Not yet established"],
        "retention": ["Documented account/transaction schedule", "Defined period; evidence unavailable", "While account/related obligations remain active", "No schedule confirmed", "Not yet established"],
        "consultation": ["Customers/representatives", "Applicants", "Agents/merchants", "Customer-support staff", "Privacy staff", "Security staff", "Service providers", "No consultation completed", "Not yet established"],
        "uncertainties": ["Lawful-basis evidence", "Data-field necessity", "Retention/deletion", "Identity-match accuracy", "Model logic", "Human review/challenge", "Provider access/location", "Transfer mechanism", "Not yet assessed", "No gaps recorded (verify)"],
    },
}
for _sector_config in SETUP_OPTIONS.values():
    _sector_config.update(_SETUP_COMMON)
del _SETUP_COMMON, _sector_config


SECTION_TITLES = [
    ("01", "GENERAL BACKGROUND"),
    ("02", "NATURE OF ENVISAGED (OR ONGOING) PROCESSING:"),
    ("03", "THE LAWFUL BASIS AND CONTEXT OF PROCESSING"),
    ("04", "NECESSITY AND PROPORTIONALITY:"),
    ("05", "CONSULTATION OF STAKEHOLDERS:"),
    ("06", "IDENTIFIED/POTENTIAL VULNERABILITIES"),
    ("06A", "DEGREE OF RISK AND POTENTIAL HARM TO DATA SUBJECTS"),
    ("07", "POTENTIAL DISPARATE OUTCOMES:"),
    ("08", "CROSS-BORDER DATA TRANSFER"),
    ("09", "GENERAL EVALUATION OF THE INTERPLAY OF DATA PROCESSING, PRINCIPLES OF DATA PROTECTION AND DATA SUBJECTS’ RIGHTS"),
    ("10", "RECOMMENDATIONS FOR MITIGATION OF IDENTIFIED RISKS"),
    ("10A", "FINAL ASSESSMENT AND REVIEW"),
]


FIELD_CATALOG: list[tuple[str, str, str, str]] = [
    ("01", "01.01", "General background response", "Explain the organisation’s work, processing purpose, and why a DPIA is being practised."),
    ("01", "01.ASSESSMENT", "Section 01 assessment", "Assess whether the available background information is adequate."),
    ("01", "01.RATIO", "Section 01 ratio", "RATIO (If applicable)."),
    ("02", "02.01", "Processing mode", "Will data be processed automatically, manually, or both?"),
    ("02", "02.02", "Areas or types of data", "What specific areas or types of data will be processed?"),
    ("02", "02.03", "Data subjects", "Who will this data be about?"),
    ("02", "02.04", "Scope risk", "Is there a risk of the processing exceeding the intended scope?"),
    ("02", "02.04.details", "Scope risk details", "Explain the scope risk or uncertainty."),
    ("02", "02.05", "Third-party involvement", "Will third-party companies be involved in processing?"),
    ("02", "02.05.details", "Third-party details", "Provide details of third-party processors or service providers."),
    ("02", "02.06", "Cross-border transfer", "Will processing involve sending data to other countries?"),
    ("02", "02.07", "Transfer legal justification", "If data is transferred, what legal justification exists?"),
    ("02", "02.08", "Potential risks", "What are the potential risks to data subjects?"),
    ("02", "02.09", "Specific data types", "What specific types of data will be processed?"),
    ("02", "02.10", "Estimated affected people", "How many people will be affected?"),
    ("02", "02.11", "Comparable situation reference", "Reference similar situations if there are no existing numbers."),
    ("02", "02.ASSESSMENT", "Section 02 assessment", "Assess whether the available processing information is adequate."),
    ("02", "02.RATIO", "Section 02 ratio", "RATIO (If applicable)."),
    ("03", "03.01", "Lawful basis and reasons", "State and evidence the lawful basis for processing."),
    ("03", "03.02", "Prior relationship and data subjects", "Describe prior relationships and the class of data subjects."),
    ("03", "03.ASSESSMENT", "Section 03 assessment", "Assess whether lawful-basis and context information is adequate."),
    ("03", "03.RATIO", "Section 03 ratio", "RATIO (If applicable)."),
    ("04", "04.01", "Essential processing method", "Explain why the processing method is essential."),
    ("04", "04.02", "Direct contribution to goal", "Explain how processing directly achieves the goal."),
    ("04", "04.03", "Security and privacy", "Describe security and privacy protections."),
    ("04", "04.04", "Democratic data-protection practices", "Mention democratic data-protection practices."),
    ("04", "04.05", "Alternative methods considered", "State whether alternative methods were considered."),
    ("04", "04.06", "Why other methods would not be effective", "Explain why alternatives would not achieve the purpose."),
    ("04", "04.ASSESSMENT", "Section 04 assessment", "Assess whether necessity and proportionality information is adequate."),
    ("04", "04.RATIO", "Section 04 ratio", "RATIO (If applicable)."),
    ("05", "05.01", "Stakeholder consultation response", "Identify stakeholders and consultation evidence."),
    ("05", "05.ASSESSMENT", "Section 05 assessment", "Assess whether consultation information is adequate."),
    ("05", "05.RATIO", "Section 05 ratio", "RATIO (If applicable)."),
    ("06", "06.01", "Vulnerability assessment response", "Account for confidentiality, integrity, availability, vulnerability, remediation, recovery, and capability risks."),
    ("06", "06.ASSESSMENT", "Section 06 assessment", "Assess whether vulnerability information is adequate."),
    ("06", "06.RATIO", "Section 06 ratio", "RATIO (If applicable)."),
    ("06A", "06.RISK", "Degree of risk", "Choose the fact that approximates the assessment of risk."),
    ("06A", "06.RISK.REASONS", "Degree of risk reasons", "Give succinct and cogent reasons for the risk choice."),
    ("06A", "06.HARM", "Severity of harm", "Choose the fact that approximates the assessment of harm."),
    ("06A", "06.HARM.REASONS", "Severity of harm reasons", "Give succinct and cogent reasons for the harm choice."),
    ("06A", "06A.RATIO", "Section 06A ratio", "RATIO (If applicable)."),
    ("07", "07.01", "Potential disparate outcomes response", "Consider dignity, rights, disparate outcomes, and mitigations."),
    ("07", "07.ASSESSMENT", "Section 07 assessment", "Assess whether disparate-outcomes information is adequate."),
    ("07", "07.RATIO", "Section 07 ratio", "RATIO (If applicable)."),
    ("08", "08.01", "Transfer outside Nigeria", "Will data be transferred outside Nigeria?"),
    ("08", "08.02", "Transfer countries", "Specify countries where data may be transferred."),
    ("08", "08.03", "Cross-border legal justification", "Indicate the legal justification for transfer."),
    ("08", "08.04", "Country without adequacy decision", "Address transfer to a country without an adequacy decision."),
    ("08", "08.05", "Legal and technical safeguards", "Describe safeguards protecting rights in transfer countries."),
    ("08", "08.06", "Non-citizen data protection rights", "State whether non-citizens have the same data-protection rights."),
    ("08", "08.06.details", "Non-citizen rights explanation or source", "Provide evidence or an explanation for the rights response."),
    ("08", "08.07", "Systemic discrimination", "State whether documented systemic discrimination exists."),
    ("08", "08.07.details", "Systemic discrimination evidence note", "Provide evidence or an uncertainty note."),
    ("08", "08.08", "Additional applicable laws", "List other relevant laws or regulations."),
    ("08", "08.09", "Data subject grievance redress", "Describe grievance mechanisms."),
    ("08", "08.10", "Data sovereignty considerations", "Explain data-sovereignty considerations."),
    ("08", "08.11", "National norms and public data impacts", "Assess public-good, national-norms, and remedy impacts."),
    ("08", "08.12", "Public good and national norms guidance response", "Record how the guidance is being considered."),
    ("08", "08.13", "Cross-border data security risks", "Assess breach risks in transfer jurisdictions."),
    ("08", "08.NA", "Section 08 not applicable rationale", "Record why Section 08 follow-ups are not applicable."),
    ("08", "08.ASSESSMENT", "Section 08 assessment", "Assess whether cross-border information is adequate."),
    ("08", "08.RATIO", "Section 08 ratio", "RATIO (If applicable)."),
    ("09", "09.01", "Principles and rights evaluation", "Evaluate principles and data-subject rights in context."),
    ("09", "09.04", "NDPC accountability", "State whether accountability to NDPC has been evidenced."),
    ("09", "09.04.details", "NDPC accountability explanation", "Explain the accountability response or evidence gap."),
    ("09", "09.ASSESSMENT", "Section 09 assessment", "Assess whether principles and rights information is adequate."),
    ("09", "09.RATIO", "Section 09 ratio", "RATIO (If applicable)."),
    ("10", "10.01", "Identified risks", "List potential privacy problems."),
    ("10", "10.02", "Minimum-necessary mitigations", "Describe minimum necessary technical and organisational mitigations."),
    ("10", "10.03", "Insurance and liability response", "Address insurance and responsibility."),
    ("10", "10.04", "Commitment to fixing remaining problems", "Describe how remaining problems will be addressed."),
    ("10", "10.05", "Sandbox evaluation", "Evaluate sandbox testing."),
    ("10", "10.ASSESSMENT", "Section 10 assessment", "Assess whether mitigation information is adequate."),
    ("10", "10.RATIO", "Section 10 ratio", "RATIO (If applicable)."),
    ("10A", "10.FINAL", "Final assessment", "Select the facts that best align with the assessment."),
    ("10A", "10.REVIEW", "Frequency of review", "State how frequently the DPIA should be reviewed."),
    ("10A", "10.REVIEW.REASONS", "Review frequency reasons", "Give reasons for the review frequency choice."),
]


def encode_config(config: dict[str, Any]) -> str:
    raw = json.dumps(config, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def decode_config(token: str) -> dict[str, Any] | None:
    try:
        padded = token + "=" * (-len(token) % 4)
        value = json.loads(base64.urlsafe_b64decode(padded.encode("ascii")).decode("utf-8"))
    except (ValueError, TypeError, UnicodeError, binascii.Error, json.JSONDecodeError):
        return None
    if not isinstance(value, dict) or value.get("sector") not in SECTOR_TEMPLATES:
        return None
    return normalise_config(value)


def normalise_config(config: dict[str, Any]) -> dict[str, Any]:
    result = {key: value for key, value in config.items() if key in {
        "sector", "organisation_type", "purpose", "processing_mode", "data_subjects", "data_categories",
        "sensitive_data", "financial_data", "identity_data", "affected_people", "data_sources", "profiling",
        "human_review", "third_parties", "locations", "cross_border", "transfer_countries", "retention",
        "safeguards", "consultation", "uncertainties",
    }}
    result.setdefault("data_categories", [])
    return result


def _value(config: dict[str, Any], key: str, label: str) -> str:
    value = config.get(key)
    if isinstance(value, list):
        value = ", ".join(str(item) for item in value if item)
    value = str(value or "").strip()
    return value or f"Unknown / needs evidence: {label} was not established in the configuration."


def _choice(choice: str, rationale: str) -> tuple[str, str]:
    return choice, rationale


def generate_case_study(config: dict[str, Any]) -> dict[str, Any]:
    config = normalise_config(config)
    template = SECTOR_TEMPLATES[config["sector"]]
    org = _value(config, "organisation_type", "the practice organisation type")
    purpose = _value(config, "purpose", "the main processing purpose")
    mode = _value(config, "processing_mode", "the processing mode")
    subjects = _value(config, "data_subjects", "the data subjects")
    categories = _value(config, "data_categories", "personal-data categories")
    affected = _value(config, "affected_people", "the approximate number of affected people")
    sources = _value(config, "data_sources", "data sources")
    cross_border = _value(config, "cross_border", "the cross-border transfer state")
    third_parties = _value(config, "third_parties", "third-party processors or service providers")
    locations = _value(config, "locations", "storage and processing locations")
    retention = _value(config, "retention", "retention approach")
    safeguards = _value(config, "safeguards", "security and organisational safeguards")
    consultation = _value(config, "consultation", "consultation with affected groups")
    uncertainties = _value(config, "uncertainties", "known uncertainties and evidence gaps")
    transfer_countries = _value(config, "transfer_countries", "transfer countries")
    sensitive = _value(config, "sensitive_data", "whether sensitive data is involved")
    financial = _value(config, "financial_data", "whether financial data is involved")
    identity = _value(config, "identity_data", "whether identity data is involved")
    profiling = _value(config, "profiling", "profiling or automated decision-making")
    human_review = _value(config, "human_review", "human review of decisions")
    selected_processors = config.get("third_parties")
    if isinstance(selected_processors, list):
        has_processors = bool(selected_processors) and "No third-party processor identified" not in selected_processors and "Not yet established" not in selected_processors
        processor_choice = "Yes" if has_processors else ("No" if "No third-party processor identified" in selected_processors else "Unknown")
    else:
        has_processors = bool(str(selected_processors or "").strip())
        processor_choice = "Yes" if has_processors else "Unknown"
    risk_choice = "SIGNIFICANT OR MODERATE" if any(value.lower() == "yes" for value in (sensitive, financial, identity)) else "POSSIBLE"
    harm_choice = "SIGNIFICANT OR MODERATE" if any(value.lower() == "yes" for value in (sensitive, financial, identity)) else "MARGINAL OR LOW"
    risk_note = "Provisional training hypothesis only; confirm against evidence and the completed assessment."

    overview = (
        f"Practice case — {org} in the {config['sector']} sector. "
        f"The assessment considers {purpose}. The sector template covers {template['context']}."
    )
    summary = {
        "Sector": config["sector"], "Organisation type": org, "Purpose": purpose,
        "Processing mode": mode, "Data subjects": subjects, "Data categories": categories,
        "Sensitive data": sensitive, "Financial data": financial, "Identity data": identity,
        "Approximate people affected": affected, "Data sources": sources, "Profiling / automated decisions": profiling,
        "Human review": human_review, "Third-party processors": third_parties, "Locations": locations,
        "Cross-border transfer": cross_border, "Transfer countries": transfer_countries, "Retention": retention,
        "Safeguards": safeguards, "Consultation": consultation, "Uncertainties": uncertainties,
    }

    responses: dict[str, dict[str, str]] = {}
    for section, key, label, prompt in FIELD_CATALOG:
        text = "Unknown / needs evidence: complete the configuration and gather supporting records before answering this prompt."
        suggested = ""
        rationale = ""
        if key == "01.01":
            text = f"{org} operates in the {config['sector'].lower()} sector and is assessing {purpose}. It processes {categories} about {subjects}, using {sources}. The case covers {template['context']}."
        elif key == "02.01":
            suggested, rationale = _choice(mode, "This mirrors the configured practice setting; verify the actual workflow and any manual fallback.")
            text = f"Suggested response: {mode}. Confirm which steps are automated, manual, or both from process documentation."
        elif key in {"02.02", "02.09"}:
            text = f"{categories}. Template context: {template['data']}. Confirm the exact fields and whether each is necessary."
        elif key == "02.03":
            text = subjects
        elif key == "02.04":
            suggested, rationale = _choice("Unknown", "The configuration does not establish whether processing will exceed its intended scope; document scope controls and test them.")
            text = "Unknown / needs evidence: scope boundaries and exception handling have not been evidenced."
        elif key == "02.04.details":
            text = "Unknown / needs evidence: confirm permitted purposes, access roles, secondary-use controls, and how scope exceptions are detected."
        elif key == "02.05":
            suggested, rationale = _choice(processor_choice, "This follows the selected processor options; verify contractual roles and actual access before relying on it.")
            text = f"Third-party processor information: {third_parties}."
        elif key == "02.05.details":
            text = third_parties
        elif key in {"02.06", "08.01"}:
            suggested, rationale = _choice(cross_border, "This is copied from the configuration and is not a legal adequacy or transfer conclusion.")
            text = f"Configured transfer state: {cross_border}."
        elif key in {"02.07", "03.01"}:
            text = "Unknown / needs evidence: the configuration does not establish a lawful basis, adequacy decision, or other legal justification. Obtain documented legal and DPO review."
        elif key == "02.08":
            text = template["risks"] + f" Processing mode: {mode}; profiling/automated decision-making: {profiling}; human review: {human_review}."
        elif key == "02.10":
            text = affected
        elif key == "02.11":
            text = "Unknown / needs evidence: no comparable situation has been supplied; gather relevant records before answering."
        elif key.endswith(".ASSESSMENT"):
            text = "Training note: information is partial until the configuration is evidenced and reviewed. Record what is known, what is missing, and why the gap matters; no overall legal conclusion is generated."
        elif key.endswith(".RATIO"):
            text = "Leave blank / needs human assessment: Schedule 4 does not establish a score from this configuration."
        elif key == "03.02":
            text = f"Target data subjects: {subjects}. Prior relationship: Unknown / needs evidence; confirm how each group interacts with {org}."
        elif key == "04.01":
            text = f"The configured purpose is {purpose}; the necessity of {mode} processing must be evidenced against less intrusive options."
        elif key == "04.02":
            text = f"The intended contribution is to support {purpose}. Map each data element and processing step to that purpose before relying on it."
        elif key == "04.03":
            text = f"Configured safeguards: {safeguards}. Locations: {locations}. Retention: {retention}. Confirm implementation, access logs, incident response, backups, and deletion evidence."
        elif key == "04.04":
            text = "Purpose limitation, transparency, access control, least privilege, accountability, independent review, complaint handling, security by design, and remedies are relevant practice topics; evidence is still required."
        elif key == "04.05":
            text = "Unknown / needs evidence: compare manual, aggregated, pseudonymised, delayed, or less data-intensive alternatives where relevant."
        elif key == "04.06":
            text = "Unknown / needs evidence: record why each alternative would not meet the purpose, including effectiveness, cost, accessibility, and rights impacts."
        elif key == "05.01":
            text = f"Affected-group consultation configured as: {consultation}. Potential stakeholders include {subjects}, operational owners, security and privacy teams, relevant processors, and the NDPC where applicable."
        elif key == "06.01":
            text = f"Vulnerability themes: {template['risks']} Consider confidentiality, integrity, availability, access misuse, recovery, complaint urgency, staff capability, and the vulnerability of {subjects}. Evidence gaps: {uncertainties}."
        elif key == "06.RISK":
            suggested, rationale = _choice(risk_choice, risk_note)
            text = f"Suggested response choice: {risk_choice}. This is a provisional training hypothesis based on configured data categories, not an established risk rating."
        elif key == "06.RISK.REASONS":
            text = f"The provisional hypothesis reflects sensitive/financial/identity settings ({sensitive}; {financial}; {identity}), {profiling} profiling, and {human_review} human review. Validate against access, credential, monitoring, incident, and misuse evidence."
        elif key == "06.HARM":
            suggested, rationale = _choice(harm_choice, risk_note)
            text = f"Suggested response choice: {harm_choice}. This is a provisional training hypothesis and must be tested against actual effects on data subjects."
        elif key == "06.HARM.REASONS":
            text = f"Potential harm may include distress, financial loss, denial of service, safety consequences, discrimination, or reputational impact depending on the data and decisions. Current uncertainty: {uncertainties}."
        elif key == "07.01":
            text = f"Consider dignity, accessibility, worker or patient vulnerability, financial exclusion, and disparate effects on {subjects}. Mitigations should include human review where configured ({human_review}), challenge routes, monitoring for errors, and remediation evidence."
        elif key == "08.02":
            text = transfer_countries if cross_border in {"Yes", "Unknown"} else "Not applicable because the configured transfer state is No."
        elif key in {"08.03", "08.04"}:
            text = "Unknown / needs evidence: identify the applicable transfer mechanism and determine whether an adequacy decision applies; do not infer either from this practice configuration." if cross_border != "No" else "Not applicable because the configured transfer state is No."
        elif key == "08.05":
            text = safeguards if cross_border != "No" else "Not applicable because the configured transfer state is No."
        elif key in {"08.06", "08.07"}:
            suggested, rationale = _choice("Unknown", "The configuration does not establish the relevant rights or discrimination evidence for the transfer jurisdictions.")
            text = "Unknown / needs evidence: obtain jurisdiction-specific rights and discrimination evidence before selecting Yes or No." if cross_border != "No" else "Not applicable because the configured transfer state is No."
        elif key in {"08.06.details", "08.07.details", "08.08", "08.09", "08.10", "08.11", "08.12", "08.13"}:
            text = ("Not applicable because the configured transfer state is No." if cross_border == "No" else "Unknown / needs evidence: gather jurisdiction-specific legal, rights, grievance, sovereignty, and security evidence before answering.")
        elif key == "08.NA":
            text = "Not applicable because the configured transfer state is No." if cross_border == "No" else "Not applicable only if the transfer state is No; otherwise answer the follow-up prompts."
        elif key == "09.01":
            text = "Evaluate lawfulness, fairness, transparency, purpose limitation, minimisation, accuracy, storage limitation, integrity/confidentiality, accountability, and data-subject rights against the configured workflow. Evidence gaps: " + uncertainties
        elif key == "09.04":
            suggested, rationale = _choice("Unknown", "The configuration does not establish NDPC registration or annual compliance-audit-return status.")
            text = "Unknown / needs evidence: NDPC accountability status, registration, and filing evidence are not established by this practice case."
        elif key == "09.04.details":
            text = "Unknown / needs evidence: obtain the relevant registration, filing, governance, and accountability records."
        elif key == "10.01":
            text = template["risks"] + "; excessive collection or retention; inaccurate records; weak vendor controls; and failure to honour requests or complaints."
        elif key == "10.02":
            text = f"Use least privilege, role-based access, strong authentication, logging and review, encryption where appropriate, staff training, vendor controls, tested backups, incident response, retention limits, and human review for material decisions. Confirm against safeguards: {safeguards}."
        elif key == "10.03":
            text = "Unknown / needs evidence: insurance may address some consequences but does not replace controller or processor responsibility; document ownership, liability, and escalation arrangements."
        elif key == "10.04":
            text = "Define containment, correction, notification, complaint handling, service continuity, root-cause review, and remediation owners for residual problems."
        elif key == "10.05":
            text = "A sandbox may help test integrations, access roles, monitoring, and failure handling with synthetic data before live use. Confirm whether it is practical for this case."
        elif key == "10.FINAL":
            suggested, rationale = _choice("No selection suggested", "The configuration does not establish a lawful, proportionate, or adequately mitigated final decision; human review is required.")
            text = "No final assessment is suggested. Unknown / needs evidence: this configuration does not establish necessity, proportionality, risk treatment, or a legal decision."
        elif key == "10.REVIEW":
            suggested, rationale = _choice("Unknown", "The appropriate frequency depends on evidence, change triggers, incidents, and organisational governance; do not infer it from this example.")
            text = "Unknown / needs evidence: choose a review frequency after documenting change triggers, incidents, monitoring, and governance requirements."
        elif key == "10.REVIEW.REASONS":
            text = "Review should be revisited after material changes, new data or vendors, incidents, significant model or process changes, or evidence that assumptions no longer hold. Exact frequency remains unknown."
        responses[key] = {"label": label, "prompt": prompt, "response": text, "suggested_choice": suggested, "choice_rationale": rationale}

    sections = []
    for code, title in SECTION_TITLES:
        # Preserve the explicit catalog order rather than relying on dict grouping.
        fields = [responses[key] | {"key": key} for section, key, *_ in FIELD_CATALOG if section == code]
        sections.append({"code": code, "title": title, "fields": fields})
    return {"overview": overview, "summary": summary, "sections": sections}
