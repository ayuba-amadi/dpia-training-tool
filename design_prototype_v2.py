"""DPIA Training Tool — Schedule 4 continuous-layout pilot.

Run with:
    streamlit run design_prototype_v2.py

This training demo covers Schedule 4 Sections 01 through 10A. Generated reports are
created in memory for download; the app does not save, score, file, approve, or provide legal advice.
"""
from __future__ import annotations

from html import escape
import re

import streamlit as st

from schedule4_export import generate_docx, generate_pdf


st.set_page_config(
    page_title="DPIA Demo — Schedule 4",
    page_icon="▦",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown(
    """
    <style>
    :root { --ink: #17212b; --muted: #52606d; --line: #82998a; --green: #245f49; --pale: #f3f5dc; --assessment: #f7f1c9; }
    .stApp { background: #ffffff; color: var(--ink); }
    .block-container { max-width: 1500px; padding-top: 1.15rem; padding-bottom: 4rem; }
    section[data-testid="stSidebar"] .block-container { padding-top: 1.15rem !important; }
    h1, h2, h3 { color: var(--green); letter-spacing: -0.02em; }
    .page-title { box-sizing: border-box; width: 100%; margin: 0 auto .35rem !important; color: var(--green); font-size: 2rem !important; line-height: 1.2; text-align: center !important; }
    .intro-line { color: var(--muted); font-size: 12pt; line-height: 1.4; margin: 0 0 1.7rem; text-align: center; }
    .section-table { margin-top: 2rem; }
    html, body, [data-testid="stAppViewContainer"] { scroll-padding-top: 4.5rem; }
    #section-01, #section-02, #section-03, #section-04, #section-05, #section-06, #section-06a, #section-07, #section-08, #section-09, #section-10, #section-10a { scroll-margin-top: 4.5rem; }
    .section-title { box-sizing: border-box; width: 100%; min-height: 2.8rem; display: flex; align-items: center; justify-content: center !important; background: var(--green); color: white; font-weight: 700; font-size: 14pt !important; line-height: 1.25; padding: .65rem .8rem; text-align: center !important; overflow-wrap: anywhere; }
    .section-title span, .column-head span, .sn span { display: block; width: 100%; text-align: center !important; }
    .column-head { box-sizing: border-box; width: 100%; background: var(--pale); color: var(--green); font-weight: 700; font-size: 12pt !important; min-height: 2.45rem; padding: .62rem .8rem; display: flex; align-items: center; justify-content: center !important; text-align: center !important; }
    .column-head p, .section-title p { margin: 0; }
    .prompt, .assessment, .ratio-label, .stMarkdown, .stCaption { font-size: 12pt; }
    .prompt { box-sizing: border-box; width: 100%; padding: .45rem .7rem; line-height: 1.45; color: var(--ink); overflow-wrap: anywhere; word-break: normal; white-space: normal; text-align: justify; text-justify: inter-word; }
    .sn { box-sizing: border-box; width: 100%; min-height: 3rem; display: flex; align-items: center; justify-content: center !important; font-weight: 700; color: var(--green); padding: .45rem .35rem; text-align: center !important; font-size: 12pt !important; }
    .row-rule { display: none; }
    .assessment { background: var(--assessment); border: 1px solid var(--line); padding: .75rem .85rem; margin-top: 1rem; line-height: 1.45; overflow-wrap: anywhere; text-align: justify; text-justify: inter-word; }
    .assessment-title { font-weight: 700; color: var(--green); margin-bottom: .35rem; font-size: 12pt; }
    .ratio-label { font-weight: 700; color: var(--green); padding: .65rem .7rem; }
    /* Streamlit columns form the table cells. Remove their built-in gutters and close every cell edge. */
    div[data-testid="stHorizontalBlock"] { --column-gap: 0rem !important; display: flex !important; align-items: stretch !important; gap: 0rem !important; column-gap: 0rem !important; row-gap: 0rem !important; }
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] { box-sizing: border-box; display: flex !important; flex-direction: column !important; align-self: stretch !important; border: 1px solid var(--line) !important; border-radius: 0 !important; min-width: 0; margin: 0 !important; padding: 0 !important; overflow: visible !important; }
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:not(:last-child) { border-right: 0 !important; }
    div[data-testid="stColumn"] > div { min-width: 0; width: 100%; }
    div[data-testid="stColumn"] > div[data-testid="stVerticalBlock"] { flex: 1 1 auto; }
    div[data-testid="stTextArea"] textarea, div[data-testid="stNumberInput"] input, div[data-testid="stSelectbox"] input, div[data-testid="stRadio"] label p, div[data-testid="stRadio"] label span { font-size: 12pt !important; }
    div[data-testid="stRadio"] { box-sizing: border-box; width: 100%; max-width: 100%; padding: .55rem .7rem; overflow-wrap: anywhere; }
    div[data-testid="stRadio"] label { align-items: flex-start !important; gap: .65rem; margin: 0 0 .8rem !important; min-width: 0; }
    div[data-testid="stRadio"] label:last-child { margin-bottom: 0 !important; }
    div[data-testid="stRadio"] label p { min-width: 0; margin: 0 !important; overflow-wrap: anywhere; white-space: normal !important; text-align: justify; text-justify: inter-word; }
    div[data-testid="stRadio"] input[type="radio"] { accent-color: var(--green) !important; }
    .choice-descriptions { margin: .2rem 0 .1rem; color: var(--ink); font-size: 12pt; line-height: 1.45; }
    .choice-description { margin: 0 0 .9rem; overflow-wrap: anywhere; text-align: justify; text-justify: inter-word; }
    .choice-description:last-child { margin-bottom: 0; }
    .choice-description strong { color: var(--green); }
    section[data-testid="stSidebar"], div[data-testid="stSidebar"] { background: #f7f9fa; }
    .dpia-sidebar-title { margin: 0 0 .2rem; color: var(--green); font-size: 1.35rem; line-height: 1.15; }
    .dpia-sidebar-description { margin: 0 0 1rem; color: var(--muted); font-size: .86rem; line-height: 1.4; }
    .dpia-sidebar-nav { display: flex; flex-direction: column; gap: .45rem; }
    section[data-testid="stSidebar"] a.dpia-nav-card,
    div[data-testid="stSidebar"] a.dpia-nav-card {
        box-sizing: border-box;
        display: flex !important;
        align-items: center !important;
        width: 100% !important;
        min-height: 2.75rem;
        padding: .62rem .7rem !important;
        border: 1px solid var(--line) !important;
        border-radius: .35rem !important;
        background: #ffffff !important;
        color: var(--green) !important;
        font-size: .91rem !important;
        font-weight: 650 !important;
        line-height: 1.25 !important;
        text-decoration: none !important;
        overflow-wrap: anywhere !important;
        white-space: normal !important;
        transition: background-color .15s ease, border-color .15s ease, box-shadow .15s ease, color .15s ease;
    }
    section[data-testid="stSidebar"] a.dpia-nav-card:hover,
    div[data-testid="stSidebar"] a.dpia-nav-card:hover {
        background: var(--pale) !important;
        border-color: var(--green) !important;
        color: var(--green) !important;
    }
    section[data-testid="stSidebar"] a.dpia-nav-card:focus-visible,
    div[data-testid="stSidebar"] a.dpia-nav-card:focus-visible {
        outline: 3px solid #8bb8a0;
        outline-offset: 2px;
        background: var(--pale) !important;
        border-color: var(--green) !important;
    }
    body:has(#section-01:target) section[data-testid="stSidebar"] a[href="#section-01"],
    body:has(#section-02:target) section[data-testid="stSidebar"] a[href="#section-02"],
    body:has(#section-03:target) section[data-testid="stSidebar"] a[href="#section-03"],
    body:has(#section-04:target) section[data-testid="stSidebar"] a[href="#section-04"],
    body:has(#section-05:target) section[data-testid="stSidebar"] a[href="#section-05"],
    body:has(#section-06:target) section[data-testid="stSidebar"] a[href="#section-06"],
    body:has(#section-06a:target) section[data-testid="stSidebar"] a[href="#section-06a"],
    body:has(#section-07:target) section[data-testid="stSidebar"] a[href="#section-07"],
    body:has(#section-08:target) section[data-testid="stSidebar"] a[href="#section-08"],
    body:has(#section-09:target) section[data-testid="stSidebar"] a[href="#section-09"],
    body:has(#section-10:target) section[data-testid="stSidebar"] a[href="#section-10"],
    body:has(#section-10a:target) section[data-testid="stSidebar"] a[href="#section-10a"],
    body:has(#section-01:target) div[data-testid="stSidebar"] a[href="#section-01"],
    body:has(#section-02:target) div[data-testid="stSidebar"] a[href="#section-02"],
    body:has(#section-03:target) div[data-testid="stSidebar"] a[href="#section-03"],
    body:has(#section-04:target) div[data-testid="stSidebar"] a[href="#section-04"],
    body:has(#section-05:target) div[data-testid="stSidebar"] a[href="#section-05"],
    body:has(#section-06:target) div[data-testid="stSidebar"] a[href="#section-06"],
    body:has(#section-06a:target) div[data-testid="stSidebar"] a[href="#section-06a"],
    body:has(#section-07:target) div[data-testid="stSidebar"] a[href="#section-07"],
    body:has(#section-08:target) div[data-testid="stSidebar"] a[href="#section-08"],
    body:has(#section-09:target) div[data-testid="stSidebar"] a[href="#section-09"],
    body:has(#section-10:target) div[data-testid="stSidebar"] a[href="#section-10"],
    body:has(#section-10a:target) div[data-testid="stSidebar"] a[href="#section-10a"] {
        background: var(--pale) !important;
        border-color: var(--green) !important;
        box-shadow: inset .25rem 0 0 var(--green) !important;
    }
    @media (max-width: 900px) {
        .block-container { padding-left: .75rem; padding-right: .75rem; }
        div[data-testid="stHorizontalBlock"] { flex-direction: column !important; align-items: stretch !important; }
        div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] { flex: 1 1 100% !important; width: 100% !important; max-width: 100% !important; border: 1px solid var(--line) !important; border-radius: 0 !important; }
    }

    /* Tight, continuous Schedule 4 table grid and safe wrapping across all rows. */
    section[data-testid="stMain"] [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {
        gap: 0 !important;
        row-gap: 0 !important;
    }
    section[data-testid="stMain"] [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] {
        margin-block: 0 !important;
        padding-block: 0 !important;
        min-width: 0 !important;
    }
    div[data-testid="stHorizontalBlock"] {
        align-items: stretch !important;
        gap: 0 !important;
        margin: 0 !important;
        min-width: 0 !important;
    }
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
        min-width: 0 !important;
        height: auto !important;
        align-self: stretch !important;
        overflow: visible !important;
    }
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div[data-testid="stVerticalBlock"] {
        display: flex !important;
        flex: 1 1 auto !important;
        flex-direction: column !important;
        align-items: stretch !important;
        min-width: 0 !important;
        width: 100% !important;
    }
    div[data-testid="stColumn"] [data-testid="stElementContainer"] {
        min-width: 0 !important;
        max-width: 100% !important;
    }
    .prompt, .prompt p, .assessment, .assessment p, .choice-description {
        box-sizing: border-box !important;
        max-width: 100% !important;
        overflow-wrap: anywhere !important;
        word-break: normal !important;
        white-space: normal !important;
    }
    .prompt { padding: .55rem .75rem !important; }
    .prompt p {
        margin: 0 0 .55rem !important;
        text-align: justify !important;
        text-align-last: left !important;
        text-justify: inter-word;
    }
    .prompt p.short-prompt { text-align: left !important; }
    .prompt p:last-child { margin-bottom: 0 !important; }
    .assessment { margin: 0 !important; border-width: 1px 1px 0 !important; }
    .assessment + div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
        border-top-width: 0 !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.section-title) {
        margin-top: 1.1rem !important;
        border-top: 3px solid var(--green) !important;
    }
    div[data-testid="stHorizontalBlock"]:has(#section-01) { margin-top: 0 !important; }
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
        padding-top: 0 !important;
        transform: translateY(-1.35rem);
    }
    section[data-testid="stSidebar"] .block-container {
        padding-top: 0 !important;
    }
    @media (max-width: 900px) {
        section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
            transform: none;
        }
    }


    /* Streamlit renders each Schedule 4 row in a separate block. Remove only the
       main form's default vertical block gap so table borders meet continuously. */
    main[data-testid="stMain"] [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {
        gap: 0 !important;
        row-gap: 0 !important;
    }
    main[data-testid="stMain"] [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] {
        margin-block: 0 !important;
        padding-block: 0 !important;
        min-width: 0 !important;
    }
    div[data-testid="stHorizontalBlock"] { margin: 0 !important; }
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] > div[data-testid="stVerticalBlock"] {
        min-height: max-content !important;
        height: auto !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.section-title) {
        margin-top: 0 !important;
        border-top: 3px solid var(--green) !important;
    }
    div[data-testid="stHorizontalBlock"]:has(#section-01) { border-top-width: 0 !important; }
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
        transform: translateY(-2.6rem) !important;
    }
    @media (max-width: 900px) {
        section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
            transform: none !important;
        }
    }


    /* Custom HTML inside st.markdown can exceed Streamlit's measured element box.
       Let those content wrappers size to their rendered text so cell borders grow with it. */
    div[data-testid="stElementContainer"]:has(.prompt),
    div[data-testid="stElementContainer"]:has(.assessment),
    div[data-testid="stElementContainer"]:has(.choice-descriptions) {
        height: max-content !important;
        min-height: max-content !important;
        align-self: stretch !important;
        overflow: visible !important;
    }
    div[data-testid="stElementContainer"]:has(.prompt) > div,
    div[data-testid="stElementContainer"]:has(.assessment) > div,
    div[data-testid="stElementContainer"]:has(.choice-descriptions) > div {
        height: max-content !important;
        min-height: max-content !important;
    }


    /* Each table cell is its own Streamlit vertical block; remove its internal
       layout gap so custom prompt content is measured at its full rendered height. */
    div[data-testid="stColumn"] > div[data-testid="stVerticalBlock"] {
        gap: 0 !important;
        row-gap: 0 !important;
    }


    /* Keep prompt text inset horizontally while avoiding a fixed-height wrapper
       clipping the vertical padding at the top and bottom of its table cell. */
    .prompt { padding: 0 .75rem !important; }


    /* Keep one line of internal space in custom prompt/choice cells. Streamlit's
       markdown wrapper omits this custom HTML padding from its measured height. */
    .prompt { padding: .55rem .75rem !important; }
    div[data-testid="stElementContainer"]:has(.prompt),
    div[data-testid="stElementContainer"]:has(.choice-descriptions) {
        padding-bottom: 16px !important;
    }

    /* Final row-boundary fixes: keep custom content within measured Streamlit cells. */
    .prompt { padding: .75rem .75rem .55rem !important; }
    .assessment { border-bottom: 1px solid var(--line) !important; }
    main[data-testid="stMain"] [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > div[data-testid="stElementContainer"]:has(.assessment) {
        padding-bottom: 16px !important;
    }
    .choice-descriptions {
        box-sizing: border-box !important;
        width: 100% !important;
        max-width: 100% !important;
        padding: .35rem .75rem .55rem !important;
        overflow-wrap: anywhere !important;
    }

    /* Keep helper text and option descriptions comfortably inside their response cells. */
    div[data-testid="stColumn"] div[data-testid="stCaptionContainer"],
    div[data-testid="stColumn"] div[data-testid="stAlert"] {
        box-sizing: border-box !important;
        width: auto !important;
        max-width: calc(100% - 1.4rem) !important;
        margin: .3rem .7rem !important;
        padding: .35rem .55rem !important;
        overflow-wrap: anywhere !important;
        white-space: normal !important;
    }
    div[data-testid="stColumn"] div[data-testid="stCaptionContainer"] p,
    div[data-testid="stColumn"] div[data-testid="stAlert"] p {
        margin: 0 !important;
        text-align: left !important;
        overflow-wrap: anywhere !important;
        white-space: normal !important;
    }
    .choice-description {
        text-align-last: left !important;
        padding-inline: .15rem !important;
    }
    div[data-testid="stRadio"] label p {
        text-align-last: left !important;
    }

    /* Fine alignment for assessment response rows and question-cell breathing room. */
    .prompt { padding: 1rem .75rem .55rem !important; }
    div[data-testid="stElementContainer"]:has(.assessment) + div[data-testid="stElementContainer"] div[data-testid="stTextArea"] textarea {
        box-sizing: border-box !important;
        border-top: 0 !important;
        border-radius: 0 !important;
        margin-top: 0 !important;
    }
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
        border-bottom: 1px solid var(--line) !important;
    }
    /* Final table-grid pass: stronger continuous rules and inset response controls. */
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
        border: 2px solid var(--line) !important;
        border-radius: 0 !important;
    }
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:not(:last-child) {
        border-right: 0 !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.section-title) {
        box-sizing: border-box !important;
        border-top: 2px solid var(--green) !important;
        border-left: 2px solid var(--line) !important;
        border-right: 2px solid var(--line) !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.section-title) > div[data-testid="stColumn"] {
        border-top: 0 !important;
        border-bottom: 0 !important;
    }
    .section-title {
        box-sizing: border-box !important;
        width: 100% !important;
    }
    .assessment {
        border: 2px solid var(--line) !important;
        border-bottom-width: 2px !important;
    }
    div[data-testid="stColumn"] div[data-testid="stTextArea"],
    div[data-testid="stColumn"] div[data-testid="stNumberInput"],
    div[data-testid="stColumn"] div[data-testid="stSelectbox"],
    div[data-testid="stColumn"] div[data-testid="stRadio"],
    div[data-testid="stColumn"] div[data-testid="stDataEditor"] {
        box-sizing: border-box !important;
        width: calc(100% - 1rem) !important;
        max-width: calc(100% - 1rem) !important;
        margin: .4rem .5rem !important;
    }
    div[data-testid="stColumn"] div[data-testid="stTextArea"] textarea {
        box-sizing: border-box !important;
        width: 100% !important;
        max-width: 100% !important;
        border-radius: 0 !important;
    }
    .assessment + div[data-testid="stHorizontalBlock"] {
        border-top: 0 !important;
    }
    @media (max-width: 900px) {
        div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
            border: 2px solid var(--line) !important;
        }
    }
    /* Keep the main heading below the fixed Streamlit toolbar. */
    .block-container { padding-top: 2.25rem !important; }
    section[data-testid="stSidebar"] .block-container { padding-top: 2.25rem !important; }
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
        transform: none !important;
        padding-top: 0 !important;
    }
    /* The yellow headings row needs a real full-width bottom rule. */
    div[data-testid="stHorizontalBlock"]:has(.column-head) {
        position: relative !important;
        z-index: 3 !important;
        border-bottom: 2px solid var(--line) !important;
    }
    div[data-testid="stHorizontalBlock"]:has(.column-head) > div[data-testid="stColumn"] {
        border-bottom: 0 !important;
    }
    @media (max-width: 900px) {
        .block-container { padding-top: 1.25rem !important; }
        section[data-testid="stSidebar"] .block-container { padding-top: 1.25rem !important; }
    }
    /* Final layout pass: continuous table grid, readable cell insets and a clear export area. */
    main[data-testid="stMain"] [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {
        gap: 0 !important;
        row-gap: 0 !important;
    }
    main[data-testid="stMain"] [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] {
        margin-block: 0 !important;
        padding-block: 0 !important;
        min-width: 0 !important;
    }
    div[data-testid="stHorizontalBlock"] {
        box-sizing: border-box !important;
        width: 100% !important;
        margin: 0 !important;
        gap: 0 !important;
        row-gap: 0 !important;
    }
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
        min-width: 0 !important;
        overflow: visible !important;
    }
    .column-head {
        box-sizing: border-box !important;
        min-width: 0 !important;
        overflow-wrap: anywhere !important;
    }
    .prompt {
        box-sizing: border-box !important;
        min-width: 0 !important;
        max-width: 100% !important;
        padding: .8rem .75rem .65rem !important;
        overflow-wrap: anywhere !important;
        word-break: normal !important;
    }
    .assessment {
        box-sizing: border-box !important;
        width: 100% !important;
        max-width: 100% !important;
        overflow-wrap: anywhere !important;
    }
    div[data-testid="stColumn"] div[data-testid="stTextArea"],
    div[data-testid="stColumn"] div[data-testid="stNumberInput"],
    div[data-testid="stColumn"] div[data-testid="stSelectbox"],
    div[data-testid="stColumn"] div[data-testid="stRadio"],
    div[data-testid="stColumn"] div[data-testid="stDataEditor"] {
        box-sizing: border-box !important;
        min-width: 0 !important;
        max-width: calc(100% - 1rem) !important;
    }
    div[data-testid="stColumn"] textarea,
    div[data-testid="stColumn"] input {
        box-sizing: border-box !important;
        min-width: 0 !important;
        max-width: 100% !important;
    }
    .export-panel {
        box-sizing: border-box;
        width: 100%;
        margin: 2rem 0 .75rem;
        padding: 1rem 1.15rem;
        border: 2px solid var(--line);
        border-top: 4px solid var(--green);
        background: #f7f9fa;
        color: var(--ink);
        line-height: 1.5;
        text-align: left;
    }
    .export-panel p { margin: .3rem 0 0; }
    @media (min-width: 901px) {
        section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
            transform: translateY(-2rem) !important;
        }
    }
    @media (max-width: 900px) {
        section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
            transform: none !important;
        }
    }
        </style>
    """,
    unsafe_allow_html=True,
)


EXPORT_SECTIONS = []
CURRENT_EXPORT_SECTION = None


def record_export(item: dict) -> None:
    if CURRENT_EXPORT_SECTION is not None:
        CURRENT_EXPORT_SECTION["rows"].append(item)


def table_header(anchor: str, number: str, heading: str) -> None:
    global CURRENT_EXPORT_SECTION
    section_number, section_heading = st.columns([0.07, 0.93], gap=None, border=True)
    with section_number:
        st.markdown(f'<div id="{anchor}" class="section-title"><span>{number}</span></div>', unsafe_allow_html=True)
    with section_heading:
        st.markdown(f'<div class="section-title"><span>{heading}</span></div>', unsafe_allow_html=True)
    left, middle, right = st.columns([0.07, 0.43, 0.50], gap=None, border=True)
    for column, label in zip((left, middle, right), ("S/N", "WHAT TO NOTE", "MATERIAL INFORMATION")):
        with column:
            st.markdown(f'<div class="column-head"><span>{label}</span></div>', unsafe_allow_html=True)
    CURRENT_EXPORT_SECTION = {"number": number, "heading": heading, "rows": []}
    EXPORT_SECTIONS.append(CURRENT_EXPORT_SECTION)


def prompt_markup(prompt: str) -> str:
    """Render source paragraphs separately so justified text keeps natural spacing."""
    paragraphs = re.split(r"<br\s*/?>\s*<br\s*/?>", prompt, flags=re.IGNORECASE)
    rendered = []
    for paragraph in paragraphs:
        plain_text = re.sub(r"<[^>]+>", "", paragraph)
        paragraph_class = ' class="short-prompt"' if len(plain_text.strip()) <= 120 else ""
        rendered.append(f"<p{paragraph_class}>{paragraph}</p>")
    return f'<div class="prompt">{"".join(rendered)}</div>'


def text_row(number: str, prompt: str, label: str, *, height: int = 110) -> None:
    left, middle, right = st.columns([0.07, 0.43, 0.50], gap=None, border=True)
    with left:
        st.markdown(f'<div class="sn"><span>{number}</span></div>', unsafe_allow_html=True)
    with middle:
        st.markdown(prompt_markup(prompt), unsafe_allow_html=True)
    with right:
        st.text_area(label, height=height, label_visibility="collapsed", key=label)
    record_export({"kind": "text", "number": number, "prompt": prompt, "key": label})


def data_editor_row(number: str, prompt: str, key: str, columns: list[str]) -> None:
    left, middle, right = st.columns([0.07, 0.43, 0.50], gap=None, border=True)
    with left:
        st.markdown(f'<div class="sn"><span>{number}</span></div>', unsafe_allow_html=True)
    with middle:
        st.markdown(prompt_markup(prompt), unsafe_allow_html=True)
    with right:
        st.data_editor(
            [{column: "" for column in columns}],
            num_rows="dynamic",
            hide_index=True,
            use_container_width=True,
            key=key,
        )
    record_export({"kind": "data_editor", "number": number, "prompt": prompt, "key": key, "columns": columns})


def choice_row(
    number: str,
    prompt: str,
    label: str,
    options: list[str],
    *,
    horizontal: bool = True,
    option_labels: list[str] | None = None,
) -> str | None:
    left, middle, right = st.columns([0.07, 0.43, 0.50], gap=None, border=True)
    with left:
        st.markdown(f'<div class="sn"><span>{number}</span></div>', unsafe_allow_html=True)
    with middle:
        st.markdown(prompt_markup(prompt), unsafe_allow_html=True)
    with right:
        if option_labels is None:
            value = st.radio(label, options, index=None, horizontal=horizontal, label_visibility="collapsed", key=label)
        else:
            if len(option_labels) != len(options):
                raise ValueError("option_labels must match options")
            visible_labels = dict(zip(options, option_labels))
            value = st.radio(
                label,
                options,
                index=None,
                horizontal=horizontal,
                format_func=lambda option: visible_labels[option],
                label_visibility="collapsed",
                key=label,
            )
            descriptions = []
            for option, option_label in zip(options, option_labels):
                description = option.removeprefix(option_label).lstrip()
                descriptions.append(
                    f'<div class="choice-description" role="listitem"><strong>{escape(option_label)}</strong>{escape(description)}</div>'
                )
            st.markdown(
                f'<div class="choice-descriptions" role="list" aria-label="{escape(label)} descriptions">{"".join(descriptions)}</div>',
                unsafe_allow_html=True,
            )
    record_export({"kind": "choice", "number": number, "prompt": prompt, "key": label, "options": options})
    return value


def choice_with_details_row(
    number: str,
    prompt: str,
    label: str,
    details_label: str,
    *,
    height: int = 100,
) -> str | None:
    left, middle, right = st.columns([0.07, 0.43, 0.50], gap=None, border=True)
    with left:
        st.markdown(f'<div class="sn"><span>{number}</span></div>', unsafe_allow_html=True)
    with middle:
        st.markdown(prompt_markup(prompt), unsafe_allow_html=True)
    with right:
        value = st.radio(label, ["Yes", "No", "Unknown"], index=None, horizontal=True, label_visibility="collapsed", key=label)
        st.text_area(details_label, height=height, label_visibility="collapsed", key=details_label)
    record_export({"kind": "choice_details", "number": number, "prompt": prompt, "key": label, "details_key": details_label})
    return value


def status_row(prompt: str, message: str, *, information: bool = False) -> None:
    left, middle, right = st.columns([0.07, 0.43, 0.50], gap=None, border=True)
    with left:
        st.markdown('<div class="sn"><span></span></div>', unsafe_allow_html=True)
    with middle:
        st.markdown(prompt_markup(prompt), unsafe_allow_html=True)
    with right:
        if information:
            st.info(message)
        else:
            st.caption(message)
    record_export({"kind": "status", "number": "", "prompt": prompt, "message": message})


def assessment_block(instruction: str, key: str) -> None:
    st.markdown(f'<div class="assessment"><div class="assessment-title">ASSESSMENT</div>{instruction}</div>', unsafe_allow_html=True)
    left, middle, right = st.columns([0.07, 0.43, 0.50], gap=None, border=True)
    with right:
        st.text_area("Assessment narrative", height=130, label_visibility="collapsed", key=f"{key}.assessment")
    ratio_left, ratio_middle, ratio_right = st.columns([0.07, 0.43, 0.50], gap=None, border=True)
    with ratio_middle:
        st.markdown('<div class="ratio-label">RATIO (If applicable)</div>', unsafe_allow_html=True)
    with ratio_right:
        st.selectbox("Ratio", ["", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10"], index=0, label_visibility="collapsed", key=f"{key}.ratio")
    record_export({"kind": "assessment", "instruction": instruction, "key": key})


def status_details_row(prompt: str, message: str, label: str, *, height: int = 90) -> None:
    left, middle, right = st.columns([0.07, 0.43, 0.50], gap=None, border=True)
    with left:
        st.markdown('<div class="sn"><span></span></div>', unsafe_allow_html=True)
    with middle:
        st.markdown(prompt_markup(prompt), unsafe_allow_html=True)
    with right:
        st.info(message)
        st.text_area("Not applicable rationale", height=height, label_visibility="collapsed", key=label)
    record_export({"kind": "status_details", "number": "", "prompt": prompt, "message": message, "key": label})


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
            <a class="dpia-nav-card" href="#section-07">07 · Potential Disparate Outcomes</a>
            <a class="dpia-nav-card" href="#section-08">08 · Cross-Border Data Transfer</a>
            <a class="dpia-nav-card" href="#section-09">09 · General Evaluation</a>
            <a class="dpia-nav-card" href="#section-10">10 · Risk Mitigation</a>
            <a class="dpia-nav-card" href="#section-10a">Final Assessment and Review</a>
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
    status_details_row(
        "If data is transferred, what legal justification exists (e.g. contractual safeguard)?",
        "Not applicable because 02.06 is No.",
        "Transfer legal justification rationale",
        height=90,
    )
else:
    status_row(
        "If data is transferred, what legal justification exists (e.g. contractual safeguard)?",
        "Select Yes, No, or Unknown above to determine whether this response applies.",
    )

text_row("", "Considering the processing method and data types, what are the potential risks to data subjects (e.g. unauthorised access, discrimination)?", "Potential risks", height=130)
text_row("", "What specific types of data will be processed (e.g., names, email addresses, financial data)?", "Specific data types")

left, middle, right = st.columns([0.07, 0.43, 0.50], gap=None, border=True)
with middle:
    st.markdown('<div class="prompt">How many people will be affected by this data processing (estimated number)?</div>', unsafe_allow_html=True)
with right:
    st.number_input("Estimated affected people", min_value=0, step=1, value=None, label_visibility="collapsed", key="Estimated affected people")
record_export({"kind": "number", "number": "", "prompt": "How many people will be affected by this data processing (estimated number)?", "key": "Estimated affected people"})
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
    option_labels=["REMOTE", "POSSIBLE", "PROBABLE"],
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
        "GRAVE OR EXTREME OR ENORMOUS - because the data processing involves sensitive personal data, ultimate or decisive credentials. The processing may create an avenue through which the data subject may lose her life, all or substantial part of her livelihood. Mark here if this is your choice:",
    ],
    option_labels=["MARGINAL OR LOW", "SIGNIFICANT OR MODERATE", "GRAVE OR EXTREME OR ENORMOUS"],
    horizontal=False,
)
text_row("", "Give succinct and cogent reasons for your choice:", "Severity of harm reasons", height=130)

table_header("section-07", "07", "POTENTIAL DISPARATE OUTCOMES:")
text_row(
    "",
    "Consider how data processing might intersect with other rights, particularly the right to human dignity. How can you mitigate risks to these rights?<br><br>For example, a survey of disadvantaged group for a good cause (e.g. free healthcare) could still lead to further stigmatisation if the data is handled by people with little sympathy or data security is not adequate.<br><br>Cameras used for security can also limit people’s privacy, for example, the use of CCTV. These are deployed for security; however, this may infringe on the right to privacy or inhibit freedom of expression.",
    "Potential disparate outcomes response",
    height=280,
)
assessment_block(
    "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. E.g. if lack of material information on the intersection of the processing with other fundamental rights and freedoms that are closely associated with the processing should make the processing score low in this particular metric on the scale of 1 to 10.",
    "section-07",
)

table_header("section-08", "08", "CROSS-BORDER DATA TRANSFER")
section_08_transfer = choice_row(
    "",
    "Will Data Be Transferred Outside Nigeria?",
    "Transfer outside Nigeria",
    ["Yes", "No", "Unknown"],
)

section_08_followups = [
    (
        "text",
        "If yes, specify the countries where the data may be transferred.",
        "Transfer countries",
        110,
    ),
    (
        "text",
        "Indicate the legal justification for transferring data under Sections 41-42 of the NDP Act (e.g. consent, adequacy decisions by the NDPC).",
        "Cross-border legal justification",
        130,
    ),
    (
        "text",
        "If transferring to a country in respect of which the Commission has not made an adequacy decision.",
        "Country without adequacy decision",
        110,
    ),
    (
        "text",
        "Briefly describe the legal and technical safeguards in place to protect human rights in those countries, considering relevant international instruments like the United Nations Universal Declaration of Human Rights and relevant international covenants.",
        "Legal and technical safeguards",
        150,
    ),
    (
        "choice",
        "Mention if non-citizens have the same data protection rights as citizens in those countries.",
        "Non-citizen data protection rights",
        "Non-citizen rights explanation or source",
    ),
    (
        "choice",
        "Indicate if there are documented instances of systemic discrimination against vulnerable groups.",
        "Systemic discrimination",
        "Systemic discrimination evidence note",
    ),
    (
        "text",
        "<strong>Additional Applicable Laws</strong><br><br>List any other relevant data protection laws or regulations that apply to the transfer, such as the ECOWAS Supplementary Act, African Union Convention, or the GDPR (if applicable).",
        "Additional applicable laws",
        150,
    ),
    (
        "text",
        "<strong>Data Subject Grievance Redress</strong><br><br>Describe the specific mechanisms for data subjects to address any grievances related to data transfer (e.g. complaints, procedures).",
        "Data subject grievance redress",
        140,
    ),
    (
        "text",
        "<strong>Data Sovereignty Considerations</strong><br><br>Explain the effectiveness of data sovereignty principles (keeping data within Nigeria) in this specific case. Consider if the data processing is for public service or inherently governmental function.",
        "Data sovereignty considerations",
        160,
    ),
    (
        "text",
        "State if (i) The processing may adversely impact national norms/initiatives on: Unity, Faith, Peace and Progress (ii) Loss of access to sovereign or public data for public good may undermine performance of government functions that are data driven. E.g. for security, economic and democratic development (iii) Data subjects may not be able to obtain immediate and effective remedy for violation of their data subjects rights in jurisdictions where their data may be processed.",
        "National norms and public data impacts",
        220,
    ),
    (
        "text",
        "For guidance on public good and national norms see Fundamental Objectives and Directive Principles of State Policy, Chapter II of the Constitution of the Federal Republic of Nigeria, 1999.",
        "Public good and national norms guidance response",
        130,
    ),
    (
        "text",
        "<strong>Data Security Risks</strong><br><br>Assess any potential risks of data breaches in the transfer jurisdictions, considering actions by state or non-state actors.",
        "Cross-border data security risks",
        140,
    ),
]

if section_08_transfer in {"Yes", "Unknown"}:
    for kind, prompt, label, detail in section_08_followups:
        if kind == "choice":
            choice_with_details_row("", prompt, label, str(detail), height=100)
        else:
            text_row("", prompt, label, height=int(detail))
elif section_08_transfer == "No":
    for _, prompt, _, _ in section_08_followups:
        status_row(prompt, "Not applicable because no transfer outside Nigeria is indicated.", information=True)
    text_row("", "Not applicable rationale", "Section 08 not applicable rationale", height=120)
else:
    for _, prompt, _, _ in section_08_followups:
        status_row(prompt, "Select Yes, No, or Unknown above to determine the response state.")

assessment_block(
    "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. E.g. lack of material information on the enjoyment of fundamental freedoms in line with international bill of rights should make the processing score low in this particular metric on the scale of 1 to 10.",
    "section-08",
)

table_header(
    "section-09",
    "09",
    "GENERAL EVALUATION OF THE INTERPLAY OF DATA PROCESSING, PRINCIPLES OF DATA PROTECTION AND DATA SUBJECTS’ RIGHTS",
)
text_row(
    "",
    "Itemise the principles of data protection and data subjects’ rights.<br><br>State succinctly the operation of each of the principles and rights in the data processing under assessment.<br><br>E.g. The need for Lawfulness, Fairness and Transparency in data processing: There is a clear legal ground identified in the processing, the data subjects are not prejudiced and the material information relating to processing are given before, during and after processing to data subjects. Where a procedure of data processing does not mandate the giving of information to data subjects for overriding security reasons or in other circumstances where lawful derogation is permitted, the processing is still subject to statutory guidance or review by NDPC or to judicial proceedings.",
    "Principles and rights evaluation",
    height=330,
)
choice_with_details_row(
    "",
    "It is important to state whether or not the data controller or data processor is accountable to NDPC by way of registration and by filing annual NDP Act Compliance Audit Returns.",
    "NDPC accountability",
    "NDPC accountability explanation",
    height=120,
)
assessment_block(
    "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required, e.g. lack of material information on how EACH of the principles and rights operates within the context of the processing should make the processing score low in this particular metric on the scale of 1 to 10.",
    "section-09",
)

table_header("section-10", "10", "RECOMMENDATIONS FOR MITIGATION OF IDENTIFIED RISKS")
data_editor_row(
    "",
    "<strong>Risks</strong><br><br>List all the potential problems identified during the DPIA related to data privacy (e.g. data breaches, unauthorised access.",
    "Identified risks",
    ["Risk"],
)
data_editor_row(
    "",
    "<strong>Mitigating Risks (Minimum Necessary)</strong><br><br>For each risk, explain the simplest and most effective technical and organisational method you will take to reduce the risk (e.g. strong passwords, access controls)",
    "Minimum-necessary mitigations",
    ["Risk", "Technical or organisational measure"],
)
text_row(
    "",
    "<strong>Insurance and Liability</strong><br><br>While insurance might help with some issues, it does not replace your responsibility for protecting data.",
    "Insurance and liability response",
    height=130,
)
text_row(
    "",
    "<strong>Commitment to Fixing Problems</strong><br><br>If the measures in point 2, do not completely eliminate the risk, explain how you will address any problems that can still occur (e.g., containment measures, indemnity notifying affected individuals).",
    "Commitment to fixing remaining problems",
    height=170,
)
text_row(
    "",
    "<strong>Sandboxes (Optional)</strong><br><br>Evaluate if using a “sandbox” (a simulated environment) to test the data processing activity before full implementation would be beneficial.",
    "Sandbox evaluation",
    height=150,
)
assessment_block(
    "State in the column below whether or not the information available in all the steps above is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required, e.g. if lack of material information on purpose limitation should make the processing score low in this particular metric on the scale of 1 to 10.",
    "section-10",
)

table_header("section-10a", "", "FINAL ASSESSMENT AND REVIEW")
choice_row(
    "",
    "FINAL ASSESSMENT: Select the facts that best align with your assessment",
    "Final assessment",
    [
        "GO AHEAD: Data Processing may be carried out because the risk is remote and the recommendations are adequate in addressing the risks in the unlikely event of their occurrence. This assessment particularly takes into account the concrete evidence of necessity and proportionality of the processing, the high degree of enjoyment of data subject rights, data subjects may reasonably expect that their personal data may be processed under the lawful basis recognised by the NDP Act. Mark here if this is your choice:",
        "MODIFY DATA PROCESSING: Data Processing may be carried out subject to fundamental modifications as recommended in the DPIA. This assessment particularly takes into account the concrete evidence of necessity and proportionality of the processing and the high degree of enjoyment of data subject rights. Any derogation falls within the scope permitted under the 1999 Constitution of the Federal Republic of Nigeria or there are no derogations because the data subjects may reasonably expect that their personal data may be processed under the lawful basis recognised by the NDP Act. Mark here if this is your choice:",
        "STOP DATA PROCESSING: Data Processing should be stopped on the ground that the general nature of the processing appears to be unnecessary and disproportionate. The derogations may fall outside the scope permitted under 1999 Constitution of the Federal Republic of Nigeria. This assessment also takes into consideration other less intrusive methods of data processing, inherent risks and disparate outcomes of the processing. Mark here if this is your choice:",
    ],
    option_labels=["GO AHEAD", "MODIFY DATA PROCESSING", "STOP DATA PROCESSING"],
    horizontal=False,
)
choice_row(
    "",
    "FREQUENCY OF REVIEW: State how frequently the DPIA should be reviewed and give succinct and cogent reasons for your choice.",
    "Frequency of review",
    [
        "Monthly",
        "Bi-Monthly",
        "Quarterly",
        "2 Times in a Year",
        "Annually",
        "Once in 2 Years",
        "Once in the lifecycle of the Data Processing",
    ],
    horizontal=False,
)
text_row(
    "",
    "GIVE COGENT AND SUCCINCT REASONS FOR YOUR CHOICE",
    "Review frequency reasons",
    height=130,
)


st.markdown(
    """
    <div class="export-panel">
      <strong>Generate Schedule 4 report</strong>
      <p>Download a training draft as a Word document and PDF. Report generation uses the responses in this session only.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

def _report_signature(sections, state):
    keys = set()
    for part in sections:
        for item in part.get("rows", []):
            if item.get("kind") == "assessment":
                keys.update((item["key"] + ".assessment", item["key"] + ".ratio"))
            else:
                for field in ("key", "details_key"):
                    if item.get(field):
                        keys.add(item[field])
    return repr(sorted((key, state.get(key)) for key in keys))

_report_signature_now = _report_signature(EXPORT_SECTIONS, st.session_state)
if st.session_state.get("_generated_report_signature") != _report_signature_now:
    st.session_state.pop("_generated_docx", None)
    st.session_state.pop("_generated_pdf", None)
    st.session_state["_generated_report_signature"] = _report_signature_now

if st.button("Generate Schedule 4 report", type="primary", key="_generate_schedule4_report"):
    export_state = dict(st.session_state)
    st.session_state["_generated_docx"] = generate_docx(EXPORT_SECTIONS, export_state)
    st.session_state["_generated_pdf"] = generate_pdf(EXPORT_SECTIONS, export_state)
    st.session_state["_generated_report_signature"] = _report_signature(EXPORT_SECTIONS, st.session_state)

if st.session_state.get("_generated_docx") and st.session_state.get("_generated_pdf"):
    docx_col, pdf_col = st.columns(2)
    with docx_col:
        st.download_button(
            "Download Word document",
            data=st.session_state["_generated_docx"],
            file_name="DPIA_Schedule4_Training_Draft.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            key="_download_schedule4_docx",
        )
    with pdf_col:
        st.download_button(
            "Download PDF",
            data=st.session_state["_generated_pdf"],
            file_name="DPIA_Schedule4_Training_Draft.pdf",
            mime="application/pdf",
            key="_download_schedule4_pdf",
        )
