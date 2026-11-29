# DPIA Training Tool

A local-first Python and Streamlit learning tool for practising a Data Privacy Impact Assessment against section 28 of the Nigeria Data Protection Act 2023, Article 28 of the GAID 2025, and Schedule 4.

## Current stage

The repository contains the reviewed requirements pack and a runnable Streamlit app. Sections 01 and 02 now render from the approved question map, with conditional display for the processing-transfer prompt. Answers remain in the active Streamlit session only; sections 03–10, durable draft saving, validation review, and document export are later stages.

This project is for training and drafting. It is not legal advice, an NDPC filing, an NDPC determination, or certified-DPO approval. A tool-generated selection cannot authorise processing.

## Run locally

Requirements: Python 3.11 or newer and Git.

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

### Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Streamlit will open the app in your browser, usually at `http://localhost:8501`.

## Clone with GitHub Desktop

1. Open GitHub Desktop and sign in to the GitHub account that has access to this private repository.
2. Select **File → Clone repository**.
3. Select `ayuba-amadi/dpia-training-tool` from the GitHub.com list, or use the repository URL:
   `https://github.com/ayuba-amadi/dpia-training-tool.git`
4. Choose a local folder and select **Clone**.
5. Open the cloned folder in a terminal, follow the local run steps above, and run `streamlit run app.py`.

## Repository layout

```text
app.py                                      Streamlit entry point
requirements.txt                            Python dependencies
requirements-pack/                          Reviewed map, schema, example and handoff
references/GAID_DPIA_Schedule4.pdf           Supplied GAID DPIA template
src/dpia_tool/                              Application modules
 data/drafts/                                Local draft location; draft files are git-ignored
docs/                                       Setup and implementation notes
.streamlit/config.toml                       Local app appearance
```

## Privacy and source handling

- The repository is private. Keep it private unless you deliberately choose otherwise.
- Do not commit real DPIA drafts, personal data, credentials, or organisational evidence. `data/drafts/*.json` is ignored by Git.
- Use the clearly fictional example for development and classroom demonstrations.
- The app currently has no external database, authentication, filing integration, or network submission feature.
- The supplied template is retained as a reference. Use the official NDPC sources linked in `docs/IMPLEMENTATION_PLAN.md` to check current wording before regulatory release.

## Source references

- Nigeria Data Protection Act 2023, section 28: official NDPC copy linked in `docs/IMPLEMENTATION_PLAN.md`.
- GAID 2025, Article 28 and Schedule 4: supplied copy in `references/` and official NDPC copy linked in `docs/IMPLEMENTATION_PLAN.md`.
