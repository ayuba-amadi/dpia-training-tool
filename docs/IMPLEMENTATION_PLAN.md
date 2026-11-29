# Implementation plan and source register

## Build sequence

1. Convert the reviewed Question Map into a stable application field catalogue. Preserve each Map ID and source prompt.
2. Implement Schedule 4 sections in order. Keep Section 08 visible; make only its transfer-specific follow-ups conditional.
3. Add local draft state and validation against `requirements-pack/dpia_training_draft.schema.json`.
4. Show unanswered items, routine human judgement prompts, and unresolved-source warnings in separate groups.
5. Generate a DOCX that preserves Schedule 4 order and headings. Keep certified-DPO fields blank for human completion. Consider PDF export after DOCX fidelity is established.
6. Compare the generated document against the supplied Schedule 4 pages before using it in a classroom demonstration.
7. Build the teaching slides only after the local assessment flow is usable.

## Regulatory guardrails

- Nigeria Data Protection Act 2023 section 28 and GAID 2025 Article 28 are mapped separately.
- Do not invent legal thresholds, scoring formulas, aggregation rules, or automatic conclusions.
- Preserve Schedule 4's section ratios independently; do not calculate an overall score.
- Keep degree of risk separate from severity of harm.
- An application selection is not NDPC approval, a filing, or certified-DPO vetting.
- The application is a training and drafting aid. Legal interpretation, filing, and certified-DPO review remain human responsibilities.

## Official source register

- Nigeria Data Protection Act 2023, official NDPC copy: <https://ndpc.gov.ng/wp-content/uploads/2024/03/Nigeria_Data_Protection_Act_2023.pdf>
- General Application and Implementation Directive (GAID) 2025, official NDPC copy: <https://ndpc.gov.ng/wp-content/uploads/2025/07/NDP-ACT-GAID-2025-MARCH-20TH.pdf>
- Working Schedule 4 copy supplied for this project: `references/GAID_DPIA_Schedule4.pdf`
- Reviewed requirements pack: `requirements-pack/`
