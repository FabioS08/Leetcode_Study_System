"""Styling for the data sheets (Problems, Review Log, Settings), matching the Guide / Dashboard palette.

Every function here only formats: it never changes values, so it is safe to re-run on a tracker with progress.
"""

from openpyxl.comments import Comment
from openpyxl.formatting.formatting import ConditionalFormattingList
from openpyxl.formatting.rule import CellIsRule, ColorScaleRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, Side
from openpyxl.styles.differential import DifferentialStyleList
from openpyxl.worksheet.cell_range import CellRange

from guide_sheet import BLUE, BOX, GREEN, GREY, NAVY, ORANGE, PURPLE, TEAL, TINT, cf_fill, fill
from tracker_core import (COL, COLUMNS, COMPANY_KEYS, FONT, LOG, LOG_COLUMNS, MAX_ROW, PROBLEMS, SETTINGS,
                          last_row, style_row)

HEADER_COLOR = {"ref": NAVY, "input": BLUE, "formula": "7F7F7F"}
TAB_COLORS = {"Guide": NAVY, "Dashboard": BLUE, PROBLEMS: GREEN, LOG: ORANGE, SETTINGS: GREY}
LEVEL_COLORS = ["C00000", "ED7D31", "BF8F00", "70AD47", "375623"]  # confidence 1..5, same as the Guide

# Conditional-format fonts set colour/bold/italic only: Excel's own files never put a name or size there.
GOOD = (cf_fill("C6EFCE"), Font(color="006100"))
NEUTRAL = (cf_fill("FFEB9C"), Font(color="9C5700"))
BAD = (cf_fill("FFC7CE"), Font(color="9C0006"))

HEADER_TIPS = {
    "id": "LeetCode problem number.",
    "title": "Click to open the problem on LeetCode.",
    "difficulty": "Easy / Medium / Hard.",
    "pattern": "Main technique (NeetCode roadmap). Change it if you classify the problem differently.",
    "topics": "LeetCode topic tags.",
    "lists": "Study lists that contain this problem. 'Top:' = most-asked by those companies (last 6 months).",
    "priority": "Formula. P1 = Blind 75 / Grind 75, P2 = NeetCode 150, P3 = company extras.",
    "companies": "Formula. How many of the 6 companies ask this problem.",
    "status": "Not Started / In Progress / Solved / Needs Redo.",
    "date_solved": "The first time you solved it. Ctrl + ; inserts today's date.",
    "how": "On my own / With hints / Saw solution. Be honest: it decides what to review.",
    "time": "Minutes until you had a working solution.",
    "tc": "Time complexity of your solution, e.g. O(n).",
    "sc": "Space complexity of your solution, e.g. O(1).",
    "confidence": "1 = no idea ... 5 = interview-ready. Sets how soon it comes back for review.",
    "reviews": "How many times you re-solved it after the first solve.",
    "last_reviewed": "Date of your last review. Ctrl + ; inserts today's date.",
    "next_review": "Formula. When to review next: latest date + interval x (1 + Reviews).",
    "flag": "Set Yes to force this problem into the due list.",
    "due": "Formula. Shows DUE when it is time to review.",
    "insight": "The one-line trick, in your own words. Read these before interviews.",
    "notes": "Edge cases you missed, bugs, what tripped you up.",
    "folder": "Your solution folder. Click to open it.",
    "slug": "Used by the scripts. Don't edit.",
}


def _tip(text):
    comment = Comment(text, "Tracker")
    comment.width, comment.height = 260, 70
    return comment


def _header(cell, color, size=10):
    cell.font = Font(name=FONT, size=size, bold=True, color="FFFFFF")
    cell.fill = fill(color)
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border = Border(left=Side(style="thin", color="FFFFFF"), right=Side(style="thin", color="FFFFFF"))


def _reset_cf(ws):
    ws.conditional_formatting = ConditionalFormattingList()


# --------------------------------------------------------------------------- Problems

def style_problems(wb):
    ws = wb[PROBLEMS]
    ws.sheet_properties.tabColor = TAB_COLORS[PROBLEMS]
    ws.sheet_view.zoomScale = 90
    ws.freeze_panes = "C2"
    ws.row_dimensions[1].height = 42
    for i, (key, _header_text, width, kind) in enumerate(COLUMNS, start=1):
        cell = ws.cell(row=1, column=i)
        _header(cell, HEADER_COLOR[kind])
        cell.comment = _tip(HEADER_TIPS.get(key) or f"How often {key} asks this problem, 0-100 (all time). "
                                                     "Blank = not tagged.")
        ws.column_dimensions[cell.column_letter].width = width
    ws.column_dimensions[COL["slug"]].hidden = True
    for r in range(2, last_row(ws) + 1):
        style_row(ws, r)

    c = COL
    rng = lambda key: f"{c[key]}2:{c[key]}{MAX_ROW}"  # noqa: E731
    _reset_cf(ws)
    for value, (f, font) in (("Easy", GOOD), ("Medium", NEUTRAL), ("Hard", BAD)):
        ws.conditional_formatting.add(rng("difficulty"), CellIsRule(operator="equal", formula=[f'"{value}"'],
                                                                     fill=f, font=font))
    for value, (f, font) in (("Solved", GOOD), ("In Progress", NEUTRAL), ("Needs Redo", BAD)):
        ws.conditional_formatting.add(rng("status"), CellIsRule(operator="equal", formula=[f'"{value}"'],
                                                                 fill=f, font=font))
    ws.conditional_formatting.add(rng("due"), CellIsRule(operator="equal", formula=['"DUE"'], fill=BAD[0],
                                                         font=Font(bold=True, color="9C0006")))
    for value, color in (("P1", "C00000"), ("P2", ORANGE), ("P3", GREY)):
        ws.conditional_formatting.add(rng("priority"), CellIsRule(operator="equal", formula=[f'"{value}"'],
                                                                  font=Font(bold=True, color=color)))
    ws.conditional_formatting.add(
        f"{c[COMPANY_KEYS[0]]}2:{c[COMPANY_KEYS[-1]]}{MAX_ROW}",
        ColorScaleRule(start_type="num", start_value=0, start_color="FFFFFF",
                       end_type="num", end_value=100, end_color="F4B183"))
    ws.conditional_formatting.add(
        rng("confidence"),
        ColorScaleRule(start_type="num", start_value=1, start_color="F8696B",
                       mid_type="num", mid_value=3, mid_color="FFEB84",
                       end_type="num", end_value=5, end_color="63BE7B"))
    ws.conditional_formatting.add(rng("flag"), CellIsRule(operator="equal", formula=['"Yes"'],
                                                          fill=cf_fill(TINT[PURPLE]),
                                                          font=Font(bold=True, color=PURPLE)))
    # ID + title tinted green once solved, so progress shows while scrolling
    ws.conditional_formatting.add(
        f"A2:{c['title']}{MAX_ROW}",
        FormulaRule(formula=[f'${c["status"]}2="Solved"'], fill=cf_fill(TINT[GREEN])))


# --------------------------------------------------------------------------- Review Log

def style_log(wb):
    ws = wb[LOG]
    ws.sheet_properties.tabColor = TAB_COLORS[LOG]
    ws.sheet_view.zoomScale = 90
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:G{MAX_ROW}"
    ws.row_dimensions[1].height = 30
    tips = ["When it happened.", "LeetCode problem number.", "Formula: looked up from the Problems sheet.",
            "Solve = first time, Review = a later re-solve.", "Your confidence after that attempt (1-5).",
            "Minutes it took.", "What you noticed or forgot."]
    for i, ((_name, width), tip) in enumerate(zip(LOG_COLUMNS, tips), start=1):
        cell = ws.cell(row=1, column=i)
        _header(cell, ORANGE if i in (1, 4) else NAVY)
        cell.comment = _tip(tip)
        ws.column_dimensions[cell.column_letter].width = width
    for r in range(2, last_row(ws) + 1):
        for col in "ABCDEFG":
            cell = ws[f"{col}{r}"]
            cell.font = Font(name=FONT, size=10)
            cell.border = BOX
            cell.alignment = Alignment(vertical="top", wrap_text=col == "G",
                                       horizontal="left" if col in "CG" else "center")
        ws[f"A{r}"].number_format = "yyyy-mm-dd"

    _reset_cf(ws)
    types = f"D2:D{MAX_ROW}"
    ws.conditional_formatting.add(types, CellIsRule(operator="equal", formula=['"Solve"'], fill=cf_fill(TINT[GREEN]),
                                                    font=Font(bold=True, color="375623")))
    ws.conditional_formatting.add(types, CellIsRule(operator="equal", formula=['"Review"'],
                                                    fill=cf_fill(TINT[ORANGE]),
                                                    font=Font(bold=True, color="843C0C")))
    ws.conditional_formatting.add(
        f"E2:E{MAX_ROW}",
        ColorScaleRule(start_type="num", start_value=1, start_color="F8696B",
                       mid_type="num", mid_value=3, mid_color="FFEB84",
                       end_type="num", end_value=5, end_color="63BE7B"))


# --------------------------------------------------------------------------- Settings

def _merge(ws, ref):
    """Merge ref, first removing any merged range that overlaps it (overlaps make Excel 'repair' the file)."""
    target = CellRange(ref)
    for merged in list(ws.merged_cells.ranges):
        if str(merged) != ref and not merged.isdisjoint(target):
            ws.unmerge_cells(str(merged))
    if ref not in {str(m) for m in ws.merged_cells.ranges}:
        ws.merge_cells(ref)


def style_settings(wb):
    """Formats Settings around its fixed cells: A5:B9 + B11 (intervals) and E4:I.. (dropdown lists)."""
    ws = wb[SETTINGS]
    ws.sheet_properties.tabColor = TAB_COLORS[SETTINGS]
    ws.sheet_view.showGridLines = False
    for col, width in zip("ABCDEFGHIJ", (20, 20, 46, 4, 13, 14, 15, 23, 9, 4)):
        ws.column_dimensions[col].width = width

    _merge(ws, "A1:I1")
    ws["A1"] = "Settings"
    ws["A1"].font = Font(name=FONT, size=20, bold=True, color="FFFFFF")
    ws["A1"].alignment = Alignment(vertical="center", indent=1)
    _merge(ws, "A2:I2")
    ws["A2"] = "Tune the review schedule. Blue numbers are editable; the lists on the right feed the dropdowns."
    ws["A2"].font = Font(name=FONT, size=11, italic=True, color="FFFFFF")
    ws["A2"].alignment = Alignment(vertical="center", indent=1)
    for col in "ABCDEFGHI":
        ws[f"{col}1"].fill = fill(NAVY)
        ws[f"{col}2"].fill = fill(BLUE)
    ws.row_dimensions[1].height = 36
    ws.row_dimensions[2].height = 22
    ws.row_dimensions[3].height = 30

    for ref, text, color in (("A3:C3", "Spaced repetition", NAVY), ("E3:I3", "Dropdown lists", TEAL)):
        _merge(ws, ref)
        first = ws[ref.split(":")[0]]
        first.value = text
        first.font = Font(name=FONT, size=13, bold=True, color=color)
        first.alignment = Alignment(vertical="bottom")
        start, end = ref.split(":")
        for col in "ABCDEFGHI"["ABCDEFGHI".index(start[0]):"ABCDEFGHI".index(end[0]) + 1]:
            ws[f"{col}3"].border = Border(bottom=Side(style="medium", color=color))

    # Intervals table
    for col in "ABC":
        _header(ws[f"{col}4"], NAVY)
    ws.row_dimensions[4].height = 22
    for i, r in enumerate(range(5, 10)):
        ws[f"A{r}"].font = Font(name=FONT, size=11, bold=True, color="FFFFFF")
        ws[f"A{r}"].fill = fill(LEVEL_COLORS[i])
        ws[f"A{r}"].alignment = Alignment(horizontal="center", vertical="center")
        ws[f"C{r}"].font = Font(name=FONT, size=10, color="262626")
        ws[f"C{r}"].alignment = Alignment(vertical="center", indent=1)
        ws.row_dimensions[r].height = 20
    for ref in ("B5", "B6", "B7", "B8", "B9", "B11"):
        ws[ref].font = Font(name=FONT, size=11, bold=True, color="0000FF")
        ws[ref].fill = fill(TINT[BLUE])
        ws[ref].alignment = Alignment(horizontal="center", vertical="center")
    for r in list(range(5, 10)) + [11]:
        for col in "ABC" if r != 11 else "AB":
            ws[f"{col}{r}"].border = BOX
    ws["A11"].font = Font(name=FONT, size=10, bold=True, color="262626")
    ws["A11"].alignment = Alignment(vertical="center", indent=1)
    ws["C11"] = "Used when Confidence is left empty."
    ws["C11"].font = Font(name=FONT, size=9, italic=True, color=GREY)
    ws["C11"].alignment = Alignment(vertical="center", indent=1)
    ws.row_dimensions[11].height = 20

    _merge(ws, "A13:C15")
    ws["A13"] = ("Next Review = latest of (Date Solved, Last Reviewed) + Base interval x (1 + Reviews).\n"
                 "Each review you log pushes the next one further out: a confidence-5 problem reviewed twice "
                 "comes back after 30 x 3 = 90 days.")
    ws["A13"].font = Font(name=FONT, size=10, italic=True, color="1F4E79")
    ws["A13"].alignment = Alignment(wrap_text=True, vertical="top", indent=1)
    for r in (13, 14, 15):
        ws.row_dimensions[r].height = 18
        for col in "ABC":
            ws[f"{col}{r}"].fill = fill(TINT[BLUE])

    # Dropdown lists
    for col in "EFGHI":
        _header(ws[f"{col}4"], TEAL)
        r = 5
        while ws[f"{col}{r}"].value not in (None, ""):
            cell = ws[f"{col}{r}"]
            cell.font = Font(name=FONT, size=10, color="262626")
            cell.fill = fill(TINT[TEAL] if r % 2 else "FFFFFF")
            cell.border = BOX
            cell.alignment = Alignment(vertical="center", indent=1)
            r += 1
    _merge(ws, "A17:C18")
    ws["A17"] = ("To add a pattern, type it below the last one in the Pattern list (column H): the dropdown "
                 "picks it up the next time a tracker command saves the file.")
    ws["A17"].font = Font(name=FONT, size=9, italic=True, color=GREY)
    ws["A17"].alignment = Alignment(wrap_text=True, vertical="top", indent=1)


def style_data_sheets(wb):
    # Every conditional format is regenerated (Guide/Dashboard rebuilt, Problems/Log reset), so drop the old
    # differential styles instead of letting stale ones pile up in styles.xml on each rebuild.
    wb._differential_styles = DifferentialStyleList()
    style_problems(wb)
    style_log(wb)
    style_settings(wb)
    for name, color in TAB_COLORS.items():
        if name in wb.sheetnames:
            wb[name].sheet_properties.tabColor = color
