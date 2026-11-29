"""Read and filter the approved Schedule 4 field catalogue."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from openpyxl import load_workbook


MAP_SHEET = "Question Map"
HEADER_ROW = 3
FIRST_DATA_ROW = 4


def load_question_map(path: Path) -> list[dict[str, Any]]:
    """Return Question Map rows as dictionaries, preserving stable Map IDs."""
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        sheet = workbook[MAP_SHEET]
        headers = [cell.value for cell in sheet[HEADER_ROW]]
        result = []
        for values in sheet.iter_rows(min_row=FIRST_DATA_ROW, values_only=True):
            if not values or not values[0]:
                continue
            row = dict(zip(headers, values))
            row["Map ID"] = str(row["Map ID"])
            row["Schedule 4 section / position"] = str(row["Schedule 4 section / position"])
            result.append(row)
        return result
    finally:
        workbook.close()


def visible_in_section(row: dict[str, Any], answers: dict[str, dict[str, Any]]) -> bool:
    """Apply explicit, review-approved conditions without hiding Schedule 4 sections."""
    map_id = row.get("Map ID")
    if map_id == "02.07":
        transfer_answer = answers.get("02.06", {}).get("value")
        return transfer_answer in {"Yes", "Unknown"}
    return True


def answerable_rows(rows: list[dict[str, Any]], section: str) -> list[dict[str, Any]]:
    return [
        row for row in rows
        if row.get("Schedule 4 section / position") == section
        and row.get("Suggested answer control") != "display instruction only"
    ]
