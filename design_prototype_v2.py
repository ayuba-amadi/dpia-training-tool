"""DPIA Training Tool — Schedule 4 continuous-layout pilot.

Run with:
    streamlit run design_prototype_v2.py

This is a visual training prototype for Schedule 4 Sections 01 through 10A. It does
not save, score, file, approve, or provide legal advice.
"""
from __future__ import annotations

from copy import deepcopy
from html import escape
from io import BytesIO
from pathlib import Path
import json
import re
from typing import Any
from urllib.parse import quote

import streamlit as st
from docx import Document
from docx.enum.table import WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Mm, Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.table import Table as DocxTable
from docx.text.paragraph import Paragraph as DocxParagraph
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

from case_studies import (
    SECTOR_TEMPLATES,
    SETUP_OPTIONS,
    FIELD_CATALOG,
    decode_config,
    encode_config,
    generate_case_study,
)


st.set_page_config(
    page_title="Data Privacy Impact Assessment",
    page_icon="▦",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown(
    """
    <style>
    :root { --ink: #000000; --muted: #404040; --line: #000000; --green: #e2efda; --pale: #fff2cc; --assessment: #fff2cc; }
    .stApp { background: #ffffff; color: var(--ink); }
    .block-container { max-width: 1500px; padding-top: 1.15rem; padding-bottom: 4rem; }
    section[data-testid="stSidebar"] .block-container { padding-top: 1.15rem !important; }
    h1, h2, h3 { color: #000; letter-spacing: -0.02em; }
    .page-title { box-sizing: border-box; width: 100%; margin: 0 auto .35rem !important; color: #5b3f8c; font-size: 2rem !important; line-height: 1.2; text-align: center !important; }
    .intro-line { color: var(--muted); font-size: 12pt; line-height: 1.4; margin: 0 0 1.7rem; text-align: center; }
    .case-study-marker { display: none; }
    .case-study-shell { width: min(210mm, calc(100% - 2rem)); margin: 1.5rem auto 3rem; }
    .case-study-toolbar { width: min(210mm, calc(100% - 2rem)); margin: 1rem auto .75rem; text-align: center; }
    .case-study-page {
        box-sizing: border-box; width: 100%; min-height: 297mm; padding: 20mm;
        margin: 0 auto; background: #fff; color: #171717; border: 1px solid #d1d5db;
        box-shadow: 0 8px 28px rgba(15, 23, 42, .12);
        font-family: Arial, sans-serif; font-size: 12pt; line-height: 1.5;
    }
    .case-study-page, .case-study-page * { box-sizing: border-box; }
    .case-study-page p, .case-study-page li, .case-study-page td, .case-study-page th {
        font-size: 12pt; line-height: 1.5;
    }
    .case-study-kicker { color: #5b3f8c; font-size: 10pt; font-weight: 700; letter-spacing: .08em; text-align: center; text-transform: uppercase; margin: 0 0 .35rem; }
    .case-study-title { margin: .15rem auto .35rem !important; text-align: center !important; color: #5b3f8c !important; line-height: 1.25 !important; font-size: 18pt !important; }
    .case-study-copy { color: var(--muted); line-height: 1.5; text-align: center; margin: 0 auto 1.3rem; }
    .case-study-overview { text-align: left; margin: .35rem 0 1rem; }
    .case-study-page h2 { margin: 1.4rem 0 .65rem; color: #174c3b; font-size: 14pt; line-height: 1.35; text-align: center; }
    .case-study-page h3 { margin: 1rem 0 .25rem; color: #202020; font-size: 12pt; line-height: 1.5; text-align: left; }
    .case-study-page h4 { margin: .65rem 0 .15rem; color: #174c3b; font-size: 12pt; line-height: 1.5; text-align: left; }
    .case-study-page p { margin: 0 0 .55rem; text-align: left; overflow-wrap: anywhere; }
    .case-study-summary { width: 100%; border-collapse: collapse; margin: .5rem 0 1rem; }
    .case-study-summary th, .case-study-summary td { padding: .42rem .5rem; border: 1px solid #777; text-align: left; vertical-align: top; overflow-wrap: anywhere; }
    .case-study-summary th { width: 34%; background: #f1f5f3; font-weight: 700; }
    .case-study-field { margin: 0 0 .8rem; }
    .case-study-answer { white-space: pre-wrap; margin: .2rem 0 .45rem; padding: .45rem .6rem; background: #f7faf8; border-left: 3px solid #006b4f; overflow-wrap: anywhere; }
    .case-study-page .case-study-note { color: #4b5563; font-style: italic; }
    .case-study-copy-button { border: 1px solid #5b3f8c; border-radius: .45rem; padding: .65rem 1.1rem; background: #5b3f8c; color: #fff; font-weight: 700; font-size: 11pt; cursor: pointer; }
    .case-study-copy-button:hover, .case-study-copy-button:focus-visible { background: #432c69; outline: 3px solid #c4b5d8; outline-offset: 2px; }
    .case-study-copy-status { display: inline-block; margin-left: .65rem; color: #174c3b; font-size: 10pt; }
    @media (max-width: 760px) {
        .case-study-shell, .case-study-toolbar { width: calc(100% - 1rem); }
        .case-study-page { min-height: 100vh; padding: 1.25rem; box-shadow: 0 4px 14px rgba(15, 23, 42, .1); }
        .case-study-summary th { width: 40%; }
    }
    @media print {
        .case-study-shell { width: 210mm; margin: 0; }
        .case-study-page { border: 0; box-shadow: none; }
        .case-study-toolbar { display: none; }
    }
    div[data-testid="stDialog"] h2, div[role="dialog"] h2 { text-align: center !important; color: #5b3f8c !important; }
    div[data-testid="stDialog"] { align-items: center !important; }
    /* Streamlit's dialog overlay contains a full-width wrapper around the dialog.
       Constrain and center that wrapper as well as the dialog surface. */
    div[data-testid="stDialog"] > div {
        box-sizing: border-box !important;
        width: min(820px, calc(100vw - 2rem)) !important;
        max-width: calc(100vw - 2rem) !important;
        margin: auto !important;
    }
    div[data-testid="stDialog"] section[role="dialog"] {
        box-sizing: border-box !important;
        width: 100% !important;
        max-width: 100% !important;
        max-height: 88vh !important;
        overflow-y: auto !important;
    }
    div[data-testid="stDialog"] section[role="dialog"] h2,
    div[data-testid="stDialog"] section[role="dialog"] h2 > span,
    div[data-testid="stDialog"] section[role="dialog"] h2 > span > div,
    div[data-testid="stDialog"] section[role="dialog"] h2 > span > div p {
        display: block !important;
        width: 100% !important;
        text-align: center !important;
    }
    div[data-testid="stDialog"] [data-testid="stVerticalBlockBorderWrapper"] { border: 1px solid #c4b5d8 !important; border-radius: .7rem !important; background: linear-gradient(145deg, #ffffff, #f7f2fb) !important; box-shadow: 0 4px 14px rgba(91,63,140,.12) !important; }
    div[data-testid="stDialog"] [data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] { border: 0 !important; padding: .35rem !important; }
    div[data-testid="stDialog"] button[kind="primary"], div[role="dialog"] button[kind="primary"] { background: #006b4f !important; border-color: #006b4f !important; }
    div[data-testid="stDialog"] [data-testid="stHorizontalBlock"] button { min-height: 3rem !important; white-space: normal !important; border: 2px solid #5b3f8c !important; border-radius: .55rem !important; color: #42245f !important; font-weight: 750 !important; transition: transform .15s ease, box-shadow .15s ease, background-color .15s ease; }
    div[data-testid="stDialog"] [data-testid="stHorizontalBlock"] button:hover { transform: translateY(-2px); box-shadow: 0 5px 14px rgba(91,63,140,.2); background: #f4effa !important; }
    div[data-testid="stDialog"] [data-testid="stHorizontalBlock"] button[kind="primary"] { background: #5b3f8c !important; color: #fff !important; }
    .case-study-link { display: inline-block; margin: .5rem 0 1rem; padding: .6rem .9rem; border: 1px solid #5b3f8c; border-radius: .35rem; color: #4b2f73 !important; background: #f4effa; font-weight: 700; text-decoration: none !important; }
    .case-study-link:hover, .case-study-link:focus-visible { background: #e9def5; color: #2f2340 !important; }
    .case-study-answer-label { margin: .8rem 0 .2rem; font-weight: 700; }
    @media (max-width: 900px) { .case-study-shell { max-width: 100%; } }
    .section-table { margin-top: 2rem; }
    html, body, [data-testid="stAppViewContainer"] { scroll-padding-top: 4.5rem; }
    #section-01, #section-02, #section-03, #section-04, #section-05, #section-06, #section-06a, #section-07, #section-08, #section-09, #section-10, #section-10a { scroll-margin-top: 4.5rem; }
    .section-title { box-sizing: border-box; width: 100%; min-height: 2.8rem; display: flex; align-items: center; justify-content: center !important; background: var(--green); color: #000; font-weight: 700; font-size: 14pt !important; line-height: 1.25; padding: .65rem .8rem; text-align: center !important; overflow-wrap: anywhere; }
    .section-title span, .column-head span, .sn span { display: block; width: 100%; text-align: center !important; }
    .column-head { box-sizing: border-box; width: 100%; background: var(--pale); color: #000; font-weight: 700; font-size: 12pt !important; min-height: 2.45rem; padding: .62rem .8rem; display: flex; align-items: center; justify-content: center !important; text-align: center !important; }
    .column-head p, .section-title p { margin: 0; }
    .prompt, .assessment, .ratio-label, .stMarkdown, .stCaption { font-size: 12pt; }
    .prompt { box-sizing: border-box; width: 100%; padding: .45rem .7rem; line-height: 1.45; color: var(--ink); overflow-wrap: anywhere; word-break: normal; white-space: normal; text-align: justify; text-justify: inter-word; }
    .sn { box-sizing: border-box; width: 100%; min-height: 3rem; display: flex; align-items: center; justify-content: center !important; font-weight: 700; color: var(--green); padding: .45rem .35rem; text-align: center !important; font-size: 12pt !important; }
    .row-rule { display: none; }
    .assessment { box-sizing: border-box; width: 100%; background: var(--assessment); border: 1px solid var(--line); padding: .75rem .85rem; margin-top: 1rem; line-height: 1.45; overflow-wrap: anywhere; text-align: justify; text-justify: inter-word; }
    .assessment-title { font-weight: 700; color: #000; margin-bottom: .35rem; font-size: 12pt; text-align: center; }
    .ratio-label { font-weight: 700; color: #000; padding: .65rem .7rem; }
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
    .dpia-sidebar-title { margin: 0 0 .2rem; color: #5b3f8c; font-size: 1.35rem; line-height: 1.15; text-align: center; }
    .dpia-sidebar-description { margin: 0 auto 1rem; color: var(--muted); font-size: .86rem; line-height: 1.4; text-align: center; }
    .dpia-sidebar-nav { display: flex; flex-direction: column; gap: .45rem; align-items: stretch; text-align: center; }
    section[data-testid="stSidebar"] a.dpia-nav-card,
    div[data-testid="stSidebar"] a.dpia-nav-card {
        box-sizing: border-box;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        align-self: stretch !important;
        width: 100% !important;
        min-height: 2.75rem;
        padding: .62rem .7rem !important;
        border: 1px solid #d6cce5 !important;
        border-radius: .35rem !important;
        background: #ffffff !important;
        color: #2f2340 !important;
        font-size: .91rem !important;
        font-weight: 650 !important;
        line-height: 1.25 !important;
        text-align: center !important;
        cursor: pointer;
        text-decoration: none !important;
        overflow-wrap: anywhere !important;
        word-break: normal !important;
        hyphens: auto;
        white-space: normal !important;
        transition: background-color .15s ease, border-color .15s ease, box-shadow .15s ease, color .15s ease;
    }
    section[data-testid="stSidebar"] a.dpia-nav-card:hover,
    div[data-testid="stSidebar"] a.dpia-nav-card:hover {
        background: #f4effa !important;
        border-color: #5b3f8c !important;
        color: #4b2f73 !important;
    }
    section[data-testid="stSidebar"] a.dpia-nav-card:focus-visible,
    div[data-testid="stSidebar"] a.dpia-nav-card:focus-visible {
        outline: 3px solid #a88bc8;
        outline-offset: 2px;
        background: #f4effa !important;
        border-color: #5b3f8c !important;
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
        background: #f4effa !important;
        border-color: #5b3f8c !important;
        color: #4b2f73 !important;
        box-shadow: inset .25rem 0 0 #5b3f8c !important;
    }
    @media (prefers-reduced-motion: reduce) {
        section[data-testid="stSidebar"] a.dpia-nav-card,
        div[data-testid="stSidebar"] a.dpia-nav-card { transition: none; }
    }
    @media (max-width: 900px) {
        .block-container { padding-left: .75rem; padding-right: .75rem; }
        div[data-testid="stHorizontalBlock"] { flex-direction: row !important; align-items: stretch !important; }
        div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] { min-width: 0 !important; border: 1px solid var(--line) !important; border-radius: 0 !important; }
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

    /* Masthead/sidebar alignment and production grid overrides. */
    main[data-testid="stMain"] [data-testid="stMainBlockContainer"] {
        padding-top: 4.75rem !important;
    }
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
        box-sizing: border-box !important;
        padding-top: .5rem !important;
        transform: none !important;
    }
    section[data-testid="stSidebar"] .block-container {
        padding-top: 0 !important;
    }
    main[data-testid="stMain"] div[data-testid="stHorizontalBlock"] {
        box-sizing: border-box !important;
        width: 100% !important;
        max-width: 100% !important;
        margin-top: 0 !important;
        overflow: visible !important;
    }
    main[data-testid="stMain"] div[data-testid="stHorizontalBlock"]:has(.section-title) {
        margin-top: 1.1rem !important;
        border-top: 3px solid #000 !important;
    }
    main[data-testid="stMain"] div[data-testid="stHorizontalBlock"]:has(#section-01) {
        margin-top: 0 !important;
    }
    main[data-testid="stMain"] div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
        box-sizing: border-box !important;
        min-width: 0 !important;
        border: 1px solid #000 !important;
        border-radius: 0 !important;
        overflow: visible !important;
    }
    main[data-testid="stMain"] div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:not(:last-child) {
        border-right-width: 0 !important;
    }
    main[data-testid="stMain"] div[data-testid="stHorizontalBlock"]:has(.column-head) > div[data-testid="stColumn"] {
        border-bottom: 2px solid #000 !important;
    }
    main[data-testid="stMain"] div[data-testid="stHorizontalBlock"]:has(.section-title) > div[data-testid="stColumn"] {
        border: 1px solid #000 !important;
    }
    main[data-testid="stMain"] div[data-testid="stHorizontalBlock"]:has(.section-title) > div[data-testid="stColumn"]:not(:last-child) {
        border-right-width: 0 !important;
    }
    main[data-testid="stMain"] [data-testid="stElementContainer"]:has(.assessment) {
        padding-bottom: 0 !important;
    }
    main[data-testid="stMain"] .prompt,
    main[data-testid="stMain"] .choice-descriptions,
    main[data-testid="stMain"] .assessment,
    main[data-testid="stMain"] .ratio-label {
        max-width: 100% !important;
        overflow-wrap: anywhere !important;
    }
    main[data-testid="stMain"] div[data-testid="stColumn"] div[data-testid="stTextArea"],
    main[data-testid="stMain"] div[data-testid="stColumn"] div[data-testid="stNumberInput"],
    main[data-testid="stMain"] div[data-testid="stColumn"] div[data-testid="stSelectbox"],
    main[data-testid="stMain"] div[data-testid="stColumn"] div[data-testid="stRadio"],
    main[data-testid="stMain"] div[data-testid="stColumn"] div[data-testid="stDataEditor"] {
        width: calc(100% - 1.2rem) !important;
        max-width: calc(100% - 1.2rem) !important;
        margin: .5rem .6rem !important;
    }
    .export-panel {
        box-sizing: border-box;
        width: 100%;
        margin: 1.5rem 0 .75rem;
        padding: .9rem 1rem;
        border: 2px solid var(--green);
        background: #f7f9fa;
        color: var(--ink);
        font-size: 12pt;
        line-height: 1.45;
    }
    @media (max-width: 900px) {
        main[data-testid="stMain"] [data-testid="stMainBlockContainer"] {
            padding-top: 4.5rem !important;
        }
        section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
            padding-top: .5rem !important;
        }
        main[data-testid="stMain"] div[data-testid="stHorizontalBlock"] {
            flex-direction: row !important;
            align-items: stretch !important;
        }
        main[data-testid="stMain"] div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
            min-width: 0 !important;
            width: auto !important;
        }
        .prompt, .sn, .column-head, .section-title { padding-inline: .42rem !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def table_header(anchor: str, number: str, heading: str) -> None:
    section_number, section_heading = st.columns([0.07, 0.93], gap=None, border=True)
    with section_number:
        st.markdown(f'<div id="{anchor}" class="section-title"><span>{number}</span></div>', unsafe_allow_html=True)
    with section_heading:
        st.markdown(f'<div class="section-title"><span>{heading}</span></div>', unsafe_allow_html=True)
    left, middle, right = st.columns([0.07, 0.43, 0.50], gap=None, border=True)
    for column, label in zip((left, middle, right), ("S/N", "WHAT TO NOTE", "MATERIAL INFORMATION")):
        with column:
            st.markdown(f'<div class="column-head"><span>{label}</span></div>', unsafe_allow_html=True)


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


def assessment_block(instruction: str, key: str) -> None:
    st.markdown(f'<div class="assessment"><div class="assessment-title">ASSESSMENT</div>{instruction}</div>', unsafe_allow_html=True)
    st.text_area(" ", height=130, label_visibility="collapsed", key=f"{key}.assessment")
    ratio_left, ratio_right = st.columns([0.82, 0.18], gap=None, border=True)
    with ratio_left:
        st.markdown('<div class="ratio-label">RATIO (If applicable)</div>', unsafe_allow_html=True)
    with ratio_right:
        st.selectbox("Ratio", ["", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10"], index=0, label_visibility="collapsed", key=f"{key}.ratio")


def ratio_block(key: str) -> None:
    left, right = st.columns([0.82, 0.18], gap=None, border=True)
    with left:
        st.markdown('<div class="ratio-label">RATIO (If applicable)</div>', unsafe_allow_html=True)
    with right:
        st.selectbox("Ratio", ["", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10"], index=0, label_visibility="collapsed", key=f"{key}.ratio")


def _session_answer_keys() -> set[str]:
    """Allow only known answer-widget keys in a user-managed recovery file."""
    keys = {label for _section, _map_id, label, _prompt in FIELD_CATALOG}
    for section, map_id, _label, _prompt in FIELD_CATALOG:
        if map_id.endswith(".ASSESSMENT"):
            keys.add(f"section-{section.lower()}.assessment")
        elif map_id.endswith(".RATIO"):
            keys.add(f"section-{section.lower()}.ratio")
    return keys


def _session_backup_bytes(state: object) -> bytes:
    keys = _session_answer_keys()
    answers: dict[str, Any] = {}
    for key in keys:
        value = state.get(key) if hasattr(state, "get") else None
        if value is None or isinstance(value, (str, int, float, bool)):
            if value is not None:
                answers[key] = value
        elif hasattr(value, "to_dict"):
            answers[key] = value.to_dict("records")
        elif isinstance(value, (list, dict)):
            answers[key] = value
    payload = {"format": "dpia-session-backup", "version": 1, "answers": answers}
    return json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")


def _restore_session_backup(uploaded_file: object) -> tuple[bool, str]:
    if uploaded_file is None:
        return False, "Choose a recovery JSON file first."
    raw = uploaded_file.getvalue()
    if len(raw) > 1_000_000:
        return False, "The recovery file exceeds the 1 MB limit."
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return False, "The recovery file is not valid UTF-8 JSON."
    if not isinstance(payload, dict) or payload.get("format") != "dpia-session-backup" or payload.get("version") != 1:
        return False, "This is not a supported DPIA session recovery file."
    answers = payload.get("answers")
    if not isinstance(answers, dict) or not set(answers).issubset(_session_answer_keys()):
        return False, "The recovery file contains unknown answer fields."
    for key, value in answers.items():
        if key in {"Identified risks", "Minimum-necessary mitigations"}:
            if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
                return False, "A repeatable risk table in the recovery file is malformed."
        elif not isinstance(value, (str, int, float, bool, list, dict)):
            return False, "An answer in the recovery file has an unsupported value."
    for key, value in answers.items():
        st.session_state[key] = value
    return True, f"Restored {len(answers)} answer fields."


LONG_RESPONSE_CHARACTER_THRESHOLD = 145


def _state_text(state: object, key: str) -> str:
    value = state.get(key) if hasattr(state, "get") else None
    return "" if value is None else str(value).strip()


def _choice_and_detail(state: object, choice_key: str, detail_key: str) -> str:
    choice = _state_text(state, choice_key)
    detail = _state_text(state, detail_key)
    return "\n\n".join(part for part in (choice, detail) if part)


def _editor_text(state: object, key: str) -> str:
    value = state.get(key) if hasattr(state, "get") else None
    if value is None:
        return ""
    if hasattr(value, "to_dict"):
        records = value.to_dict("records")
    elif isinstance(value, list):
        records = value
    else:
        return str(value).strip()
    rows = []
    for record in records:
        parts = [f"{column}: {str(cell).strip()}" for column, cell in record.items() if str(cell).strip()]
        if parts:
            rows.append(" | ".join(parts))
    return "\n".join(rows)


def _selected(value: str, prefix: str) -> str:
    return "X" if value.upper().startswith(prefix.upper()) else ""


def build_report_values(state: object) -> dict[str, str]:
    """Map session-only controls to clean Schedule 4 output values."""
    risk = _state_text(state, "Degree of risk")
    risk_reasons = _state_text(state, "Degree of risk reasons")
    harm = _state_text(state, "Severity of harm")
    harm_reasons = _state_text(state, "Severity of harm reasons")
    final = _state_text(state, "Final assessment")
    review = _state_text(state, "Frequency of review")
    cross_border = _state_text(state, "Transfer outside Nigeria")
    transfer_legal = _state_text(state, "Transfer legal justification")
    if not transfer_legal:
        transfer_legal = _state_text(state, "Transfer legal justification rationale")

    values = {
        "01.01": _state_text(state, "General background response"),
        "01.01_evidence": "",
        "01.ASSESSMENT": _state_text(state, "section-01.assessment"),
        "01.RATIO": _state_text(state, "section-01.ratio"),
        "02.01": _state_text(state, "Processing mode"),
        "02.02": _state_text(state, "Areas or types of data"),
        "02.03": _state_text(state, "Data subjects"),
        "02.04": _choice_and_detail(state, "Scope risk", "Scope risk details"),
        "02.05": _choice_and_detail(state, "Third-party involvement", "Third-party details"),
        "02.06": _state_text(state, "Cross-border transfer"),
        "02.07": transfer_legal,
        "02.08": _state_text(state, "Potential risks"),
        "02.09": _state_text(state, "Specific data types"),
        "02.10": _state_text(state, "Estimated affected people"),
        "02.11": _state_text(state, "Comparable situation reference"),
        "02.ASSESSMENT": _state_text(state, "section-02.assessment"),
        "02.RATIO": _state_text(state, "section-02.ratio"),
        "03.01": _state_text(state, "Lawful basis and reasons"),
        "03.02": _state_text(state, "Prior relationship and data subjects"),
        "03.ASSESSMENT": _state_text(state, "section-03.assessment"),
        "03.RATIO": _state_text(state, "section-03.ratio"),
        "04.01": _state_text(state, "Essential processing method"),
        "04.02": _state_text(state, "Direct contribution to goal"),
        "04.03": _state_text(state, "Security and privacy"),
        "04.04": _state_text(state, "Democratic data-protection practices"),
        "04.05": _state_text(state, "Alternative methods considered"),
        "04.06": _state_text(state, "Why other methods would not be effective"),
        "04.ASSESSMENT": _state_text(state, "section-04.assessment"),
        "04.RATIO": _state_text(state, "section-04.ratio"),
        "05.01": _state_text(state, "Stakeholder consultation response"),
        "05.02": "",
        "05.ASSESSMENT": _state_text(state, "section-05.assessment"),
        "05.RATIO": _state_text(state, "section-05.ratio"),
        "06.01": _state_text(state, "Vulnerability assessment response"),
        "06.02": "",
        "06.03": "",
        "06.04": "",
        "06.05": "",
        "06.ASSESSMENT": _state_text(state, "section-06.assessment"),
        "06.RATIO": _state_text(state, "section-06.ratio"),
        "06A.RATIO": _state_text(state, "section-06a.ratio"),
        "06.RISK.REMOTE": _selected(risk, "REMOTE"),
        "06.RISK.POSSIBLE": _selected(risk, "POSSIBLE"),
        "06.RISK.PROBABLE": _selected(risk, "PROBABLE"),
        "06.RISK.REASONS": risk_reasons,
        "06.RISK.VALUE": risk,
        "06.RISK.REASONS_IF_REMOTE": risk_reasons if risk.upper().startswith("REMOTE") else "",
        "06.RISK.REASONS_IF_POSSIBLE": risk_reasons if risk.upper().startswith("POSSIBLE") else "",
        "06.RISK.REASONS_IF_PROBABLE": risk_reasons if risk.upper().startswith("PROBABLE") else "",
        "06.HARM.MARGINAL": _selected(harm, "MARGINAL"),
        "06.HARM.SIGNIFICANT": _selected(harm, "SIGNIFICANT"),
        "06.HARM.GRAVE": _selected(harm, "GRAVE"),
        "06.HARM.REASONS": harm_reasons,
        "06.HARM.VALUE": harm,
        "06.HARM.REASONS_IF_MARGINAL": harm_reasons if harm.upper().startswith("MARGINAL") else "",
        "06.HARM.REASONS_IF_SIGNIFICANT": harm_reasons if harm.upper().startswith("SIGNIFICANT") else "",
        "06.HARM.REASONS_IF_GRAVE": harm_reasons if harm.upper().startswith("GRAVE") else "",
        "07.01": _state_text(state, "Potential disparate outcomes response"),
        "07.02": "",
        "07.03": "",
        "07.ASSESSMENT": _state_text(state, "section-07.assessment"),
        "07.RATIO": _state_text(state, "section-07.ratio"),
        "08.01": cross_border,
        "08.02": _state_text(state, "Transfer countries"),
        "08.03": _state_text(state, "Cross-border legal justification"),
        "08.04": _state_text(state, "Country without adequacy decision"),
        "08.05": _state_text(state, "Legal and technical safeguards"),
        "08.06": _choice_and_detail(state, "Non-citizen data protection rights", "Non-citizen rights explanation or source"),
        "08.07": _choice_and_detail(state, "Systemic discrimination", "Systemic discrimination evidence note"),
        "08.08": _state_text(state, "Additional applicable laws"),
        "08.09": _state_text(state, "Data subject grievance redress"),
        "08.10": _state_text(state, "Data sovereignty considerations"),
        "08.11": _state_text(state, "National norms and public data impacts"),
        "08.12": _state_text(state, "Public good and national norms guidance response"),
        "08.13": _state_text(state, "Cross-border data security risks"),
        "08.NOT_APPLICABLE_RATIONALE": _state_text(state, "Section 08 not applicable rationale"),
        "08.ASSESSMENT": _state_text(state, "section-08.assessment"),
        "08.RATIO": _state_text(state, "section-08.ratio"),
        "09.01": _state_text(state, "Principles and rights evaluation"),
        "09.02": "",
        "09.03": "",
        "09.04": _choice_and_detail(state, "NDPC accountability", "NDPC accountability explanation"),
        "09.ASSESSMENT": _state_text(state, "section-09.assessment"),
        "09.RATIO": _state_text(state, "section-09.ratio"),
        "10.01": _editor_text(state, "Identified risks"),
        "10.02": _editor_text(state, "Minimum-necessary mitigations"),
        "10.03": _state_text(state, "Insurance and liability response"),
        "10.04": _state_text(state, "Commitment to fixing remaining problems"),
        "10.05": _state_text(state, "Sandbox evaluation"),
        "10.ASSESSMENT": _state_text(state, "section-10.assessment"),
        "10.RATIO": _state_text(state, "section-10.ratio"),
        "10.FINAL": final,
        "10.REVIEW": review,
        "10.REVIEW.REASONS": _state_text(state, "Review frequency reasons"),
        "10.FINAL.GO_AHEAD": _selected(final, "GO AHEAD"),
        "10.FINAL.MODIFY": _selected(final, "MODIFY DATA PROCESSING"),
        "10.FINAL.STOP": _selected(final, "STOP DATA PROCESSING"),
        "10.REVIEW.MONTHLY": "X" if review == "Monthly" else "",
        "10.REVIEW.BI_MONTHLY": "X" if review == "Bi-Monthly" else "",
        "10.REVIEW.QUARTERLY": "X" if review == "Quarterly" else "",
        "10.REVIEW.2_TIMES_IN_A_YEAR": "X" if review == "2 Times in a Year" else "",
        "10.REVIEW.ANNUALLY": "X" if review == "Annually" else "",
        "10.REVIEW.ONCE_IN_2_YEARS": "X" if review == "Once in 2 Years" else "",
        "10.REVIEW.ONCE_IN_THE_LIFECYCLE_OF_THE_DATA_PROCESSING": "X" if review == "Once in the lifecycle of the Data Processing" else "",
        "10.REVIEW.REASONS": _state_text(state, "Review frequency reasons"),
        "not_applicable_map_ids": "Section 08 follow-up responses are not applicable." if cross_border == "No" else "",
        "unanswered_map_ids": "Unanswered response fields remain blank in this training draft.",
    }
    return values


def _iter_table_paragraphs(table: DocxTable):
    seen_cells: set[int] = set()
    for row in table.rows:
        for cell in row.cells:
            cell_id = id(cell._tc)
            if cell_id in seen_cells:
                continue
            seen_cells.add(cell_id)
            yield from cell.paragraphs
            for nested in cell.tables:
                yield from _iter_table_paragraphs(nested)


def _iter_all_paragraphs(document: Document):
    yield from document.paragraphs
    for table in document.tables:
        yield from _iter_table_paragraphs(table)
    for section in document.sections:
        for part in (section.header, section.footer):
            yield from part.paragraphs
            for table in part.tables:
                yield from _iter_table_paragraphs(table)


def _is_long_response(text: str) -> bool:
    return len(re.sub(r"\s+", " ", text).strip()) > LONG_RESPONSE_CHARACTER_THRESHOLD


def _insert_paragraph_after(paragraph: DocxParagraph, text: str) -> DocxParagraph:
    new_element = OxmlElement("w:p")
    if paragraph._p.pPr is not None:
        new_element.append(deepcopy(paragraph._p.pPr))
    paragraph._p.addnext(new_element)
    new_paragraph = DocxParagraph(new_element, paragraph._parent)
    new_paragraph.add_run(text)
    return new_paragraph


OUTPUT_SECTIONS = [
    ("01", "GENERAL BACKGROUND", [("01.01", "Highlight the central work of the organisation, for processing of personal data and the major reasons for carrying out a DPIA.", "General background response")], "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required. E.g. if lack of material information on purpose limitation should make the processing score low in this particular metric on the scale of 1 to 10."),
    ("02", "NATURE OF ENVISAGED (OR ONGOING) PROCESSING:", [("02.01", "Will data be processed automatically (e.g. by software) or manually (e.g. by people)?", "Processing mode"), ("02.02", "What specific areas or types of data will be processed (e.g. customer data, employee data)?", "Areas or types of data"), ("02.03", "Who will this data be about (e.g. all customers, specific employee groups)?", "Data subjects"), ("02.04", "Is there a risk of the processing exceeding this intended scope?", "Scope risk"), ("02.05", "Will any third-party companies be involved in processing the data?", "Third-party involvement"), ("02.06", "Will this processing involve sending data to other countries (cross-border transfers)?", "Cross-border transfer"), ("02.07", "If data is transferred, what legal justification exists (e.g. contractual safeguard)?", "Transfer legal justification"), ("02.08", "Considering the processing method and data types, what are the potential risks to data subjects (e.g. unauthorised access, discrimination)?", "Potential risks"), ("02.09", "What specific types of data will be processed (e.g., names, email addresses, financial data)?", "Specific data types"), ("02.10", "How many people will be affected by this data processing (estimated number)?", "Estimated affected people"), ("02.11", "You can reference similar situations if there are no existing numbers.", "Comparable situation reference")], "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to10) in relation to what is reasonably required."),
    ("03", "THE LAWFUL BASIS AND CONTEXT OF PROCESSING", [("03.01", "State the lawful basis for processing personal data such as consent, legal obligation, vital interest, legitimate interest and public interest. Give reasons for choosing your lawful basis for the processing.", "Lawful basis and reasons"), ("03.02", "Additional information as to any prior relationship with the data subject will be helpful. Describe the class of data subjects targeted by the processing.", "Prior relationship and data subjects")], "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required."),
    ("04", "NECESSITY AND PROPORTIONALITY:", [("04.01", "Explain why the chosen processing method is essential for achieving the legal reason you have for using the data.", "Essential processing method"), ("04.02", "Briefly explain how it directly helps you achieve your goal.", "Direct contribution to goal"), ("04.03", "Describe how you will keep data secure and respect people’s privacy while processing it.", "Security and privacy"), ("04.04", "Mention practices common in democratic societies for data protection.", "Democratic data-protection practices"), ("04.05", "Briefly state if you considered alternative methods.", "Alternative methods considered"), ("04.06", "Explain why these other methods would not be effective in achieving your legal purpose.", "Why other methods would not be effective")], "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required."),
    ("05", "CONSULTATION OF STAKEHOLDERS:", [("05.01", "Who are the stakeholders? The data subjects, Nigeria Data Protection Commission and the internal managers of the data processing. You may rely on surveys, carry out assessment, review instructions from Original Equipment Manufacturers and where necessary interact with them. Seek information as to data Confidentiality, Integrity and Availability.", "Stakeholder consultation response")], "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required."),
    ("06", "IDENTIFIED/POTENTIAL VULNERABILITIES", [("06.01", "Account for every possible risk including but not limited to possible inadvertence on the part of data subjects. State the risks to Data Confidentiality, Integrity and Availability. State the Data Subjects’ Vulnerability Indexes (DSVI) under the NDP ACT-GAID that may apply in the processing. Examine efficiency or promptness in remediation process for data subjects and disaster recovery. Examine the technical capacity of persons involved in data processing.", "Vulnerability assessment response")], "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required."),
    ("06A", "DEGREE OF RISK AND POTENTIAL HARM TO DATA SUBJECTS - TAKING INTO CONSIDERATION THE PROTOCOLS TO BE FOLLOWED IN THE PROCESSING.", [("06.RISK", "Choose the fact that approximates to your assessment of risk. NOTE: Under NDP Act-GAID Ultimate or decisive credential means any information such as a password or a token.", "Degree of risk"), ("06.RISK.REASONS", "Give succinct and cogent reasons for your choice:", "Degree of risk reasons"), ("06.HARM", "Choose the fact that approximates to your assessment of harm to data subjects.", "Severity of harm"), ("06.HARM.REASONS", "Give succinct and cogent reasons for your choice:", "Severity of harm reasons")], ""),
    ("07", "POTENTIAL DISPARATE OUTCOMES:", [("07.01", "Consider how data processing might intersect with other rights, particularly the right to human dignity. How can you mitigate risks to these rights?", "Potential disparate outcomes response")], "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required."),
    ("08", "CROSS-BORDER DATA TRANSFER", [("08.01", "Will Data Be Transferred Outside Nigeria?", "Transfer outside Nigeria"), ("08.02", "If yes, specify the countries where the data may be transferred.", "Transfer countries"), ("08.03", "Indicate the legal justification for transferring data under Sections 41-42 of the NDP Act.", "Cross-border legal justification"), ("08.04", "If transferring to a country in respect of which the Commission has not made an adequacy decision.", "Country without adequacy decision"), ("08.05", "Briefly describe the legal and technical safeguards in place to protect human rights in those countries.", "Legal and technical safeguards"), ("08.06", "Mention if non-citizens have the same data protection rights as citizens in those countries.", "Non-citizen data protection rights"), ("08.07", "Indicate if there are documented instances of systemic discrimination against vulnerable groups.", "Systemic discrimination"), ("08.08", "List any other relevant data protection laws or regulations that apply to the transfer.", "Additional applicable laws"), ("08.09", "Describe the specific mechanisms for data subjects to address any grievances related to data transfer.", "Data subject grievance redress"), ("08.10", "Explain the effectiveness of data sovereignty principles (keeping data within Nigeria) in this specific case.", "Data sovereignty considerations"), ("08.11", "State if the processing may adversely impact national norms/initiatives or public good.", "National norms and public data impacts"), ("08.12", "For guidance on public good and national norms see Fundamental Objectives and Directive Principles of State Policy, Chapter II of the Constitution of the Federal Republic of Nigeria, 1999.", "Public good and national norms guidance response"), ("08.13", "Assess any potential risks of data breaches in the transfer jurisdictions, considering actions by state or non-state actors.", "Cross-border data security risks"), ("08.NA", "Not applicable rationale", "Section 08 not applicable rationale")], "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required."),
    ("09", "GENERAL EVALUATION OF THE INTERPLAY OF DATA PROCESSING, PRINCIPLES OF DATA PROTECTION AND DATA SUBJECTS’ RIGHTS", [("09.01", "Itemise the principles of data protection and data subjects’ rights. State succinctly the operation of each of the principles and rights in the data processing under assessment.", "Principles and rights evaluation"), ("09.04", "It is important to state whether or not the data controller or data processor is accountable to NDPC by way of registration and by filing annual NDP Act Compliance Audit Returns.", "NDPC accountability")], "State in the column below whether or not the information available is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required."),
    ("10", "RECOMMENDATIONS FOR MITIGATION OF IDENTIFIED RISKS", [("10.01", "Risks — List all the potential problems identified during the DPIA related to data privacy.", "Identified risks"), ("10.02", "Mitigating Risks (Minimum Necessary) — For each risk, explain the simplest and most effective technical and organisational method you will take to reduce the risk.", "Minimum-necessary mitigations"), ("10.03", "Insurance and Liability — While insurance might help with some issues, it does not replace your responsibility for protecting data.", "Insurance and liability response"), ("10.04", "Commitment to Fixing Problems — If the measures do not completely eliminate the risk, explain how you will address problems that can still occur.", "Commitment to fixing remaining problems"), ("10.05", "Sandboxes (Optional) — Evaluate if using a sandbox to test the data processing activity before full implementation would be beneficial.", "Sandbox evaluation")], "State in the column below whether or not the information available in all the steps above is adequate. Provide succinct and cogent reasons for your assessment. Provide ratio (on the scale of 1 to 10) in relation to what is reasonably required."),
    ("", "FINAL ASSESSMENT AND REVIEW", [("10.FINAL", "FINAL ASSESSMENT: Select the facts that best align with your assessment", "Final assessment"), ("10.REVIEW", "FREQUENCY OF REVIEW: State how frequently the DPIA should be reviewed.", "Frequency of review"), ("10.REVIEW.REASONS", "GIVE COGENT AND SUCCINCT REASONS FOR YOUR CHOICE", "Review frequency reasons")], ""),
]


def _output_text(values: dict[str, str], key: str) -> str:
    return str(values.get(key, "") or "").strip()


def _set_cell_shading(cell, fill: str) -> None:
    """Keep exported documents white while retaining the table structure."""
    props = cell._tc.get_or_add_tcPr()
    shade = props.find(qn("w:shd")) or OxmlElement("w:shd")
    shade.set(qn("w:fill"), "FFFFFF")
    if shade.getparent() is None:
        props.append(shade)


def _add_docx_text(cell, text: str, *, bold: bool = False, center: bool = False) -> None:
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else (WD_ALIGN_PARAGRAPH.JUSTIFY if _is_long_response(text) else WD_ALIGN_PARAGRAPH.LEFT)
    run = p.add_run(text)
    run.bold = bold
    run.font.name = "Times New Roman"
    run.font.size = Pt(9)


def generate_docx(values: dict[str, str]) -> bytes:
    document = Document()
    section = document.sections[0]
    section.top_margin = Mm(20)
    section.bottom_margin = Mm(12)
    section.left_margin = Mm(18)
    section.right_margin = Mm(18)
    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(8)
    run = title.add_run("Data Privacy Impact Assessment")
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(16)
    for number, heading, rows, assessment in OUTPUT_SECTIONS:
        table = document.add_table(rows=0, cols=3)
        table.style = "Table Grid"
        table.autofit = False
        widths = [0.07, 0.36, 0.57]
        for row in table.rows:
            for cell, width in zip(row.cells, widths):
                cell.width = Inches(6.5 * width)
        head = table.add_row().cells
        head[0].merge(head[2])
        _add_docx_text(head[0], f"{number} {heading}".strip(), bold=True, center=True)
        _set_cell_shading(head[0], "E2EFDA")
        headers = table.add_row().cells
        for cell, text in zip(headers, ("S/N", "WHAT TO NOTE", "MATERIAL INFORMATION")):
            _add_docx_text(cell, text, bold=True, center=True)
            _set_cell_shading(cell, "FFF2CC")
        for key, prompt, label in rows:
            row = table.add_row()
            row.height = Inches(0.52)
            row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
            cells = row.cells
            for cell, width in zip(cells, widths):
                cell.width = Inches(6.5 * width)
            _add_docx_text(cells[0], "" if key.endswith((".NA", ".RISK", ".HARM")) else key.split(".")[-1], center=True)
            _add_docx_text(cells[1], prompt)
            value_key = {"06.RISK": "06.RISK.VALUE", "06.HARM": "06.HARM.VALUE", "08.NA": "08.NOT_APPLICABLE_RATIONALE"}.get(key, key)
            _add_docx_text(cells[2], _output_text(values, value_key))
        if assessment:
            row = table.add_row()
            row.height = Inches(0.62)
            row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
            cells = row.cells
            merged = cells[0].merge(cells[2])
            _add_docx_text(merged, "ASSESSMENT\n" + assessment, bold=False, center=False)
            _set_cell_shading(merged, "FFF2CC")
        elif number == "06A":
            cells = table.add_row().cells
            merged = cells[0].merge(cells[2])
            _add_docx_text(merged, "RATIO (If applicable)    " + _output_text(values, "06A.RATIO"))
            _set_cell_shading(merged, "FFF2CC")
            row = table.add_row()
            row.height = Inches(1.0)
            row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
            cells = row.cells
            merged = cells[0].merge(cells[2])
            _add_docx_text(merged, _output_text(values, f"{number}.ASSESSMENT"), center=False)
            row = table.add_row()
            row.height = Inches(0.28)
            row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
            cells = row.cells
            merged = cells[0].merge(cells[2])
            _add_docx_text(merged, "RATIO (If applicable)    " + _output_text(values, f"{number}.RATIO"))
            _set_cell_shading(merged, "FFF2CC")
        document.add_paragraph()
    output = BytesIO()
    document.save(output)
    return output.getvalue()


def _wrap_pdf(text: str, width: float, font: str = "Times-Roman", size: float = 8.3) -> list[str]:
    words = str(text or "").split()
    lines, current = [], ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if stringWidth(candidate, font, size) <= width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines or [""]


def generate_pdf(values: dict[str, str], *, fillable: bool = False) -> bytes:
    """Create a source-shaped letter PDF; fillable mode adds normal AcroForm fields."""
    output = BytesIO()
    pdf = canvas.Canvas(output, pagesize=(612, 792), pageCompression=1)
    pdf.setTitle("Data Privacy Impact Assessment")
    left, right, top, bottom = 72, 540, 738, 42
    y = top
    field_number = 0

    def new_page() -> None:
        nonlocal y
        pdf.showPage()
        y = top

    def ensure(height: float) -> None:
        nonlocal y
        if y - height < bottom:
            new_page()

    def box(x: float, y0: float, w: float, h: float, fill: str | None = None) -> None:
        pdf.setStrokeColor(colors.black)
        pdf.rect(x, y0, w, h, fill=0, stroke=1)

    def cell_text(text: str, x: float, y0: float, w: float, h: float, *, bold: bool = False, center: bool = False, justify: bool = False) -> None:
        font = "Times-Bold" if bold else "Times-Roman"
        pdf.setFont(font, 8.3)
        lines = _wrap_pdf(text, w - 8, font, 8.3)
        line_h = 10
        start = y0 + h - 12
        for index, line in enumerate(lines[:max(1, int((h - 5) / line_h))]):
            if center:
                pdf.drawCentredString(x + w / 2, start - index * line_h, line)
            elif justify and index < len(lines) - 1 and " " in line:
                words = line.split()
                text_width = stringWidth(line, font, 8.3)
                spacing = (w - 8 - text_width) / (len(words) - 1)
                text_object = pdf.beginText(x + 4, start - index * line_h)
                text_object.setWordSpace(max(0, spacing))
                text_object.textOut(" ".join(words))
                pdf.drawText(text_object)
            else:
                pdf.drawString(x + 4, start - index * line_h, line)

    pdf.setFont("Times-Bold", 16)
    pdf.drawCentredString(306, y, "Data Privacy Impact Assessment")
    y -= 28
    for number, heading, rows, assessment in OUTPUT_SECTIONS:
        ensure(55)
        box(left, y - 22, right - left, 22, "#E2EFDA")
        cell_text(f"{number} {heading}".strip(), left, y - 22, right - left, 22, bold=True, center=True)
        y -= 22
        col_x = [left, left + (right-left)*.07, left + (right-left)*.43, right]
        header_h = 18
        for i, text in enumerate(("S/N", "WHAT TO NOTE", "MATERIAL INFORMATION")):
            box(col_x[i], y-header_h, col_x[i+1]-col_x[i], header_h, "#FFF2CC")
            cell_text(text, col_x[i], y-header_h, col_x[i+1]-col_x[i], header_h, bold=True, center=True)
        y -= header_h
        for key, prompt, label in rows:
            value_key = {"06.RISK": "06.RISK.VALUE", "06.HARM": "06.HARM.VALUE", "08.NA": "08.NOT_APPLICABLE_RATIONALE"}.get(key, key)
            prompt_lines = _wrap_pdf(prompt, col_x[2]-col_x[1]-8)
            value = _output_text(values, value_key)
            value_lines = _wrap_pdf(value, col_x[3]-col_x[2]-8)
            h = max(28, 12 + 10 * max(len(prompt_lines), len(value_lines)))
            ensure(h)
            for i in range(3):
                box(col_x[i], y-h, col_x[i+1]-col_x[i], h)
            cell_text("" if key.endswith((".NA", ".RISK", ".HARM")) else key.split(".")[-1], col_x[0], y-h, col_x[1]-col_x[0], h, center=True)
            cell_text(prompt, col_x[1], y-h, col_x[2]-col_x[1], h)
            if fillable:
                field_number += 1
                pdf.acroForm.textfield(name=f"response_{field_number}", x=col_x[2]+3, y=y-h+3, width=col_x[3]-col_x[2]-6, height=h-6, borderWidth=0, value=value, fieldFlags="multiline", forceBorder=False)
                choice_options = {
                    "06.RISK": ["REMOTE", "POSSIBLE", "PROBABLE"],
                    "06.HARM": ["MARGINAL", "SIGNIFICANT", "GRAVE"],
                    "10.FINAL": ["GO AHEAD", "MODIFY DATA PROCESSING", "STOP DATA PROCESSING"],
                    "10.REVIEW": ["Monthly", "Bi-Monthly", "Quarterly", "Annually"],
                }.get(key, ["Yes", "No", "Unknown"] if key in {"02.04", "02.05", "02.06", "08.01", "08.06", "08.07", "09.04"} else [])
                if choice_options:
                    radio_name = re.sub(r"[^A-Za-z0-9_]", "_", f"choice_{key}")
                    radio_y = y - 16
                    radio_x = col_x[2] + 8
                    for option in choice_options:
                        pdf.acroForm.radio(name=radio_name, value=option, selected=False, x=radio_x, y=radio_y, size=9, tooltip=option, forceBorder=True)
                        pdf.setFont("Times-Roman", 7)
                        pdf.drawString(radio_x + 11, radio_y + 2, option)
                        radio_x += max(42, stringWidth(option, "Times-Roman", 7) + 22)
            else:
                cell_text(value, col_x[2], y-h, col_x[3]-col_x[2], h, justify=_is_long_response(value))
            y -= h
        if assessment:
            instruction_lines = _wrap_pdf("ASSESSMENT\n" + assessment, right-left-8)
            h = max(46, 12 + 10 * len(instruction_lines))
            ensure(h)
            box(left, y-h, right-left, h, "#FFF2CC")
            cell_text("ASSESSMENT\n" + assessment, left, y-h, right-left, h, center=False)
            y -= h
            response_h = 62
            ensure(response_h + 22)
            box(left, y-response_h, right-left, response_h)
            field_number += 1
            if fillable:
                pdf.acroForm.textfield(name=f"assessment_{number or 'final'}_{field_number}", x=left+3, y=y-response_h+3, width=right-left-6, height=response_h-6, borderWidth=0, fieldFlags="multiline", forceBorder=False, value=_output_text(values, f"{number}.ASSESSMENT"))
            else:
                cell_text(_output_text(values, f"{number}.ASSESSMENT"), left, y-response_h, right-left, response_h)
            y -= response_h
            box(left, y-20, right-left, 20, "#FFF2CC")
            cell_text("RATIO (If applicable)    " + _output_text(values, f"{number}.RATIO"), left, y-20, right-left, 20)
            y -= 20
        elif number == "06A":
            ensure(20)
            box(left, y-20, right-left, 20, "#FFF2CC")
            cell_text("RATIO (If applicable)    " + _output_text(values, "06A.RATIO"), left, y-20, right-left, 20)
            y -= 20
        y -= 14
    pdf.save()
    return output.getvalue()


def generate_fillable_pdf(values: dict[str, str] | None = None) -> bytes:
    return generate_pdf(values or {}, fillable=True)


def _case_study_link(token: str, *, auto_open: bool = False) -> None:
    encoded = quote(token, safe="")
    link = f"?case_study={encoded}"
    st.markdown(
        f'<a class="case-study-link" href="{escape(link, quote=True)}" target="_blank" '
        f'rel="noopener noreferrer">Open generated case study in a new tab</a>',
        unsafe_allow_html=True,
    )
    if auto_open:
        st.markdown(
            f'<script>(function() {{ const url = new URL({json.dumps(link)}, window.location.href).href; '
            f'window.setTimeout(() => window.open(url, "_blank", "noopener,noreferrer"), 80); }})();</script>',
            unsafe_allow_html=True,
        )


def _case_study_initial_upper(value: Any) -> str:
    """Uppercase the first alphabetic character without changing the rest of the text."""
    text = str(value)
    for index, character in enumerate(text):
        if character.isalpha():
            return text[:index] + character.upper() + text[index + 1:]
    return text


def _case_study_plain_text(case: dict[str, Any]) -> str:
    lines = [
        "DATA PRIVACY IMPACT ASSESSMENT",
        "PRACTICE CASE STUDY",
        "",
        "SCENARIO OVERVIEW",
        case["overview"],
        "",
        "CONFIGURATION SUMMARY",
    ]
    for label, value in case["summary"].items():
        lines.append(f"{label}: {value}")
    for section in case["sections"]:
        lines.extend(["", f"{section['code']} · {section['title']}"])
        for field in section["fields"]:
            lines.extend([
                "",
                f"{field['key']} · {field['label']}",
                f"Prompt: {field['prompt']}",
                f"Sample response: {_case_study_initial_upper(field['response'])}",
            ])
            if field["suggested_choice"]:
                lines.append(f"Suggested choice (not pre-filled): {field['suggested_choice']}")
                lines.append(f"Rationale: {_case_study_initial_upper(field['choice_rationale'])}")
    lines.extend([
        "",
        "Suggested choices are provisional practice prompts only. They do not establish a lawful basis, adequacy decision, risk rating, or final DPIA decision.",
    ])
    return "\n".join(lines)


def _render_case_study_answers(config: dict[str, Any]) -> None:
    case = generate_case_study(config)
    copy_map: dict[str, str] = {}
    copy_index = 0

    def add_copy_button(value: str, label: str) -> str:
        nonlocal copy_index
        copy_index += 1
        copy_id = f"copy-{copy_index}"
        copy_map[copy_id] = value
        return (
            f"<button class='case-study-copy-button' type='button' data-copy-id='{copy_id}'>"
            f"Copy {escape(label)}</button><span class='case-study-copy-status' "
            f"data-copy-status='{copy_id}' role='status' aria-live='polite'></span>"
        )

    summary_rows = "".join(
        (
            f"<tr><th scope='row'>{escape(str(label))}</th>"
            f"<td class='case-study-long'>{escape(str(value))}</td></tr>"
            if len(str(value)) > 72 or "\n" in str(value)
            else f"<tr><th scope='row'>{escape(str(label))}</th><td>{escape(str(value))}</td></tr>"
        )
        for label, value in case["summary"].items()
    )
    sections_html = []
    for section in case["sections"]:
        fields_html = []
        for field in section["fields"]:
            response = _case_study_initial_upper(field["response"])
            response_button = add_copy_button(response, "response")
            parts = [
                f"<article class='case-study-field'><h3>{escape(str(field['key']))} · {escape(str(field['label']))}</h3>",
                f"<p class='case-study-prompt'><strong>Prompt:</strong> {escape(str(field['prompt']))}</p>",
                f"<div class='case-study-response-heading'><h4>Sample response</h4>{response_button}</div>",
                f"<p class='case-study-answer'>{escape(response)}</p>",
            ]
            if field["suggested_choice"]:
                choice_text = (
                    f"Suggested response choice: {_case_study_initial_upper(field['suggested_choice'])}\n"
                    f"Rationale: {_case_study_initial_upper(field['choice_rationale'])}"
                )
                choice_button = add_copy_button(choice_text, "suggested choice and rationale")
                parts.extend([
                    f"<div class='case-study-response-heading'><h4>Suggested response choice — not pre-filled</h4>{choice_button}</div>",
                    f"<p class='case-study-answer'>{escape(_case_study_initial_upper(field['suggested_choice']))}</p>",
                    f"<p class='case-study-note'><strong>Rationale:</strong> {escape(_case_study_initial_upper(field['choice_rationale']))}</p>",
                ])
            parts.append("</article>")
            fields_html.append("".join(parts))
        sections_html.append(
            f"<section class='case-study-section'><h2>{escape(str(section['code']))} · {escape(str(section['title']))}</h2>{''.join(fields_html)}</section>"
        )

    copy_text = _case_study_plain_text(case)
    copy_map["copy-all"] = copy_text
    payload = json.dumps(copy_map, ensure_ascii=False).replace("</", "<\\/")
    # Start with a moderate iframe height; the embedded document reports its measured content height below.
    component_height = 1000
    doc_html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<style>
*{{box-sizing:border-box}}
html,body{{margin:0;padding:0;background:#f4f6f8;color:#171717;font-family:Arial,sans-serif;font-size:12pt;line-height:1.5}}
.case-study-shell{{width:min(210mm,calc(100% - 32px));margin:24px auto 40px}}
.case-study-page{{width:100%;min-height:297mm;padding:20mm;background:#fff;border:1px solid #cbd5e1;box-shadow:0 8px 28px rgba(15,23,42,.12)}}
.case-study-page p,.case-study-page li{{font-size:12pt;line-height:1.5;text-align:justify;text-align-last:left;text-justify:inter-word;overflow-wrap:anywhere}}
.case-study-page td,.case-study-page th{{font-size:12pt;line-height:1.5;text-align:left;overflow-wrap:anywhere}}
.case-study-page td.case-study-long{{text-align:justify;text-align-last:left;text-justify:inter-word}}
.case-study-kicker{{margin:0 0 8px;color:#5b3f8c;font-size:10pt;font-weight:700;letter-spacing:.08em;text-align:center;text-transform:uppercase}}
.case-study-title{{margin:4px 0 8px;color:#5b3f8c;font-size:18pt;line-height:1.25;text-align:center}}
.case-study-intro{{margin:0 0 20px}}
.case-study-section-title{{margin:20px 0 12px;color:#174c3b;font-size:14pt;line-height:1.35;text-align:center}}
.case-study-overview-title{{margin:20px 0 8px;color:#174c3b;font-size:14pt;text-align:center}}
.case-study-overview{{margin:0 0 12px}}
.case-study-summary{{width:100%;border-collapse:collapse;margin:8px 0 16px}}
.case-study-summary th,.case-study-summary td{{padding:6px 8px;border:1px solid #777;vertical-align:top}}
.case-study-summary th{{width:34%;background:#f1f5f3;font-weight:700}}
.case-study-field{{margin:0 0 20px;break-inside:avoid}}
.case-study-field h3{{margin:14px 0 4px;color:#202020;font-size:12pt;line-height:1.5;text-align:left}}
.case-study-prompt{{margin:0 0 8px}}
.case-study-response-heading{{display:flex;align-items:center;justify-content:space-between;gap:12px;margin:10px 0 4px}}
.case-study-response-heading h4{{margin:0;color:#174c3b;font-size:12pt;line-height:1.5}}
.case-study-answer{{white-space:pre-wrap;margin:0;padding:8px 10px;background:#f7faf8;border:1px solid #d5e2db;border-left:3px solid #006b4f}}
.case-study-note{{margin:6px 0 0;color:#4b5563;font-style:italic}}
.case-study-copy-button{{flex:0 0 auto;border:1px solid #5b3f8c;border-radius:6px;padding:6px 10px;background:#5b3f8c;color:#fff;font:700 10pt Arial,sans-serif;cursor:pointer}}
.case-study-copy-button:hover,.case-study-copy-button:focus-visible{{background:#432c69;outline:3px solid #c4b5d8;outline-offset:2px}}
.case-study-copy-status{{color:#174c3b;font-size:10pt}}
.case-study-copy-all{{display:flex;justify-content:center;align-items:center;gap:8px;margin:0 0 20px}}
@media(max-width:760px){{.case-study-shell{{width:calc(100% - 16px);margin:8px auto 20px}}.case-study-page{{min-height:100vh;padding:20px}}.case-study-summary th{{width:40%}}.case-study-response-heading{{align-items:flex-start;flex-wrap:wrap}}}}
@media print{{html,body{{background:#fff}}.case-study-shell{{width:210mm;margin:0}}.case-study-page{{border:0;box-shadow:none}}.case-study-copy-button,.case-study-copy-status{{display:none}}}}
</style></head><body>
<div class="case-study-shell"><main class="case-study-page">
<div class="case-study-kicker">DPIA practice case</div>
<h1 class="case-study-title">Data Privacy Impact Assessment</h1>
<p class="case-study-intro">Practice case study. Copy this structured sample into the DPIA form as a learning aid. It is not legal advice, an NDPC determination, or an official filing.</p>
<div class="case-study-copy-all"><button class="case-study-copy-button" type="button" data-copy-id="copy-all">Copy entire case study</button><span class="case-study-copy-status" data-copy-status="copy-all" role="status" aria-live="polite"></span></div>
<h2 class="case-study-overview-title">Scenario overview</h2>
<p class="case-study-overview">{escape(str(case["overview"]))}</p>
<h2 class="case-study-overview-title">Configuration summary</h2>
<table class="case-study-summary"><tbody>{summary_rows}</tbody></table>
<p class="case-study-note">Suggested choices are provisional practice prompts only. They do not establish a lawful basis, adequacy decision, risk rating, or final DPIA decision.</p>
{''.join(sections_html)}
</main></div>
<script>
const copyMap={payload};
async function copyValue(value){{
  const clipboardTargets=[window.navigator,window.parent&&window.parent.navigator];
  for(const target of clipboardTargets){{
    try{{if(target&&target.clipboard&&window.isSecureContext){{await target.clipboard.writeText(value);return;}}}}catch(error){{}}
  }}
  const documents=[document];try{{if(window.parent&&window.parent.document!==document)documents.push(window.parent.document);}}catch(error){{}}
  for(const targetDocument of documents){{
    try{{
      const area=targetDocument.createElement('textarea');area.value=value;area.setAttribute('readonly','');
      area.style.position='fixed';area.style.left='0';area.style.top='0';area.style.opacity='0';
      targetDocument.body.appendChild(area);area.focus();area.select();area.setSelectionRange(0,area.value.length);
      const ok=targetDocument.execCommand('copy');area.remove();if(ok)return;
    }}catch(error){{}}
  }}
  throw new Error('Clipboard unavailable');
}}
document.addEventListener('click',async(event)=>{{
  const button=event.target.closest('[data-copy-id]');if(!button)return;
  const id=button.dataset.copyId;const status=document.querySelector('[data-copy-status="'+id+'"]');
  try{{await copyValue(copyMap[id]||'');if(status)status.textContent='Copied';}}
  catch(error){{if(status)status.textContent='Copy blocked; select the text and copy it manually.';}}
}});
function reportFrameHeight(){{
  const page=document.querySelector('.case-study-page');if(!page)return;
  const height=Math.ceil(Math.max(document.documentElement.scrollHeight,document.body.scrollHeight,page.getBoundingClientRect().bottom+window.scrollY+24));
  window.parent.postMessage({{isStreamlitMessage:true,type:'streamlit:setFrameHeight',height}},'*');
}}
window.addEventListener('load',reportFrameHeight);
if(window.ResizeObserver){{new ResizeObserver(reportFrameHeight).observe(document.querySelector('.case-study-page'));}}
requestAnimationFrame(()=>requestAnimationFrame(reportFrameHeight));
</script></body></html>"""
    st.components.v1.html(doc_html, height=component_height, scrolling=True)


def _reset_case_setup_choices() -> None:
    """Clear sector-specific choices if the user changes the sector."""
    st.session_state.pop("case_study_generated_token", None)
    st.session_state.pop("case_study_auto_open", None)
    for key in (
        "case_setup_organisation_type", "case_setup_purpose", "case_setup_data_subjects",
        "case_setup_data_categories", "case_setup_sensitive_data", "case_setup_financial_data",
        "case_setup_identity_data", "case_setup_processing_mode", "case_setup_affected_people",
        "case_setup_profiling", "case_setup_human_review", "case_setup_data_sources",
        "case_setup_third_parties", "case_setup_locations", "case_setup_cross_border",
        "case_setup_transfer_countries", "case_setup_retention", "case_setup_safeguards",
        "case_setup_consultation", "case_setup_uncertainties",
    ):
        st.session_state.pop(key, None)


@st.dialog("Choose how to begin", width="large")
def _render_case_study_setup() -> None:
    st.markdown('<div class="case-study-kicker">DPIA PRACTICE SESSION</div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="case-study-copy">Choose a starting point. You can begin with a blank DPIA or build a guided case study from selectable options.</p>',
        unsafe_allow_html=True,
    )

    blank_col, case_col = st.columns(2, gap="medium")
    with blank_col:
        with st.container(border=True):
            st.markdown("### Blank DPIA")
            st.caption("Open the Schedule 4 form without preconfigured practice answers.")
            if st.button("Start with a blank DPIA", key="entry_blank_card", use_container_width=True):
                st.session_state["case_study_entry_choice"] = "blank"
                st.session_state["case_study_setup_complete"] = True
                st.session_state.pop("case_study_generated_token", None)
                st.session_state.pop("case_study_auto_open", None)
                st.rerun()

    with case_col:
        with st.container(border=True):
            st.markdown("### Guided case study")
            st.caption("Choose a sector and processing details to generate sample responses.")
            if st.button("Configure a practice case study", key="entry_case_card", type="primary", use_container_width=True):
                st.session_state["case_study_entry_choice"] = "case_study"
                st.session_state["case_study_generated_token"] = None
                st.session_state.pop("case_study_auto_open", None)
                st.rerun()

    entry = st.session_state.get("case_study_entry_choice")
    if entry == "blank":
        st.info(
            "Answers stay in the active app session. A brief connection interruption may reconnect, "
            "but a full page refresh or expired session can clear answers. After opening the form, "
            "download a session recovery file from the controls at the end of the page."
        )
        return
    if entry != "case_study":
        return

    st.markdown("#### Scenario")
    sector = st.selectbox(
        "Sector",
        list(SECTOR_TEMPLATES),
        index=None,
        placeholder="Choose a sector",
        key="case_setup_sector",
        on_change=_reset_case_setup_choices,
    )
    if not sector:
        st.caption("Choose a sector to load the available organisation and processing options.")
        return

    options = SETUP_OPTIONS[sector]
    organisation_type = st.selectbox(
        "Organisation type", SECTOR_TEMPLATES[sector]["organisation_types"],
        index=None, placeholder="Choose an organisation type", key="case_setup_organisation_type",
    )
    purpose = st.selectbox(
        "Main processing purpose", options["purposes"],
        index=None, placeholder="Choose a purpose", key="case_setup_purpose",
    )

    with st.expander("People and data", expanded=True):
        data_subjects = st.multiselect("Data subjects", options["data_subjects"], key="case_setup_data_subjects")
        data_categories = st.multiselect("Personal-data categories", options["data_categories"], key="case_setup_data_categories")
        sensitive_data = st.selectbox("Sensitive or special-category data?", ["Yes", "No", "Unknown"], index=None, placeholder="Choose", key="case_setup_sensitive_data")
        financial_data = st.selectbox("Financial data involved?", ["Yes", "No", "Unknown"], index=None, placeholder="Choose", key="case_setup_financial_data")
        identity_data = st.selectbox("Identity data involved?", ["Yes", "No", "Unknown"], index=None, placeholder="Choose", key="case_setup_identity_data")
        processing_mode = st.selectbox("Processing mode", ["Automated", "Manual", "Both", "Unknown"], index=None, placeholder="Choose", key="case_setup_processing_mode")
        affected_people = st.selectbox("Approximate number of people affected", ["Under 1,000", "1,000–9,999", "10,000–99,999", "100,000 or more", "Unknown"], index=None, placeholder="Choose", key="case_setup_affected_people")
        profiling = st.selectbox("Profiling or automated decisions?", ["Yes", "No", "Unknown"], index=None, placeholder="Choose", key="case_setup_profiling")
        human_review = st.selectbox("Human review of decisions?", ["Yes", "No", "Unknown"], index=None, placeholder="Choose", key="case_setup_human_review")

    with st.expander("Operations and safeguards", expanded=False):
        data_sources = st.multiselect("Data sources", options["data_sources"], key="case_setup_data_sources")
        third_parties = st.multiselect("Processors or service providers", options["third_parties"], key="case_setup_third_parties")
        locations = st.selectbox("Storage and processing locations", options["locations"], index=None, placeholder="Choose", key="case_setup_locations")
        cross_border = st.selectbox("Cross-border transfer", ["Yes", "No", "Unknown"], index=None, placeholder="Choose", key="case_setup_cross_border")
        transfer_countries = []
        if cross_border in {"Yes", "Unknown"}:
            transfer_countries = st.multiselect("Transfer countries (if known)", options["transfer_countries"], key="case_setup_transfer_countries")
        retention = st.selectbox("Retention approach", options["retention"], index=None, placeholder="Choose", key="case_setup_retention")
        safeguards = st.multiselect("Safeguards in place or planned", options["safeguards"], key="case_setup_safeguards")

    with st.expander("Consultation and evidence", expanded=False):
        consultation = st.multiselect("Consultation status or participants", options["consultation"], key="case_setup_consultation")
        uncertainties = st.multiselect("Known uncertainties or evidence gaps", options["uncertainties"], key="case_setup_uncertainties")

    if st.button("Generate case study", type="primary", use_container_width=True):
        st.session_state.pop("case_study_generated_token", None)
        st.session_state.pop("case_study_auto_open", None)
        required = {
            "sector": sector, "organisation type": organisation_type, "processing purpose": purpose,
            "processing mode": processing_mode, "number affected": affected_people,
            "sensitive-data state": sensitive_data, "financial-data state": financial_data,
            "identity-data state": identity_data, "profiling state": profiling,
            "human-review state": human_review, "cross-border state": cross_border,
            "storage location": locations, "retention approach": retention,
        }
        missing = [label for label, value in required.items() if not value]
        if missing:
            st.error("Choose an option for: " + ", ".join(missing) + ".")
            return
        config = {
            "sector": sector, "organisation_type": organisation_type, "purpose": purpose,
            "processing_mode": processing_mode, "data_subjects": data_subjects,
            "data_categories": data_categories, "sensitive_data": sensitive_data,
            "financial_data": financial_data, "identity_data": identity_data,
            "affected_people": affected_people, "data_sources": data_sources,
            "profiling": profiling, "human_review": human_review, "third_parties": third_parties,
            "locations": locations, "cross_border": cross_border,
            "transfer_countries": transfer_countries, "retention": retention,
            "safeguards": safeguards, "consultation": consultation, "uncertainties": uncertainties,
        }
        st.session_state["case_study_setup_complete"] = True
        st.session_state["case_study_generated_token"] = encode_config(config)
        st.session_state["case_study_auto_open"] = True
        st.rerun()


if st.query_params.get("case_study"):
    case_config = decode_config(str(st.query_params.get("case_study")))
    if case_config is None:
        st.error("This case-study link is invalid or incomplete.")
        st.markdown('<a class="case-study-link" href="?blank=1">Open a blank DPIA</a>', unsafe_allow_html=True)
    else:
        _render_case_study_answers(case_config)
    st.stop()

if st.query_params.get("blank") == "1":
    st.session_state["case_study_setup_complete"] = True

if not st.session_state.get("case_study_setup_complete"):
    _render_case_study_setup()
    st.stop()


with st.sidebar:
    st.markdown('<h2 class="dpia-sidebar-title">Data Privacy Impact Assessment</h2>', unsafe_allow_html=True)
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
    left, middle, right = st.columns([0.07, 0.43, 0.50], gap=None, border=True)
    with middle:
        st.markdown('<div class="prompt"><strong>If data is transferred, what legal justification exists (e.g. contractual safeguard)?</strong></div>', unsafe_allow_html=True)
    with right:
        st.info("Not applicable because 02.06 is No.")
        st.text_area("Not applicable rationale", height=90, label_visibility="collapsed", key="Transfer legal justification rationale")
else:
    left, middle, right = st.columns([0.07, 0.43, 0.50], gap=None, border=True)
    with middle:
        st.markdown('<div class="prompt"><strong>If data is transferred, what legal justification exists (e.g. contractual safeguard)?</strong></div>', unsafe_allow_html=True)
    with right:
        st.caption("Select Yes, No, or Unknown above to determine whether this response applies.")

text_row("", "Considering the processing method and data types, what are the potential risks to data subjects (e.g. unauthorised access, discrimination)?", "Potential risks", height=130)
text_row("", "What specific types of data will be processed (e.g., names, email addresses, financial data)?", "Specific data types")

left, middle, right = st.columns([0.07, 0.43, 0.50], gap=None, border=True)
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
ratio_block("section-06a")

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
    '<div class="export-panel"><strong>Document outputs</strong><br>'
    'The blank templates and completed reports use the current session answers. No answers are saved outside this session.</div>',
    unsafe_allow_html=True,
)
if "schedule4_outputs" not in st.session_state:
    st.session_state["schedule4_outputs"] = {}

output_col1, output_col2 = st.columns(2, gap="medium")
with output_col1:
    if st.button("Prepare blank templates", use_container_width=True):
        st.session_state["schedule4_outputs"]["blank_docx"] = generate_docx({})
        st.session_state["schedule4_outputs"]["blank_pdf"] = generate_fillable_pdf({})
    if st.session_state["schedule4_outputs"].get("blank_docx"):
        st.download_button("Download blank Word template", st.session_state["schedule4_outputs"]["blank_docx"], "Data_Privacy_Impact_Assessment_blank.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", use_container_width=True)
    if st.session_state["schedule4_outputs"].get("blank_pdf"):
        st.download_button("Download fillable PDF template", st.session_state["schedule4_outputs"]["blank_pdf"], "Data_Privacy_Impact_Assessment_fillable.pdf", "application/pdf", use_container_width=True)
with output_col2:
    if st.button("Prepare completed reports", type="primary", use_container_width=True):
        report_values = build_report_values(st.session_state)
        st.session_state["schedule4_outputs"]["completed_docx"] = generate_docx(report_values)
        st.session_state["schedule4_outputs"]["completed_pdf"] = generate_pdf(report_values)
    if st.session_state["schedule4_outputs"].get("completed_docx"):
        st.download_button("Generate completed Word report", st.session_state["schedule4_outputs"]["completed_docx"], "Data_Privacy_Impact_Assessment.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", use_container_width=True)
    if st.session_state["schedule4_outputs"].get("completed_pdf"):
        st.download_button("Generate completed PDF report", st.session_state["schedule4_outputs"]["completed_pdf"], "Data_Privacy_Impact_Assessment.pdf", "application/pdf", use_container_width=True)


# Keep session tools at the very end of the main DPIA page, separate from report preparation and downloads.
with st.expander("Session and case-study actions", expanded=False):
    st.caption(
        "Save or restore this session, or open the generated practice case. "
        "Session answers remain in this browser session unless you download a recovery file."
    )
    if st.session_state.get("case_study_generated_token"):
        _case_study_link(
            st.session_state["case_study_generated_token"],
            auto_open=st.session_state.pop("case_study_auto_open", False),
        )
    st.download_button(
        "Download session recovery file",
        data=_session_backup_bytes(st.session_state),
        file_name="DPIA_session_recovery.json",
        mime="application/json",
        use_container_width=True,
    )
    with st.form("session_recovery_form", clear_on_submit=True):
        recovery_file = st.file_uploader("Upload a recovery file", type=["json"])
        restore_clicked = st.form_submit_button("Restore session answers", use_container_width=True)
    if restore_clicked:
        restored, restore_message = _restore_session_backup(recovery_file)
        if restored:
            st.success(restore_message)
            st.rerun()
        else:
            st.error(restore_message)
