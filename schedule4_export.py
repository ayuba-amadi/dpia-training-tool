"""Schedule 4 training-draft DOCX and PDF generation.

Outputs are generated in memory from current Streamlit session state. No answers
are written to disk or transmitted.
"""
from __future__ import annotations

from html import unescape
import re
import textwrap
from io import BytesIO
from typing import Any

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import LongTable, PageBreak, Paragraph, SimpleDocTemplate, Spacer, TableStyle


GREEN = "176B52"
PALE = "F0F8DD"
YELLOW = "F7F1C9"
INK = "17212B"
LINE = "6F8D79"


def _plain(value: Any) -> str:
    if value is None:
        return ""
    text = str(value)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = re.sub(r"</p\s*>", "\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    return unescape(text).strip()


def _response_lines(text: str, width: int = 82) -> int:
    return sum(max(1, len(textwrap.wrap(part, width=width, break_long_words=True))) for part in text.splitlines())


def _state_value(item: dict[str, Any], state: dict[str, Any]) -> str:
    kind = item.get("kind")
    if kind == "assessment":
        answer = _plain(state.get(item["key"] + ".assessment", ""))
        ratio = _plain(state.get(item["key"] + ".ratio", ""))
        item["_answer"] = answer
        item["_ratio"] = ratio
        return answer
    if kind == "choice_details":
        choice = _plain(state.get(item.get("key"), ""))
        details = _plain(state.get(item.get("details_key"), ""))
        return "\n".join(part for part in (choice, details) if part)
    if kind == "status":
        message = _plain(item.get("message", ""))
        return message if "Not applicable" in message else ""
    if kind == "status_details":
        message = _plain(item.get("message", ""))
        rationale = _plain(state.get(item.get("key", ""), ""))
        return "\n".join(part for part in (message, rationale) if part)
    value = state.get(item.get("key", ""), "")
    if isinstance(value, list):
        rows = []
        for row in value:
            if isinstance(row, dict):
                parts = [f"{_plain(k)}: {_plain(v)}" for k, v in row.items() if _plain(v)]
                if parts:
                    rows.append("; ".join(parts))
            elif _plain(row):
                rows.append(_plain(row))
        return "\n".join(rows)
    if isinstance(value, dict):
        return "\n".join(f"{_plain(k)}: {_plain(v)}" for k, v in value.items() if _plain(v))
    return _plain(value)


def _docx_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def _docx_cell_borders(cell, color: str = LINE, size: str = "12") -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = "w:" + edge
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def _docx_cell_margins(cell, top=90, start=105, bottom=90, end=105) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn("w:" + margin))
        if node is None:
            node = OxmlElement("w:" + margin)
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def _docx_set_cell_text(cell, value: str, *, bold=False, color=INK, align=None, justify=False, size=10.5):
    cell.text = ""
    paragraphs = value.split("\n") if value else [""]
    for paragraph_text in paragraphs:
        p = cell.add_paragraph() if cell.paragraphs[0].text else cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(3)
        if align is not None:
            p.alignment = align
        elif justify:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(paragraph_text)
        run.bold = bold
        run.font.name = "Arial"
        run.font.size = Pt(size)
        run.font.color.rgb = RGBColor.from_string(color)


def _docx_add_row(table, cells, *, fill=None, bold=False, center_first=False, justify_response=False):
    row = table.add_row()
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    for idx, (cell, value) in enumerate(zip(row.cells, cells)):
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER if (center_first and idx == 0) else WD_CELL_VERTICAL_ALIGNMENT.TOP
        _docx_cell_borders(cell)
        _docx_cell_margins(cell)
        if fill:
            _docx_cell_shading(cell, fill)
        _docx_set_cell_text(
            cell, value, bold=bold and idx < 2,
            align=WD_ALIGN_PARAGRAPH.CENTER if center_first and idx == 0 else None,
            justify=justify_response and idx == 2 and _response_lines(value) > 2,
        )
    return row


def generate_docx(sections: list[dict[str, Any]], state: dict[str, Any]) -> bytes:
    document = Document()
    section = document.sections[0]
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width = Inches(11.69)
    section.page_height = Inches(8.27)
    section.top_margin = Inches(.45)
    section.bottom_margin = Inches(.5)
    section.left_margin = Inches(.42)
    section.right_margin = Inches(.42)

    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(5)
    r = title.add_run("Data Privacy Impact Assessment")
    r.bold = True
    r.font.name = "Arial"
    r.font.size = Pt(16)
    r.font.color.rgb = RGBColor.from_string(GREEN)

    disclaimer = document.add_paragraph()
    disclaimer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    disclaimer.paragraph_format.space_after = Pt(10)
    r = disclaimer.add_run("TRAINING DRAFT — Not an official NDPC form, filing, determination, or certified-DPO approval.")
    r.bold = True
    r.font.name = "Arial"
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor.from_string(INK)

    widths = [Inches(.72), Inches(4.35), Inches(5.75)]
    for section_index, part in enumerate(sections):
        table = document.add_table(rows=0, cols=3)
        table.autofit = False
        for col, width in zip(table.columns, widths):
            col.width = width

        heading = table.add_row()
        heading._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
        for idx, cell in enumerate(heading.cells):
            _docx_cell_borders(cell, color=GREEN, size="14")
            _docx_cell_margins(cell, top=105, start=105, bottom=105, end=105)
            _docx_cell_shading(cell, GREEN)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            label = part.get("number", "") if idx == 0 else (part.get("heading", "") if idx == 1 else "")
            _docx_set_cell_text(
                cell, label, bold=True, color="FFFFFF",
                align=WD_ALIGN_PARAGRAPH.CENTER, size=11,
            )
        heading.cells[1].merge(heading.cells[2])

        colhead = table.add_row()
        colhead._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
        for cell, label in zip(colhead.cells, ("S/N", "WHAT TO NOTE", "MATERIAL INFORMATION")):
            _docx_cell_borders(cell, color=LINE, size="14")
            _docx_cell_margins(cell, top=95, start=100, bottom=95, end=100)
            _docx_cell_shading(cell, PALE)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            _docx_set_cell_text(cell, label, bold=True, color=GREEN, align=WD_ALIGN_PARAGRAPH.CENTER, size=10)

        for item in part.get("rows", []):
            kind = item.get("kind", "text")
            if kind == "assessment":
                instruction = _plain(item.get("instruction", ""))
                row = table.add_row()
                row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
                merged = row.cells[0].merge(row.cells[1]).merge(row.cells[2])
                _docx_cell_borders(merged, color=LINE, size="14")
                _docx_cell_margins(merged, top=95, start=110, bottom=95, end=110)
                _docx_cell_shading(merged, YELLOW)
                _docx_set_cell_text(merged, "ASSESSMENT\n" + instruction, bold=False, size=10)
                merged.paragraphs[0].runs[0].bold = True
                merged.paragraphs[0].runs[0].font.color.rgb = RGBColor.from_string(GREEN)

                answer = _state_value(item, state)
                _docx_add_row(table, ["", "Assessment response", answer], center_first=True, justify_response=True)
                ratio = _plain(state.get(item["key"] + ".ratio", ""))
                _docx_add_row(table, ["", "RATIO (If applicable)", ratio], center_first=True)
                continue

            answer = _state_value(item, state)
            prompt = _plain(item.get("prompt", ""))
            sn = _plain(item.get("number", ""))
            _docx_add_row(
                table, [sn, prompt, answer],
                center_first=True,
                justify_response=_response_lines(answer) > 2,
            )

        if section_index < len(sections) - 1:
            document.add_paragraph().paragraph_format.space_after = Pt(2)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run("DPIA Demo | Training draft only")
    run.font.name = "Arial"
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor.from_string("52606D")

    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def _pdf_paragraph(text: str, style: ParagraphStyle):
    safe = (text or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    safe = safe.replace("\n", "<br/>")
    if _response_lines(text) > 2:
        style = ParagraphStyle(name=style.name + "Justified", parent=style, alignment=TA_JUSTIFY)
    return Paragraph(safe or "&#160;", style)


def generate_pdf(sections: list[dict[str, Any]], state: dict[str, Any]) -> bytes:
    buffer = BytesIO()
    page = landscape(A4)
    doc = SimpleDocTemplate(
        buffer, pagesize=page,
        leftMargin=12 * mm, rightMargin=12 * mm,
        topMargin=14 * mm, bottomMargin=15 * mm,
        title="Data Privacy Impact Assessment — Training Draft",
        author="DPIA Demo",
    )
    base = getSampleStyleSheet()
    title_style = ParagraphStyle("DPIATitle", parent=base["Title"], fontName="Helvetica-Bold", fontSize=16, leading=19, textColor=colors.HexColor("#" + GREEN), alignment=TA_CENTER, spaceAfter=5)
    intro_style = ParagraphStyle("DPIAIntro", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=8.5, leading=11, textColor=colors.HexColor("#" + INK), alignment=TA_CENTER, spaceAfter=10)
    head_style = ParagraphStyle("DPIAHead", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=9, leading=11, textColor=colors.white, alignment=TA_CENTER)
    col_style = ParagraphStyle("DPIACol", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=8.5, leading=10, textColor=colors.HexColor("#" + GREEN), alignment=TA_CENTER)
    body_style = ParagraphStyle("DPIABody", parent=base["BodyText"], fontName="Helvetica", fontSize=8.5, leading=11, textColor=colors.HexColor("#" + INK), alignment=TA_LEFT, splitLongWords=1)
    prompt_style = ParagraphStyle("DPIAPrompt", parent=body_style, fontSize=8.5, leading=11)
    assess_style = ParagraphStyle("DPIAAssessment", parent=body_style, fontName="Helvetica-Bold", textColor=colors.HexColor("#" + GREEN), fontSize=8.2, leading=10.5)
    story = [
        _pdf_paragraph("Data Privacy Impact Assessment", title_style),
        _pdf_paragraph("TRAINING DRAFT — Not an official NDPC form, filing, determination, or certified-DPO approval.", intro_style),
    ]
    available_width = page[0] - 24 * mm
    widths = [available_width * .07, available_width * .43, available_width * .50]
    for part in sections:
        data = [
            [_pdf_paragraph(_plain(part.get("number", "")), head_style),
             _pdf_paragraph(_plain(part.get("heading", "")), head_style), ""],
            [_pdf_paragraph("S/N", col_style), _pdf_paragraph("WHAT TO NOTE", col_style), _pdf_paragraph("MATERIAL INFORMATION", col_style)],
        ]
        spans = [("SPAN", (1, 0), (2, 0))]
        assessment_rows = []
        for item in part.get("rows", []):
            kind = item.get("kind", "text")
            if kind == "assessment":
                instruction = _plain(item.get("instruction", ""))
                row_index = len(data)
                data.append([_pdf_paragraph("ASSESSMENT\n" + instruction, assess_style), "", ""])
                assessment_rows.append(row_index)
                spans.append(("SPAN", (0, row_index), (2, row_index)))
                answer = _state_value(item, state)
                data.append(["", _pdf_paragraph("Assessment response", prompt_style), _pdf_paragraph(answer, body_style)])
                ratio = _plain(state.get(item["key"] + ".ratio", ""))
                data.append(["", _pdf_paragraph("RATIO (If applicable)", prompt_style), _pdf_paragraph(ratio, body_style)])
                continue
            data.append([
                _pdf_paragraph(_plain(item.get("number", "")), col_style),
                _pdf_paragraph(_plain(item.get("prompt", "")), prompt_style),
                _pdf_paragraph(_state_value(item, state), body_style),
            ])
        tbl = LongTable(data, colWidths=widths, repeatRows=2, hAlign="LEFT", splitByRow=1)
        style = [
            ("GRID", (0, 0), (-1, -1), 1.15, colors.HexColor("#" + LINE)),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#" + GREEN)),
            ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#" + PALE)),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ALIGN", (0, 0), (0, -1), "CENTER"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("BACKGROUND", (0, 2), (-1, -1), colors.white),
            ("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#" + GREEN)),
        ] + spans
        for idx in assessment_rows:
            style.append(("BACKGROUND", (0, idx), (-1, idx), colors.HexColor("#" + YELLOW)))
        tbl.setStyle(TableStyle(style))
        story.extend([tbl, Spacer(1, 5)])
    def page_footer(canvas, _doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 7)
        canvas.setFillColor(colors.HexColor("#52606D"))
        canvas.drawCentredString(page[0] / 2, 7 * mm, f"DPIA Demo — Training draft only | Page {_doc.page}")
        canvas.restoreState()
    doc.build(story, onFirstPage=page_footer, onLaterPages=page_footer)
    return buffer.getvalue()
