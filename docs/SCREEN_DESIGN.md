# DPIA Training Tool — Full Screen-Design Specification

> **Training and drafting specification only.** This application is a practical learning and drafting tool based on the Nigeria Data Protection Act 2023 (section 28), the General Application and Implementation Directive (GAID) 2025 (Article 28), and GAID 2025 Schedule 4. It is **not** legal advice, an NDPC filing, an NDPC determination, or certified-DPO approval. No application selection authorises personal data processing.

---

## 1. Design Principles, Legal Guardrails, and Source Hierarchy

### 1.1 Source hierarchy and audit findings

The design treats `references/GAID_DPIA_Schedule4.pdf` (printed pp. 82–100, PDF pp. 1–19) as the authoritative source text for all Schedule 4 headings, prompts, assessment narratives, ratios, risk/harm options, final assessment options, and review-frequency options, while preserving every stable `Map ID` from `requirements-pack/DPIA_Schedule4_Question_and_Screen_Map.xlsx` (`Question Map`).

Where the requirements pack conflicts with the supplied Schedule 4 PDF, this specification follows the Schedule 4 source text verbatim and flags the discrepancy for human review:

| Discrepancy | Location | Treatment in this design |
|---|---|---|
| JSON schema status (verified) | `requirements-pack/dpia_training_draft.schema.json` (111,288 bytes) | Valid UTF-8 JSON conforming to JSON Schema Draft 2020-12 (`Draft202012Validator.check_schema` passed); defines all 91 answerable `Map ID`s matching `Question Map` and validates `fictional_example_answer.json`. |
| Alphabetical sorting of grouped options in `Question Map` | `06.HARM.*` listed before `06.RISK.*`; options sorted alphabetically (`GRAVE`, `MARGINAL`, `SIGNIFICANT`; `POSSIBLE`, `PROBABLE`, `REMOTE`; `10.REVIEW.*`) | UI and export follow exact Schedule 4 PDF order (`REMOTE → POSSIBLE → PROBABLE`, then `MARGINAL → SIGNIFICANT → GRAVE`; `GO AHEAD → MODIFY → STOP`; `Monthly → Bi-Monthly → Quarterly → 2 Times in a Year → Annually → Once in 2 Years → Once in the lifecycle of the Data Processing`), while keeping stable `Map ID`s unchanged. |
| Truncated `E.g.` sentences in `Question Map` `.ASSESSMENT` rows | Sections `01`–`05`, `07`–`09` omit the section-specific `E.g.` sentence; `10.ASSESSMENT` omits `"in all the steps above"` | UI and export display the full verbatim Schedule 4 PDF assessment text. |
| Source text quirks/typos in Schedule 4 PDF | `1 to10` (p. 84), Section 04 repeating Section 03's example (p. 86), `covert or over access` (p. 90), `lose her life, all or substantial part of his or her livelihood` (p. 91), incomplete sentence `08.04` (p. 93), unclosed parenthesis in `10.01` (p. 98), missing comma in `10.04` (p. 98) | Preserved verbatim. Never silently corrected or completed by inference. |
| `02.07` conditional rule missing in `Question Map` | `Question Map` row `02.07` has blank conditional rule, while `app.py` hides `02.07` when `02.06 == "No"` | Conditional display when `02.06` is `Yes` or `Unknown` is explicitly specified; when `02.06 == "No"`, `02.07` is marked Not Applicable with rationale in export. |
| `Question Map` page citations for `08.08`–`08.13` | Listed as PDF p. 12 (printed p. 93), but actually span PDF pp. 13–14 (printed pp. 94–95) | Corrected in screen references and template comparison checklist. |
| GAID PDF URL mismatch | `Question Map` cites `/2025/03/NDP-ACT-GAID-2025-MARCH-20TH.pdf`; `IMPLEMENTATION_PLAN.md` and `app.py` cite `/2025/07/...` | Flagged for verification against official NDPC portal. |

### 1.2 Legal requirements vs. application design choices

| Category | Legal / Schedule 4 Source Requirement | Application Design Choice (Not a Legal Requirement) |
|---|---|---|
| **Statutory vs. directive basis** | NDP Act 2023 s.28 (DPIA obligation; s.28(2) prior NDPC consultation if high risk remains) and GAID 2025 Art.28 (filing, vetting, certified-DPO signature, Schedule 4 template) are distinct instruments. | Side-by-side source-context callout on Start and Review screens explaining the distinction as **Teaching guidance**. |
| **Section order & completeness** | All 10 Schedule 4 headings, prompts, assessment narratives, ratios, risk/harm blocks, 3 final assessment choices, and 7 review-frequency choices must be preserved in sequence. | Sidebar section navigator, progress bar (completion visibility only, never a compliance score), `Back` / `Save draft` / `Continue` buttons, and Review-before-export summary. |
| **Section 08 visibility** | Schedule 4 includes Section 08 (`CROSS-BORDER DATA TRANSFER`) in full. | Section 08 stays permanently in the navigation flow and export; only follow-up inputs `08.02`–`08.13` collapse when `08.01 == "No"`, with a recorded not-applicable rationale. |
| **Ratios (`01.RATIO`–`10.RATIO`)** | Schedule 4 requests a 1–10 ratio `(If applicable)` per section with no aggregation formula or threshold. | Independent integer selector `1–10` or `Not applicable / blank`. No total, average, weighted score, or colour-coded pass/fail band. |
| **Risk vs. Harm** | Schedule 4 separates `Degree of Risk` (`REMOTE`, `POSSIBLE`, `PROBABLE`) from `Severity of harm` (`MARGINAL OR LOW`, `SIGNIFICANT OR MODERATE`, `GRAVE OR EXTREME OR ENORMOUS`). | Two visually distinct stacked panels on Screen `06A`, each with its own single-choice radio group and separate reasons textarea. Never combined into a risk matrix or composite rating. |
| **Human review & vetting** | GAID Art.28(4),(12) requires human certified-DPO vetting/signature where applicable; Act s.28(2) consultation is a statutory obligation. | Persistent training-draft banner; blank human signature/accreditation block in exported document; separation of routine human judgement from genuine unresolved-source warnings. |

---

## 2. Layout, Responsive Behaviour, and Accessibility

### 2.1 Desktop-first layout (≥ 1024 px)

The desktop workspace mirrors Schedule 4's two-column `WHAT TO NOTE | MATERIAL INFORMATION` structure so the learner always sees the exact source wording beside their answer without scrolling away or opening tooltips:

```text
+----------------------------------------------------------------------------------+
| [PERSISTENT BANNER] Training Draft — Not legal advice, NDPC filing, or DPO approval |
+----------------------+-----------------------------------------------------------+
| LEFT SIDEBAR (260px) | MAIN CONTENT CANVAS (max-width 1120px, fluid)             |
|                      |                                                           |
| Draft: <Title>       | Section 02 of 10 · NATURE OF ENVISAGED (OR ONGOING) ...   |
| Status: Training     | [Status pills: 4 answered · 7 unanswered · 1 N/A · 2 MR]  |
|                      |                                                           |
| Navigation:          | +-------------------------+-----------------------------+ |
|  [✓] 00 Start        | | WHAT TO NOTE (42%)      | MATERIAL INFORMATION (58%)  | |
|  [✓] 01 Background   | | Exact Schedule 4 prompt | Learner-facing label        | |
|  [●] 02 Nature       | | (verbatim, never hidden)| [Input control]             | |
|  [ ] 03 Lawful Basis | |                         | [Map ID badge: 02.01]       | |
|  [ ] 04 Necessity    | | [Teaching guidance]     | [State badge: Unanswered]   | |
|  [ ] 05 Stakeholders | | Short labelled box      |                             | |
|  [ ] 06 Vulnerabil.  | | (distinct from law)     | [Optional: Evidence ref]    | |
|      └ 06A Risk/Harm | +-------------------------+-----------------------------+ |
|  [ ] 07 Disparate    |                                                           |
|  [ ] 08 Cross-Border | +-------------------------------------------------------+ |
|  [ ] 09 Evaluation   | | SECTION ASSESSMENT & RATIO (full-width card)          | |
|  [ ] 10 Mitigation   | | Verbatim Schedule 4 ASSESSMENT instruction            | |
|      └ 10A Final/Rev | | [Manual Review: Source ambiguity badge]               | |
|  [ ] R  Review       | | Adequacy narrative textarea + Independent Ratio (1-10)| |
|  [ ] E  Export       | +-------------------------------------------------------+ |
|                      |                                                           |
| [Completion: 18/91]  | [ ← Back ]          [ Save Draft ]          [ Continue → ]|
+----------------------+-----------------------------------------------------------+
```

### 2.2 Mobile and narrow-viewport layout (< 1024 px)

- Sidebar collapses into a labelled top drawer (`Assessment sections` button with current section indicator).
- Each prompt card stacks vertically in strict reading order:
  1. **Schedule 4 Prompt (`WHAT TO NOTE`)** — full verbatim text, visible immediately.
  2. **Teaching guidance** — visually distinct left-bordered callout labelled `Teaching guidance (not a legal requirement)`.
  3. **Answer control (`MATERIAL INFORMATION`)** — full-width input with clear learner-facing label, state badge, and stable `Map ID` tag.
- Sticky bottom navigation bar keeps `Back`, `Save Draft`, and `Continue` reachable without excessive scrolling.

### 2.3 Accessibility (WCAG 2.1 AA)

- **No hidden source prompts:** Exact Schedule 4 text is always rendered visibly beside/above the input — never hidden in `help=` tooltips or collapsed accordions.
- **Semantic landmarks and headings:** Single `<h1>` per screen (section title), `<h2>` for subsections (`Material Information`, `Section Assessment`, `Degree of Risk`, `Severity of Harm`), `<nav aria-label="Assessment sections">`, and `<main>`.
- **Form control labelling:** Every input has an explicit programmatic `<label>` tied to its learner-facing label, with `aria-describedby` linking to the verbatim Schedule 4 prompt, teaching guidance, and any validation or manual-review message.
- **Keyboard navigation:** Logical Tab order (left-to-right, top-to-bottom); radio groups navigable with arrow keys; repeatable table rows support keyboard `Add row` and `Remove row` with focus management; visible 2 px focus outlines.
- **Non-colour status encoding:** Every field state uses both an icon/symbol and explicit text (`Answered`, `Unanswered`, `Not applicable`, `Manual review`), never colour alone.

---

## 3. Field State Model and Stable Map ID Association

### 3.1 Four explicit field states

Every answerable `Map ID` (91 answerable fields; 4 additional `Map ID`s are `display instruction only` and never counted as unanswered) is tracked in one of four explicit states:

| State | Badge | Visual treatment | Trigger / Rule |
|---|---|---|---|
| **Unanswered** | `○ Unanswered` | Neutral slate border (`#94A3B8`) | Value is `null`, empty string, or empty list, and the field is currently applicable. |
| **Answered** | `● Answered` | Subtle teal/green accent (`#0F766E`) | Learner has entered a valid typed value (and required explanation/evidence if triggered). |
| **Not applicable** | `⊘ Not applicable` | Muted dashed border (`#64748B`) | Only for conditional follow-ups (`02.07` when `02.06 == "No"`; `08.02`–`08.13` when `08.01 == "No"`). Preserves source prompt in export with learner's N/A rationale. |
| **Manual review** | `⚑ Manual review` | Amber callout (`#B45309`) | Reserved strictly for **genuine unresolved legal, source, or methodology ambiguities** (ratios/adequacy definitions, risk/harm methodology, incomplete `08.04` wording, or learner-flagged legal issues). **Never** conflated with routine professional judgement. |

> **Distinction from routine human judgement:** Prompts that call for ordinary professional analysis (e.g., `03.01` lawful basis, `04.01` necessity, `09.01`–`09.04` principles/rights, `10.FINAL.*` final assessment) display a calm informational tag `Human judgement required` rather than a `Manual review` warning.

### 3.2 Stable Map ID binding

- Every UI widget binds directly to its immutable `Map ID` key (e.g., `widget_key = f"field_{map_id}"`), never to a display label.
- Answers persist under `draft["answers"][map_id]`, storing `{"map_id": ..., "value": ..., "answered": bool, "not_applicable": bool, "not_applicable_rationale": str | null, "explanation": str | null, "evidence_refs": list[str], "manual_review": bool, "manual_review_reason": str | null}`.
- Grouped single-choice options (`06.RISK.*`, `06.HARM.*`, `10.FINAL.*`, `10.REVIEW.*`) store boolean values on each option `Map ID` (at most one `true` per group) and mirror the canonical enum in `vulnerabilities.degree_of_risk`, `vulnerabilities.severity_of_harm`, `final_assessment`, and `review.frequency`.
- Section assessments (`01.ASSESSMENT`–`10.ASSESSMENT`) and ratios (`01.RATIO`–`10.RATIO`) bind to their `Map ID`s and mirror to `section_assessments.<section>.adequacy_narrative` and `.ratio`.
- Instruction-only rows (`06.RISK.INSTRUCTION`, `06.HARM.INSTRUCTION`, `10.FINAL.INSTRUCTION`, `10.REVIEW.INSTRUCTION`) render their verbatim Schedule 4 text as non-input instruction banners and are excluded from `unanswered_map_ids`.

---

## 4. Screen Flow Sequence

```mermaid
flowchart TD
    S0["00 · Start & Training Status"] --> S01["01 · General Background"]
    S01 --> S02["02 · Nature of Processing"]
    S02 --> S03["03 · Lawful Basis & Context"]
    S03 --> S04["04 · Necessity & Proportionality"]
    S04 --> S05["05 · Consultation of Stakeholders"]
    S05 --> S06["06 · Identified / Potential Vulnerabilities"]
    S06 --> S06A["06A · Degree of Risk & Severity of Harm"]
    S06A --> S07["07 · Potential Disparate Outcomes"]
    S07 --> S08["08 · Cross-Border Data Transfer (Always Visible)"]
    S08 --> S09["09 · Interplay of Principles & Rights"]
    S09 --> S10["10 · Mitigation Recommendations"]
    S10 --> S10A["10A · Final Assessment & Review Frequency"]
    S10A --> SR["R · Review Before Export"]
    SR --> SE["E · Export Training Draft (DOCX / PDF)"]
    SR -. "Jump to fix any Map ID" .-> S01
```

### Navigation rules (all assessment screens)

- **Forward (`Continue →`):** Validates typed control constraints only (e.g., integer `1–10` for ratios, non-negative integer for `02.10`, single-choice exclusivity). Never blocks navigation solely because a field is unanswered (learners may draft iteratively and see unanswered items on Screen `R`).
- **Back (`← Back`):** Returns to the immediately preceding screen in sequence, preserving all entered values in draft state.
- **Sidebar direct jump:** Allows jumping to any of the 15 screens (`00`, `01`–`06`, `06A`, `07`–`10`, `10A`, `R`, `E`) at any time, retaining current inputs.
- **Save Draft:** Application feature (not a GAID requirement) that saves local JSON only; never transmits externally or submits to NDPC.

---

## 5. Detailed Screen-by-Screen Specification

### Screen `00` — Start / Training Status *(Application feature; legal context from Act s.28 & GAID Art.28)*

- **Heading:** `Data Privacy Impact Assessment — Training Draft`
- **Displayed content:**
  - Prominent non-dismissible disclaimer banner: *"Training Draft — Not legal advice, an NDPC filing, an NDPC determination, or certified-DPO approval. A selection made in this tool cannot authorise processing."*
  - Separate statutory/directive context cards:
    - **Nigeria Data Protection Act 2023, s.28:** DPIA requirement where processing is likely to result in high risk; s.28(2) prior NDPC consultation obligation if high risk remains despite mitigation.
    - **GAID 2025, Art.28 & Schedule 4:** Operational DPIA template, filing, certified-DPO vetting, and signature provisions (applicability requires human legal/DPO confirmation).
  - Draft metadata inputs (application fields, not Schedule 4 prompts): Draft Title (text), Fictional Scenario / Exercise Label (text), Source Version Display (read-only: `NDP Act 2023 s.28`, `GAID 2025 Art.28 / Schedule 4`, `printed pp. 82–100`).
- **Navigation:** `Continue →` opens Screen `01`.

---

### Screen `01` — Section 01: `GENERAL BACKGROUND` *(Schedule 4 PDF p. 1 / printed p. 82)*

- **Navigation:** `← Back` (Screen `00`) | `Save Draft` | `Continue →` (Screen `02`)

| Map ID | Exact Schedule 4 Prompt (Verbatim) | Learner-Facing Answer Label | Control Type | Teaching Guidance *(not a legal requirement)* | Conditional / State / Validation Rules |
|---|---|---|---|---|---|
| `01.01` | Highlight the central work of the organisation, for processing of personal data and the major reasons for carrying out a DPIA. | Organisation overview and reasons for carrying out this DPIA | `long text` | Describe what the organisation does, how this processing fits into that work, and why a DPIA is being undertaken (e.g., new technology, large scale, vulnerable groups). Attach evidence references if available. | Always visible. States: Unanswered / Answered. Optional evidence reference field. |
| `01.ASSESSMENT` | **ASSESSMENT:** State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. E.g. if lack of material information on purpose limitation should make the processing score low in this particular metric on the scale of 1 to 10. | Section 01 adequacy assessment narrative | `long text` | State clearly whether the background information recorded above is adequate and explain why. This narrative stands on its own; it is not converted into an overall score. | Always visible. **Manual review flag (`⚑`):** Schedule 4 does not define "adequate" or "reasonably required". |
| `01.RATIO` | RATIO (If applicable) | Section 01 ratio (1–10, if applicable) | `number` (dropdown/input `1–10` or blank) | Optional independent 1–10 figure for this section only. Leave blank if not applicable; never aggregated with other sections. | Integer `1–10` or `null`. **Manual review flag (`⚑`):** Schedule 4 does not define "if applicable" or ratio interpretation. |

---

### Screen `02` — Section 02: `NATURE OF ENVISAGED (OR ONGOING) PROCESSING:` *(Schedule 4 PDF pp. 2–3 / printed pp. 83–84)*

- **Navigation:** `← Back` (Screen `01`) | `Save Draft` | `Continue →` (Screen `03`)
- **Cross-section note:** Cross-border transfer appears in both `02.06`–`02.07` and Section `08`. Answering `No` to `02.06` hides `02.07` (marking it `Not applicable` in export) and displays an inline reminder that **Section 08 still remains visible** in the assessment flow.

| Map ID | Exact Schedule 4 Prompt (Verbatim) | Learner-Facing Answer Label | Control Type | Teaching Guidance *(not a legal requirement)* | Conditional / State / Validation Rules |
|---|---|---|---|---|---|
| `02.01` | Will data be processed automatically (e.g. by software) or manually (e.g. by people)? | Processing mode | `single choice`: `Automated` / `Manual` / `Both` / `Unknown` | Choose how personal data is processed. *Note: `Both` and `Unknown` are application convenience options for mixed or undetermined cases, not quoted Schedule 4 categories.* | Always visible. If `Unknown`, show non-blocking clarification prompt (`Do not infer a mode`). |
| `02.02` | What specific areas or types of data will be processed (e.g. customer data, employee data)? | Areas or broad categories of data processed | `long text` | List the functional domains or broad categories of data involved (e.g., patient intake, payroll, customer support). | Always visible. |
| `02.03` | Who will this data be about (e.g. all customers, specific employee groups)? | Categories of data subjects | `long text` | Identify the specific groups of individuals whose data will be processed, noting any minors or vulnerable groups. | Always visible. |
| `02.04` | Is there a risk of the processing exceeding this intended scope? | Risk of exceeding intended scope | `yes/no/unknown` (+ conditional short explanation) | Consider function creep, secondary analytics, or unapproved sharing beyond the original purpose. | Always visible. If `Yes` or `Unknown`, display conditional textarea `Explain the scope-creep risk or uncertainty`. |
| `02.05` | Will any third-party companies be involved in processing the data? | Third-party involvement | `yes/no/unknown` (+ conditional repeatable list) | Include cloud hosts, payment gateways, contractors, or analytics vendors handling personal data on your behalf. | Always visible. If `Yes` or `Unknown`, display repeatable third-party details list (Name, Role, Notes — optional subfields). |
| `02.06` | Will this processing involve sending data to other countries (cross-border transfers)? | Cross-border data transfer indicated | `yes/no/unknown` (+ conditional note) | Consider remote hosting, overseas support teams, or foreign API providers. Section 08 will still be completed regardless of this answer. | Always visible. If `Yes` or `Unknown`, show `02.07` and cross-reference Section 08. If `No`, mark `02.07` `Not applicable` and show Section 08 reminder. |
| `02.07` | If data is transferred, what legal justification exists (e.g. contractual safeguard)? | Transfer legal justification (summary) | `long text` | Summarise the transfer basis (e.g., adequacy decision, standard contractual clauses, explicit consent). Full cross-border analysis occurs in Section 08. | **Conditional:** Shown when `02.06` is `Yes` or `Unknown`. When `02.06 == "No"`, state becomes `⊘ Not applicable` with auto-linked rationale (editable by learner) and source prompt preserved in export. |
| `02.08` | Considering the processing method and data types, what are the potential risks to data subjects (e.g. unauthorised access, discrimination)? | Potential risks to data subjects | `long text` | Identify realistic harms or privacy risks arising from how data is collected, stored, or used. | Always visible. |
| `02.09` | What specific types of data will be processed (e.g., names, email addresses, financial data)? | Specific data elements processed | `long text` | Enumerate concrete data fields (e.g., full name, NIN, phone number, health records, biometrics). | Always visible. |
| `02.10` | How many people will be affected by this data processing (estimated number)? | Estimated number of affected individuals | `number` (integer `>= 0` or blank) | Enter a whole-number estimate of affected data subjects. If unknown, leave blank and use `02.11` to cite a comparable reference. | Integer `>= 0` when entered; blank allowed. |
| `02.11` | You can reference similar situations if there are no existing numbers. | Comparable reference or basis for estimate | `long text` | Explain any benchmark, pilot, or comparable rollout used to estimate volume when exact counts do not yet exist. | Always visible. |
| `02.ASSESSMENT` | **ASSESSMENT:** State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to10) in relation to what is reasonably required. E.g. lack of material information on purpose limitation should make the processing score low on the scale of 1 to 10. E.g. lack of information on the capabilities or the processing medium in terms of collection of data, storage, access to data points or personal data files should make the processing score low in this particular metric on the scale of 1 to 10. | Section 02 adequacy assessment narrative | `long text` | Assess whether the description of processing nature, scope, and volume is sufficient to evaluate risks. *(Source typo `1 to10` preserved verbatim.)* | Always visible. **Manual review flag (`⚑`):** Source does not define "adequate" or "reasonably required". |
| `02.RATIO` | RATIO (If applicable) | Section 02 ratio (1–10, if applicable) | `number` (`1–10` or blank) | Independent 1–10 section ratio; not aggregated. | Integer `1–10` or `null`. **Manual review flag (`⚑`).** |

---

### Screen `03` — Section 03: `THE LAWFUL BASIS AND CONTEXT OF PROCESSING` *(Schedule 4 PDF p. 4 / printed p. 85)*

- **Navigation:** `← Back` (Screen `02`) | `Save Draft` | `Continue →` (Screen `04`)

| Map ID | Exact Schedule 4 Prompt (Verbatim) | Learner-Facing Answer Label | Control Type | Teaching Guidance *(not a legal requirement)* | Conditional / State / Validation Rules |
|---|---|---|---|---|---|
| `03.01` | State the lawful basis for processing personal data such as consent, legal obligation, vital interest, legitimate interest and public interest. Give reasons for choosing your lawful basis for the processing. | Lawful basis and justification | `long text` | Identify the applicable lawful basis under the NDP Act 2023 and explain why it fits this processing activity rather than another basis. | Always visible. Tag: `Human judgement required` (routine legal analysis, not an unresolved-source warning). |
| `03.02` | Additional information as to any prior relationship with the data subject will be helpful. Describe the class of data subjects targeted by the processing. | Prior relationship and target class of data subjects | `long text` | Describe whether data subjects already have a relationship with the organisation (e.g., existing employees, patients, walk-in applicants) and their reasonable expectations. | Always visible. |
| `03.ASSESSMENT` | **ASSESSMENT:** State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. E.g. lack of clear lawful basis and description of data subjects should make the processing score low in this particular metric on the scale of 1 to 10. | Section 03 adequacy assessment narrative | `long text` | Evaluate whether the lawful basis and data-subject context are documented clearly enough for review. | Always visible. **Manual review flag (`⚑`).** |
| `03.RATIO` | RATIO (If applicable) | Section 03 ratio (1–10, if applicable) | `number` (`1–10` or blank) | Independent 1–10 section ratio; not aggregated. | Integer `1–10` or `null`. **Manual review flag (`⚑`).** |

---

### Screen `04` — Section 04: `NECESSITY AND PROPORTIONALITY:` *(Schedule 4 PDF p. 5 / printed p. 86)*

- **Navigation:** `← Back` (Screen `03`) | `Save Draft` | `Continue →` (Screen `05`)

| Map ID | Exact Schedule 4 Prompt (Verbatim) | Learner-Facing Answer Label | Control Type | Teaching Guidance *(not a legal requirement)* | Conditional / State / Validation Rules |
|---|---|---|---|---|---|
| `04.01` | Explain why the chosen processing method is essential for achieving the legal reason you have for using the data. | Why this processing method is essential | `long text` | Connect the specific processing method directly to the stated lawful purpose; explain why less data or simpler steps would not suffice. | Always visible. Tag: `Human judgement required`. |
| `04.02` | Briefly explain how it directly helps you achieve your goal. | How processing directly achieves the goal | `long text` | Give a concise operational explanation of how the data flow delivers the intended outcome. | Always visible. |
| `04.03` | Describe how you will keep data secure and respect people’s privacy while processing it. | Security and privacy safeguards during processing | `long text` | Outline technical and organisational safeguards (e.g., encryption, access control, data minimisation, retention limits). | Always visible. |
| `04.04` | Mention practices common in democratic societies for data protection. | Relevant democratic-society data protection practices | `long text` | Note recognised safeguards such as transparency notices, independent oversight, proportionality checks, and redress channels. | Always visible. |
| `04.05` | Briefly state if you considered alternative methods. | Alternative methods considered | `long text` | Record any less intrusive alternatives evaluated (e.g., anonymisation, local storage, manual verification). | Always visible. Tag: `Human judgement required`. |
| `04.06` | Explain why these other methods would not be effective in achieving your legal purpose. | Why alternatives would not be effective | `long text` | Give concrete operational or legal reasons why the less intrusive alternatives could not achieve the lawful purpose. | Always visible. Tag: `Human judgement required`. |
| `04.ASSESSMENT` | **ASSESSMENT:** State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. E.g. lack of clear lawful basis and description of data subjects should make the processing score low in this particular metric on the scale of 1 to 10. | Section 04 adequacy assessment narrative | `long text` | Evaluate whether necessity and proportionality are adequately demonstrated. *(Note: the supplied Schedule 4 PDF repeats Section 03's example verbatim here; preserved as printed.)* | Always visible. **Manual review flag (`⚑`).** |
| `04.RATIO` | RATIO (If applicable) | Section 04 ratio (1–10, if applicable) | `number` (`1–10` or blank) | Independent 1–10 section ratio; not aggregated. | Integer `1–10` or `null`. **Manual review flag (`⚑`).** |

---

### Screen `05` — Section 05: `CONSULTATION OF STAKEHOLDERS:` *(Schedule 4 PDF p. 6 / printed p. 87)*

- **Navigation:** `← Back` (Screen `04`) | `Save Draft` | `Continue →` (Screen `06`)

| Map ID | Exact Schedule 4 Prompt (Verbatim) | Learner-Facing Answer Label | Control Type | Teaching Guidance *(not a legal requirement)* | Conditional / State / Validation Rules |
|---|---|---|---|---|---|
| `05.01` | Who are the stakeholders? The data subjects, Nigeria Data Protection Commission and the internal managers of the data processing (e.g. the Management level decision makers, Chief Information Security Officers, Data Protection Officers and users of the data processing medium). | Stakeholders consulted or identified | `repeatable stakeholder list` (table: Stakeholder name/group, Role *[optional]*, Consultation status/notes *[optional]*) | Add one row per stakeholder or group. Role and consultation status are optional training subfields and are not mandated by Schedule 4. | Always visible. Allow 0..N rows; empty list marks field `Unanswered`. |
| `05.02` | You may rely on surveys, carry out assessment, review instructions from Original Equipment Manufacturers and where necessary interact with them. Seek information on what can make the medium function optimally or malfunction. Seek information as to data Confidentiality, Integrity and Availability. | Consultation methods, OEM reviews, and CIA findings | `long text` | Document how stakeholders or vendors were consulted and what was learned about optimal operation, failure modes, and Confidentiality, Integrity, and Availability (CIA). | Always visible. |
| `05.ASSESSMENT` | **ASSESSMENT:** State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. E.g. lack of rigorous consultation on the Confidentiality, Integrity and Availability of data should make the processing score low in this particular metric on the scale of 1 to 10. | Section 05 adequacy assessment narrative | `long text` | Assess whether stakeholder consultation was sufficient to surface operational and CIA risks. | Always visible. **Manual review flag (`⚑`).** |
| `05.RATIO` | RATIO (If applicable) | Section 05 ratio (1–10, if applicable) | `number` (`1–10` or blank) | Independent 1–10 section ratio; not aggregated. | Integer `1–10` or `null`. **Manual review flag (`⚑`).** |

---

### Screen `06` — Section 06 (Part 1): `IDENTIFIED/POTENTIAL VULNERABILITIES` *(Schedule 4 PDF pp. 7–8 / printed pp. 88–89)*

- **Navigation:** `← Back` (Screen `05`) | `Save Draft` | `Continue →` (Screen `06A`)

| Map ID | Exact Schedule 4 Prompt (Verbatim) | Learner-Facing Answer Label | Control Type | Teaching Guidance *(not a legal requirement)* | Conditional / State / Validation Rules |
|---|---|---|---|---|---|
| `06.01` | Account for every possible risk including but not limited to possible inadvertence on the part of data subjects. State the risks to Data Confidentiality, Integrity and Availability. | Identified risks (including user inadvertence and CIA risks) | `long text` | Include human error by data subjects (e.g., misdirected messages, weak passwords) alongside technical threats to Confidentiality, Integrity, and Availability. | Always visible. |
| `06.02` | State the Data Subjects’ Vulnerability Indexes (DSVI) under the NDP ACT-GAID that may apply in the processing. | Applicable Data Subjects’ Vulnerability Indexes (DSVI) | `long text` | Note any GAID vulnerability factors affecting the data subjects (e.g., age, disability, economic dependence, power imbalance). | Always visible. |
| `06.03` | Examine efficiency or promptness in remediation process for data subjects and disaster recovery. Efficiency may be measured by the time it takes a complaint to be resolved, the satisfaction of the data subject and usefulness of the resolution taking into consideration the urgency of the complaint at the material time. | Remediation promptness and disaster recovery efficiency | `long text` | Evaluate complaint-handling turnaround times, escalation paths, and backup/recovery resilience. | Always visible. |
| `06.04` | Examine the technical capacity of persons involved in data processing - whether they are conversant with technical and organisational measures for data protection that are relevant to the level of their involvement. | Technical capacity and training of personnel | `long text` | Assess whether staff and operators have the training and competence required for their role in handling the data. | Always visible. |
| `06.05` | E.g. data rectification or data subject access request towards: admission into university, travelling, seeking medical service or preventing fraud or alleviating deprivation should be addressed urgently. A resolution which fails to address the urgency in cases such as the above lacks merit. | Handling of urgent data subject requests | `long text` | Explain how time-critical rectification or access requests (such as medical, travel, education, or fraud-prevention cases) are prioritised. | Always visible. |
| `06.ASSESSMENT` | **ASSESSMENT:** State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. Deficiency in the principles of data privacy and protection or lack of prompt remediation of data subjects’ complaints or resilient disaster recovery plan should be treated as high vulnerability. This should make the processing score very low in this particular metric on the scale of 1 to 10. | Section 06 adequacy assessment narrative | `long text` | Assess whether vulnerability analysis, DSVI identification, and remediation/DR review are adequate. | Always visible. **Manual review flag (`⚑`).** |
| `06.RATIO` | RATIO (If applicable) | Section 06 ratio (1–10, if applicable) | `number` (`1–10` or blank) | Independent 1–10 section ratio; not aggregated. | Integer `1–10` or `null`. **Manual review flag (`⚑`).** |

---

### Screen `06A` — Section 06 (Part 2): Degree of Risk and Severity of Harm *(Schedule 4 PDF pp. 8–10 / printed pp. 89–91)*

- **Navigation:** `← Back` (Screen `06`) | `Save Draft` | `Continue →` (Screen `07`)
- **Critical separation rule:** Screen `06A` renders **two visually distinct, independent cards** — **Block A: Degree of Risk** followed by **Block B: Severity of Harm**. They are **never** combined into a matrix, score, or automated conclusion. Both blocks carry a `Manual review` methodology banner noting that Schedule 4 provides descriptors without a weighting algorithm.

#### Block A — `Degree of Risk and Potential Harm to Data Subjects - taking into consideration the protocols to be followed in the processing.` *(PDF pp. 8–9 / printed pp. 89–90)*

| Map ID | Exact Schedule 4 Prompt (Verbatim) | Learner-Facing Answer Label | Control Type | Teaching Guidance *(not a legal requirement)* | Conditional / State / Validation Rules |
|---|---|---|---|---|---|
| `06.RISK.INSTRUCTION` | Choose the fact that approximates to your assessment of risk. **NOTE:** *Under NDP Act-GAID Ultimate or decisive credential means any information such as a password or a token. Once provided, it completes a transaction such as opening an email account, access to bank account or access to secure records.* | *(Instruction banner — no input)* | `display instruction only` | Read the GAID definition of "ultimate or decisive credential" before choosing one degree-of-risk option below. | Not an answer field; excluded from unanswered count. **Manual review flag (`⚑`):** No decision algorithm or weighting in source. |
| `06.RISK.REMOTE` | **REMOTE** – because personally identifiable information is: lawfully in the public domain/it is limited to nominal contact information (name, phone number and email address)/contains no sensitive personal data/ adequate measures have been put in place to guarantee its Confidentiality, Integrity and Availability and it contains no decisive or ultimate credential for authenticating valuable transactions. Mark here if this is your choice | Degree of risk: REMOTE | `single choice option (grouped)` | Option 1 of 3 in the Degree of Risk radio group. | Mutually exclusive with `POSSIBLE` and `PROBABLE`; stores boolean on option ID + enum `REMOTE` in `vulnerabilities.degree_of_risk`. |
| `06.RISK.POSSIBLE` | **POSSIBLE** - it contains decisive or ultimate credential for authenticating valuable transactions. PII may be accessed through extra-ordinary measures. Extra-Ordinary measures are measures that are beyond the state of the art or contained in directives given under public interest to address a clear and present danger or measures given under vital interest of a data subject or a third party. Mark here if this is your choice: | Degree of risk: POSSIBLE | `single choice option (grouped)` | Option 2 of 3 in the Degree of Risk radio group. | Mutually exclusive; stores boolean + enum `POSSIBLE`. |
| `06.RISK.PROBABLE` | **PROBABLE** - because it involves covert or over access to personally identifiable information. May or may not contain decisive or ultimate credential for authenticating valuable transactions. PII may be accessed through simple or complex measures. Simple or complex measures are measures that are available through existing software or through directives that are issued under a routine legal obligation. Mark here if this is your choice: | Degree of risk: PROBABLE | `single choice option (grouped)` | Option 3 of 3 in the Degree of Risk radio group. *(Source wording `covert or over access` preserved verbatim.)* | Mutually exclusive; stores boolean + enum `PROBABLE`. |
| `06.RISK.REASONS` | Give succinct and cogent reasons for your choice: | Reasons for selected Degree of Risk | `long text` | Explain which facts and protocols support your Degree of Risk selection above. | Always visible beneath Block A radio group. Mirrors to `vulnerabilities.degree_of_risk_reasons`. |

#### Block B — `Severity of harm` *(PDF pp. 9–10 / printed pp. 90–91)*

| Map ID | Exact Schedule 4 Prompt (Verbatim) | Learner-Facing Answer Label | Control Type | Teaching Guidance *(not a legal requirement)* | Conditional / State / Validation Rules |
|---|---|---|---|---|---|
| `06.HARM.INSTRUCTION` | Choose the fact that approximates to your assessment of harm to data subjects. | *(Instruction banner — no input)* | `display instruction only` | Assess severity of potential harm to data subjects independently from the Degree of Risk selected above. | Not an answer field; excluded from unanswered count. **Manual review flag (`⚑`):** Keep separate from Degree of Risk. |
| `06.HARM.MARGINAL` | **MARGINAL OR LOW** – because the data processing does not involve sensitive personal data. The processing may not create any avenue through which the data subject may lose his or her life or livelihoods. Mark here if this is your choice: | Severity of harm: MARGINAL OR LOW | `single choice option (grouped)` | Option 1 of 3 in the Severity of Harm radio group. | Mutually exclusive; stores boolean + enum `MARGINAL_OR_LOW` in `vulnerabilities.severity_of_harm`. |
| `06.HARM.SIGNIFICANT` | **SIGNIFICANT OR MODERATE** – because the data processing involves sensitive personal data or the processing may create avenue through which the data subject may lose some marginal fraction of his or her valuables. Mark here if this is your choice: | Severity of harm: SIGNIFICANT OR MODERATE | `single choice option (grouped)` | Option 2 of 3 in the Severity of Harm radio group. | Mutually exclusive; stores boolean + enum `SIGNIFICANT_OR_MODERATE`. |
| `06.HARM.GRAVE` | **GRAVE OR EXTREME OR ENORMOUS** - because the data processing involves sensitive personal data, ultimate or decisive credentials. The processing may create an avenue through which the data subject may lose her life, all or substantial part of his or her livelihood. Mark here if this is your choice: | Severity of harm: GRAVE OR EXTREME OR ENORMOUS | `single choice option (grouped)` | Option 3 of 3 in the Severity of Harm radio group. | Mutually exclusive; stores boolean + enum `GRAVE_OR_EXTREME_OR_ENORMOUS`. |
| `06.HARM.REASONS` | Give succinct and cogent reasons for your choice: | Reasons for selected Severity of Harm | `long text` | Explain the potential real-world impact on data subjects that justifies your Severity of Harm selection. | Always visible beneath Block B radio group. Mirrors to `vulnerabilities.severity_of_harm_reasons`. |

---

### Screen `07` — Section 07: `POTENTIAL DISPARATE OUTCOMES:` *(Schedule 4 PDF p. 11 / printed p. 92)*

- **Navigation:** `← Back` (Screen `06A`) | `Save Draft` | `Continue →` (Screen `08`)

| Map ID | Exact Schedule 4 Prompt (Verbatim) | Learner-Facing Answer Label | Control Type | Teaching Guidance *(not a legal requirement)* | Conditional / State / Validation Rules |
|---|---|---|---|---|---|
| `07.01` | Consider how data processing might intersect with other rights, particularly the right to human dignity. How can you mitigate risks to these rights? | Intersection with human dignity and other rights (and mitigations) | `long text` | Consider non-privacy rights such as dignity, non-discrimination, freedom of movement, or freedom of expression, and how harms to those rights can be mitigated. | Always visible. |
| `07.02` | For example, a survey of disadvantaged group for a good cause (e.g. free healthcare) could still lead to further stigmatisation if the data is handled by people with little sympathy or data security is not adequate. | Assessment of stigmatisation or disparate impact on disadvantaged groups | `long text` | Reflect on whether well-intentioned collection could inadvertently stigmatise or disadvantage specific groups if mishandled. | Always visible. |
| `07.03` | Cameras used for security can also limit people’s privacy, for example, the use of CCTV. These are deployed for security; however, this may infringe on the right to privacy or inhibit freedom of expression. | Surveillance, chilling-effect, or privacy/expression trade-offs | `long text` | Address whether monitoring or security tools (such as CCTV or tracking) could chill expression or disproportionately affect privacy. | Always visible. |
| `07.ASSESSMENT` | **ASSESSMENT:** State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. E.g. if lack of material information on the intersection of the processing with other fundamental rights and freedoms that are closely associated with the processing should make the processing score low in this particular metric on the scale of 1 to 10. | Section 07 adequacy assessment narrative | `long text` | Evaluate whether potential disparate outcomes and intersections with fundamental rights have been adequately examined. | Always visible. **Manual review flag (`⚑`).** |
| `07.RATIO` | RATIO (If applicable) | Section 07 ratio (1–10, if applicable) | `number` (`1–10` or blank) | Independent 1–10 section ratio; not aggregated. | Integer `1–10` or `null`. **Manual review flag (`⚑`).** |

---

### Screen `08` — Section 08: `CROSS-BORDER DATA TRANSFER` *(Schedule 4 PDF pp. 12–14 / printed pp. 93–95)*

- **Navigation:** `← Back` (Screen `07`) | `Save Draft` | `Continue →` (Screen `09`)
- **Mandatory visibility rule:** Section `08`, prompt `08.01`, `08.ASSESSMENT`, and `08.RATIO` **always remain visible** in the assessment flow and export — even when `02.06 == "No"` or `08.01 == "No"`.
- **Conditional follow-up rule:** Only `08.02`–`08.13` are conditional on `08.01`:
  - When `08.01` is `Yes` or `Unknown`: all follow-up prompts `08.02`–`08.13` are shown as active inputs.
  - When `08.01` is `No`: `08.02`–`08.13` collapse into a compact, read-only summary showing each verbatim source prompt with badge `⊘ Not applicable`, accompanied by a **Learner not-applicable rationale** textarea (e.g., *"All processing and storage occur exclusively on servers located within Nigeria"*). All source prompts remain in the exported document.
  - If `02.06` and `08.01` disagree (e.g., `02.06 == "Yes"` and `08.01 == "No"`), display a non-blocking consistency notice without overwriting either field.

| Map ID | Exact Schedule 4 Prompt (Verbatim) | Learner-Facing Answer Label | Control Type | Teaching Guidance *(not a legal requirement)* | Conditional / State / Validation Rules |
|---|---|---|---|---|---|
| `08.01` | Will Data Be Transferred Outside Nigeria? | Will data be transferred outside Nigeria? | `yes/no/unknown` | Answer based on actual data storage, transit, support access, or vendor locations. Cross-check against `02.06`. | **Always visible.** Controls conditional display of `08.02`–`08.13`. |
| `08.02` | If yes, specify the countries where the data may be transferred. | Destination countries | `long text` | List every destination country, including cloud regions and sub-processor locations. | Shown when `08.01` is `Yes` or `Unknown`; `⊘ N/A` with rationale when `No`. |
| `08.03` | Indicate the legal justification for transferring data under Sections 41-42 of the NDP Act (e.g. consent, adequacy decisions by the NDPC). | Legal justification under NDP Act ss. 41–42 | `long text` | Identify the specific statutory transfer basis under sections 41–42 of the NDP Act 2023 and supporting instruments. | Conditional on `08.01 ∈ {Yes, Unknown}`. Tag: `Human judgement required`. |
| `08.04` | If transferring to a country in respect of which the Commission has not made an adequacy decision. | Transfer to non-adequacy country (incomplete source prompt — record notes/clarification) | `long text` | **Source issue:** This sentence is incomplete in the supplied Schedule 4 PDF. Record any relevant facts or safeguards for non-adequacy transfers and flag for human legal review; do not treat this tool as completing the legal test. | Conditional on `08.01 ∈ {Yes, Unknown}`. **Manual review flag (`⚑`):** Incomplete Schedule 4 source sentence preserved verbatim. |
| `08.05` | Briefly describe the legal and technical safeguards in place to protect human rights in those countries, considering relevant international instruments like the United Nations Universal Declaration of Human Rights and relevant international covenants. | Legal and technical human-rights safeguards in destination countries | `long text` | Describe enforceable legal protections and technical controls (e.g., encryption, key custody) protecting human rights in the destination jurisdiction(s). | Conditional on `08.01 ∈ {Yes, Unknown}`. Tag: `Human judgement required`. |
| `08.06` | Mention if non-citizens have the same data protection rights as citizens in those countries. | Equal data protection rights for non-citizens | `yes/no/unknown + explanation` | Select `Yes`, `No`, or `Unknown`, and note the legal basis or source checked for non-citizen rights in the destination country. | Conditional on `08.01 ∈ {Yes, Unknown}`. |
| `08.07` | Indicate if there are documented instances of systemic discrimination against vulnerable groups. | Documented systemic discrimination against vulnerable groups | `yes/no/unknown + evidence note` | Select `Yes`, `No`, or `Unknown`, and cite any credible human-rights reports or evidence reviewed. | Conditional on `08.01 ∈ {Yes, Unknown}`. |
| `08.08` | **Additional Applicable Laws:** List any other relevant data protection laws or regulations that apply to the transfer, such as the ECOWAS Supplementary Act, African Union Convention, or the GDPR (if applicable). | Additional applicable regional or foreign laws | `long text` | List any regional treaties or foreign data protection laws that apply alongside the NDP Act 2023. | Conditional on `08.01 ∈ {Yes, Unknown}`. |
| `08.09` | **Data Subject Grievance Redress:** Describe the specific mechanisms for data subjects to address any grievances related to data transfer (e.g. complaints, procedures). | Cross-border grievance redress mechanisms | `long text` | Explain how an affected individual in Nigeria can raise and resolve a complaint regarding transferred data. | Conditional on `08.01 ∈ {Yes, Unknown}`. |
| `08.10` | **Data Sovereignty Considerations:** Explain the effectiveness of data sovereignty principles (keeping data within Nigeria) in this specific case. Consider if the data processing is for public service or inherently governmental function. | Data sovereignty and public-service / governmental function considerations | `long text` | Assess whether local hosting within Nigeria is feasible or required, especially if public-service or governmental data is involved. | Conditional on `08.01 ∈ {Yes, Unknown}`. Tag: `Human judgement required`. |
| `08.11` | State if (i) The processing may adversely impact national norms/initiatives on: Unity, Faith, Peace and Progress (ii) Loss of access to sovereign or public data for public good may undermine performance of government functions that are data driven. E.g. for security, economic and democratic development (iii) Data subjects may not be able to obtain immediate and effective remedy for violation of their data subjects rights in jurisdictions where their data may be processed. | Assessment of factors (i), (ii), and (iii) on national norms, sovereign data, and remedies | `long text` | Address all three sub-points `(i)`, `(ii)`, and `(iii)` explicitly in your response. | Conditional on `08.01 ∈ {Yes, Unknown}`. Tag: `Human judgement required`. |
| `08.12` | For guidance on public good and national norms see Fundamental Objectives and Directive Principles of State Policy, Chapter II of the Constitution of the Federal Republic of Nigeria, 1999. | Notes on Chapter II Constitutional guidance (if applicable) | `long text` | Record how Chapter II of the 1999 Constitution was considered in relation to public good and national norms, if relevant. | Conditional on `08.01 ∈ {Yes, Unknown}`. |
| `08.13` | **Data Security Risks:** Assess any potential risks of data breaches in the transfer jurisdictions, considering actions by state or non-state actors. | Data security risks from state or non-state actors in transfer jurisdictions | `long text` | Consider both cyber threats from non-state actors and statutory surveillance/access powers by foreign state authorities. | Conditional on `08.01 ∈ {Yes, Unknown}`. Tag: `Human judgement required`. |
| `08.ASSESSMENT` | **ASSESSMENT:** State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. E.g. lack of material information on the enjoyment of fundamental freedoms in line with international bill of rights should make the processing score low in this particular metric on the scale of 1 to 10. | Section 08 adequacy assessment narrative | `long text` | Assess whether cross-border transfer facts (or the no-transfer rationale) are adequately documented. | **Always visible.** **Manual review flag (`⚑`).** |
| `08.RATIO` | RATIO (If applicable) | Section 08 ratio (1–10, if applicable) | `number` (`1–10` or blank) | Independent 1–10 section ratio; leave blank if not applicable. | **Always visible.** Integer `1–10` or `null`. **Manual review flag (`⚑`).** |

---

### Screen `09` — Section 09: `GENERAL EVALUATION OF THE INTERPLAY OF DATA PROCESSING, PRINCIPLES OF DATA PROTECTION AND DATA SUBJECTS’ RIGHTS` *(Schedule 4 PDF pp. 15–16 / printed pp. 96–97)*

- **Navigation:** `← Back` (Screen `08`) | `Save Draft` | `Continue →` (Screen `10`)

| Map ID | Exact Schedule 4 Prompt (Verbatim) | Learner-Facing Answer Label | Control Type | Teaching Guidance *(not a legal requirement)* | Conditional / State / Validation Rules |
|---|---|---|---|---|---|
| `09.01` | Itemise the principles of data protection and data subjects’ rights. | Itemised data protection principles and data subjects’ rights | `long text` | List the applicable NDP Act 2023 data protection principles (e.g., lawfulness, fairness, transparency, purpose limitation, minimisation, accuracy, storage limitation, security, accountability) and data subject rights. | Always visible. Tag: `Human judgement required`. |
| `09.02` | State succinctly the operation of each of the principles and rights in the data processing under assessment. | Operation of each principle and right in this processing | `long text` | Briefly explain how each itemised principle and right works in practice for this specific processing activity. | Always visible. Tag: `Human judgement required`. |
| `09.03` | **E.g. The need for Lawfulness, Fairness and Transparency in data processing:** *There is a clear legal ground identified in the processing, the data subjects are not prejudiced and the material information relating to processing are given before, during and after processing to data subjects. Where a procedure of data processing does not mandate the giving of information to data subjects for overriding security reasons or in other circumstances where lawful derogation is permitted, the processing is still subject to statutory guidance or review by NDPC or to judicial proceedings.* | Application of lawfulness, fairness, transparency, and any lawful derogations | `long text` | Explain how notice is given before, during, and after processing, and document any statutory derogation or oversight mechanism if notice is restricted. | Always visible. Tag: `Human judgement required`. |
| `09.04` | It is important to state whether or not the data controller or data processor is accountable to NDPC by way of registration and by filing annual NDP Act Compliance Audit Returns. | NDPC registration and annual Compliance Audit Returns accountability | `yes/no/unknown + explanation` | Select `Yes`, `No`, or `Unknown`, and briefly note registration status and annual Compliance Audit Return (CAR) filing status where known. | Always visible. Tag: `Human judgement required`. |
| `09.ASSESSMENT` | **ASSESSMENT:** State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required, e.g. lack of material information on how **EACH** of the principles and rights operates within the context of the processing should make the processing score low in this particular metric on the scale of 1 to 10. | Section 09 adequacy assessment narrative | `long text` | Check whether every itemised principle and data subject right has been addressed individually. | Always visible. **Manual review flag (`⚑`).** |
| `09.RATIO` | RATIO (If applicable) | Section 09 ratio (1–10, if applicable) | `number` (`1–10` or blank) | Independent 1–10 section ratio; not aggregated. | Integer `1–10` or `null`. **Manual review flag (`⚑`).** |

---

### Screen `10` — Section 10 (Part 1): `RECOMMENDATIONS FOR MITIGATION OF IDENTIFIED RISKS` *(Schedule 4 PDF pp. 17–18 / printed pp. 98–99)*

- **Navigation:** `← Back` (Screen `09`) | `Save Draft` | `Continue →` (Screen `10A`)

| Map ID | Exact Schedule 4 Prompt (Verbatim) | Learner-Facing Answer Label | Control Type | Teaching Guidance *(not a legal requirement)* | Conditional / State / Validation Rules |
|---|---|---|---|---|---|
| `10.01` | **Risks:** List all the potential problems identified during the DPIA related to data privacy (e.g. data breaches, unauthorised access. | Identified privacy risks list | `repeatable risk list` (1 risk per row; add/remove rows) | Record each distinct privacy risk identified across Sections 01–09. *(Source unclosed parenthesis preserved verbatim.)* | Allow empty draft (flagged as `Unanswered` on Review). No automatic severity/likelihood calculation. |
| `10.02` | **Mitigating Risks (Minimum Necessary):** For each risk, explain the simplest and most effective technical and organisational method you will take to reduce the risk (e.g. strong passwords, access controls) | Mitigation measures table | `repeatable mitigation table` (Columns: Linked Risk, Technical/Organisational Measure, Residual-Problem Response, Evidence Reference) | Pair each risk with a practical, minimum-necessary control. Do not imply that listing a control automatically eliminates risk. | Repeatable rows mirrored to `mitigations[]`. No automatic sufficiency conclusion. |
| `10.03` | **Insurance and Liability:** While insurance might help with some issues, it does not replace your responsibility for protecting data. | Insurance and liability notes | `long text` | Note any cyber-insurance or contractual liability cover, while confirming primary data-protection accountability remains with the controller/processor. | Always visible. |
| `10.04` | **Commitment to Fixing Problems:** If the measures in point 2, do not completely eliminate the risk, explain how you will address any problems that can still occur (e.g., containment measures, indemnity notifying affected individuals). | Residual-risk response and incident remediation commitment | `long text` | Describe containment, breach notification, indemnity, and remediation steps if residual risk materialises. *(Source punctuation preserved verbatim.)* | Always visible. |
| `10.05` | **Sandboxes (Optional):** Evaluate if using a “sandbox” (a simulated environment) to test the data processing activity before full implementation would be beneficial. | Sandbox testing evaluation (Optional) | `long text` | Optional field: note whether piloting in a simulated/isolated environment would help validate controls before go-live. | Explicitly labelled `Optional` per Schedule 4; blank does not trigger a missing-required warning. |
| `10.ASSESSMENT` | **ASSESSMENT:** State in the column below whether or not the information available in all the steps above is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required, e.g. if lack of material information on purpose limitation should make the processing score low in this particular metric on the scale of 1 to 10. | Section 10 adequacy assessment narrative | `long text` | Assess whether the risk list, mitigation measures, and residual-risk commitments across all steps above are adequately documented. | Always visible. **Manual review flag (`⚑`).** |
| `10.RATIO` | RATIO (If applicable) | Section 10 ratio (1–10, if applicable) | `number` (`1–10` or blank) | Independent 1–10 section ratio; not aggregated. | Integer `1–10` or `null`. **Manual review flag (`⚑`).** |

---

### Screen `10A` — Section 10 (Part 2): Final Assessment and Frequency of Review *(Schedule 4 PDF pp. 18–19 / printed pp. 99–100)*

- **Navigation:** `← Back` (Screen `10`) | `Save Draft` | `Continue →` (Screen `R` — Review before export)
- **Prominent guardrail banner above Final Assessment:** *"Selecting an option below records your training-draft view only. It is not legal advice, certified-DPO approval, or NDPC authorisation. Under NDP Act 2023 s.28(2), if high risk remains despite mitigation measures, prior consultation with the NDPC is a statutory obligation."*

#### Block A — `FINAL ASSESSMENT` *(PDF p. 18 / printed p. 99)*

| Map ID | Exact Schedule 4 Prompt (Verbatim) | Learner-Facing Answer Label | Control Type | Teaching Guidance *(not a legal requirement)* | Conditional / State / Validation Rules |
|---|---|---|---|---|---|
| `10.FINAL.INSTRUCTION` | **FINAL ASSESSMENT:** Select the facts that best align with your assessment | *(Instruction banner — no input)* | `display instruction only` | Choose at most one of the three Schedule 4 options below, based on your documented evidence. | Not an answer field; excluded from unanswered count. |
| `10.FINAL.GO_AHEAD` | **GO AHEAD:** Data Processing may be carried out because the risk is remote and the recommendations are adequate in addressing the risks in the unlikely event of their occurrence. This assessment particularly takes into account the concrete evidence of necessity and proportionality of the processing, the high degree of enjoyment of data subject rights, data subjects may reasonably expect that their personal data may be processed under the lawful basis recognised by the NDP Act. Mark here if this is your choice: | GO AHEAD | `single choice option (grouped)` | Option 1 of 3. Does not confer legal authorisation. | Mutually exclusive; boolean on option ID + enum `GO_AHEAD` in `final_assessment`. Tag: `Human judgement required`. |
| `10.FINAL.MODIFY` | **MODIFY DATA PROCESSING:** Data Processing may be carried out subject to fundamental modifications as recommended in the DPIA. This assessment particularly takes into account the concrete evidence of necessity and proportionality of the processing and the high degree of enjoyment of data subject rights. Any derogation falls within the scope permitted under the 1999 Constitution of the Federal Republic of Nigeria or there are no derogations because the data subjects may reasonably expect that their personal data may be processed under the lawful basis recognised by the NDP Act. Mark here if this is your choice: | MODIFY DATA PROCESSING | `single choice option (grouped)` | Option 2 of 3. Indicates modifications are needed before or during processing. | Mutually exclusive; boolean + enum `MODIFY_DATA_PROCESSING`. Tag: `Human judgement required`. |
| `10.FINAL.STOP` | **STOP DATA PROCESSING:** Data Processing should be stopped on the ground that the general nature of the processing appears to be unnecessary and disproportionate. The derogations may fall outside the scope permitted under 1999 Constitution of the Federal Republic of Nigeria. This assessment also takes into consideration other less intrusive methods of data processing, inherent risks and disparate outcomes of the processing. Mark here if this is your choice: | STOP DATA PROCESSING | `single choice option (grouped)` | Option 3 of 3. Indicates processing appears unnecessary or disproportionate. | Mutually exclusive; boolean + enum `STOP_DATA_PROCESSING`. Tag: `Human judgement required`. |

#### Block B — `FREQUENCY OF REVIEW` *(PDF pp. 18–19 / printed pp. 99–100)*

| Map ID | Exact Schedule 4 Prompt (Verbatim) | Learner-Facing Answer Label | Control Type | Teaching Guidance *(not a legal requirement)* | Conditional / State / Validation Rules |
|---|---|---|---|---|---|
| `10.REVIEW.INSTRUCTION` | **FREQUENCY OF REVIEW:** State how frequently the DPIA should be reviewed and give succinct and cogent reasons for your choice. | *(Instruction banner — no input)* | `display instruction only` | Select one review interval below and explain your reasoning in the text box that follows. | Not an answer field; excluded from unanswered count. |
| `10.REVIEW.MONTHLY` | Monthly | Monthly | `single choice option (grouped)` | Review every month. | Mutually exclusive group (7 options); mirrors to `review.frequency`. |
| `10.REVIEW.BI_MONTHLY` | Bi-Monthly | Bi-Monthly | `single choice option (grouped)` | Review every two months. | Mutually exclusive group. |
| `10.REVIEW.QUARTERLY` | Quarterly | Quarterly | `single choice option (grouped)` | Review every quarter. | Mutually exclusive group. |
| `10.REVIEW.2_TIMES_IN_A_YEAR` | 2 Times in a Year | 2 Times in a Year | `single choice option (grouped)` | Review semi-annually. | Mutually exclusive group. |
| `10.REVIEW.ANNUALLY` | Annually | Annually | `single choice option (grouped)` | Review once per year. | Mutually exclusive group. |
| `10.REVIEW.ONCE_IN_2_YEARS` | Once in 2 Years | Once in 2 Years | `single choice option (grouped)` | Review once every two years. | Mutually exclusive group. |
| `10.REVIEW.ONCE_IN_THE_LIFECYCLE_OF_THE_DATA_PROCESSING` | Once in the lifecycle of the Data Processing | Once in the lifecycle of the Data Processing | `single choice option (grouped)` | Single review for a fixed, bounded processing lifecycle. | Mutually exclusive group. |
| `10.REVIEW.REASONS` | GIVE COGENT AND SUCCINCT REASONS FOR YOUR CHOICE | Reasons for chosen review frequency | `long text` | Explain why the chosen cadence matches the pace of change, sensitivity, and risk profile of the processing. | Always visible beneath the 7 frequency options. Mirrors to `review.rationale`. |

---

### Screen `R` — Review Before Export *(Application feature — not a GAID requirement)*

- **Navigation:** `← Back` (Screen `10A`) | `Save Draft` | `Continue →` (Screen `E`)
- **Four strictly separated review tabs/groups:**
  1. **Unanswered Fields (by section):** Lists every unanswered applicable `Map ID` with a `Jump to field →` button. Excludes the 4 instruction-only rows and optional `10.05` (shown separately as `Optional — blank`).
  2. **Not Applicable Conditional Fields:** Lists `02.07` and/or `08.02`–`08.13` when marked `⊘ Not applicable`, together with the learner's recorded rationale.
  3. **Routine Human Judgement Items:** Lists completed/open judgement prompts (lawful basis, necessity, vulnerabilities, final assessment, review cadence) as a reminder that legal and professional accountability remains human.
  4. **Unresolved Source / Legal Ambiguity Flags (`⚑ Manual Review`):** Lists genuine unresolved methodology/source ambiguities separately — section adequacy/ratio definitions (`01`–`10`), risk/harm weighting (`06A`), incomplete `08.04` wording, and GAID Art.28 operational filing/vetting verification.
- **Independent Ratio Summary Table:** Displays `01.RATIO` through `10.RATIO` individually side by side (`Entered value` or `Blank / If applicable`), with an explicit caption: *"Ratios are independent section figures from Schedule 4; no total or average is calculated."*

---

### Screen `E` — Export Training Draft *(Application feature — not an NDPC filing)*

- **Navigation:** `← Back` (Screen `R`) | `Save Draft JSON` | `Generate DOCX` | `Generate PDF Preview`
- **Displayed content:**
  - Persistent warning: *"Local export only. This generates a Training Draft document for review; it does not file anything with the NDPC."*
  - Pre-export checklist preview confirming:
    - All 10 Schedule 4 sections included in exact sequence (including Section 08).
    - Separate Degree of Risk and Severity of Harm blocks.
    - All 3 Final Assessment options and all 7 Review Frequency options preserved.
    - Exceptions / Review Appendix attached (unanswered `Map ID`s and `Manual review` flags).
    - Blank human reviewer / certified-DPO vetting, accreditation, signature, and date block left empty for human execution.

---

## 6. Map ID Completeness Summary

- **Total rows in `Question Map`:** 95
  - **Answerable fields:** 91 (`01`: 3, `02`: 13, `03`: 4, `04`: 8, `05`: 4, `06`: 15, `07`: 5, `08`: 15, `09`: 6, `10`: 18)
  - **Display-instruction-only rows:** 4 (`06.RISK.INSTRUCTION`, `06.HARM.INSTRUCTION`, `10.FINAL.INSTRUCTION`, `10.REVIEW.INSTRUCTION`)
- **All 95 Map IDs** are accounted for in Sections 5 above and mapped 1:1 to UI controls or instruction banners.
