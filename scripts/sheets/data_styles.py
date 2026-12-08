from __future__ import annotations

from workbook import BLUE, BOX, COL, COLUMNS, COMPANY_KEYS, DASHBOARD, DEFAULT_INTERVAL_ROW, DROPDOWN_FIRST_ROW,                    \
                      DROPDOWNS, FONT, GREEN, GREY, GUIDE, HEADER_COLOR, INTERVAL_ROWS, LEVEL_COLORS, LOG, LOG_COLUMNS,             \
                      MAX_ROW, NAVY, ORANGE, PROBLEMS, PURPLE, SETTINGS, SETTINGS_HEADER_ROW, TEAL, TINT, cf_fill,                  \
                      column_range, fill, last_row, style_log_row, style_problem_row

from openpyxl.formatting.rule import CellIsRule, ColorScaleRule, FormulaRule, Rule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.formatting.formatting import ConditionalFormattingList
from openpyxl.styles.differential import DifferentialStyleList
from openpyxl.worksheet.cell_range import CellRange
from openpyxl.worksheet.worksheet import Worksheet
from openpyxl.utils import get_column_letter
from openpyxl.comments import Comment
from openpyxl.cell.cell import Cell
from openpyxl import Workbook

from typing import cast

TAB_COLORS = {GUIDE: NAVY, DASHBOARD: BLUE, PROBLEMS: GREEN, LOG: ORANGE, SETTINGS: GREY}

# Conditional-format fonts set colour/bold/italic only: Excel's own files never put a name or size there.
GOOD = (cf_fill("C6EFCE"), Font(color = "006100"))
NEUTRAL = (cf_fill("FFEB9C"), Font(color = "9C5700"))
BAD = (cf_fill("FFC7CE"), Font(color = "9C0006"))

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
                    "slug": "Used by the scripts. Don't edit."
                }
LOG_TIPS = ["When it happened.", "LeetCode problem number.", "Formula: looked up from the Problems sheet.", "Solve = first time, Review = a later re-solve.", 
            "Your confidence after that attempt (1-5).", "Minutes it took.", "What you noticed or forgot."]
SETTINGS_WIDTHS = (20, 20, 46, 4, 13, 14, 15, 23, 9, 4)  # columns A..J


def _tip(text: str) -> Comment:

    '''
    Header comment shown on hover.

    Parameters
    ----------
    text : str
        The comment text.

    Returns
    -------
    Comment
        The sized comment.
    '''
    
    comment = Comment(text, "Tracker")
    comment.width, comment.height = 260, 70
    
    return comment


def _style_problem_headers(ws: Worksheet) -> None:

    '''
    Colour each header by column kind, add its tip and set the column width.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.

    Returns
    -------
    None
    '''

    for i, (key, _header_text, width, kind) in enumerate(COLUMNS, start = 1):
        
        cell = cast(Cell, ws.cell(row=1, column=i))
        _header(cell, HEADER_COLOR[kind])
        cell.comment = _tip(HEADER_TIPS.get(key) or f"How often {key} asks this problem, 0-100 (all time). Blank = not tagged.")
        ws.column_dimensions[get_column_letter(i)].width = width


def _reset_cf(ws: Worksheet) -> None:

    '''
    Remove every conditional format of a sheet.

    Parameters
    ----------
    ws : Worksheet
        The sheet.

    Returns
    -------
    None
    '''
    
    ws.conditional_formatting = ConditionalFormattingList()


def _equal_rule(value: str, fill_style: PatternFill | None = None, font: Font | None = None) -> Rule:

    '''
    Conditional format applied when a cell equals a text.

    Parameters
    ----------
    value : str
        The text to match.
    fill_style : PatternFill or None
        The fill to apply.
    font : Font or None
        The font to apply.

    Returns
    -------
    Rule
        The rule.
    '''

    return CellIsRule(operator = "equal", formula = [f'"{value}"'], fill = fill_style, font = font)


def _add_value_formats(ws: Worksheet) -> None:

    '''
    Colour Difficulty, Status, Review Due and Priority by value.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.

    Returns
    -------
    None
    '''
    
    cf = ws.conditional_formatting
    
    for value, (fill_style, font) in (("Easy", GOOD), ("Medium", NEUTRAL), ("Hard", BAD)):
        cf.add(column_range("difficulty"), _equal_rule(value, fill_style, font))
    
    for value, (fill_style, font) in (("Solved", GOOD), ("In Progress", NEUTRAL), ("Needs Redo", BAD)):
        cf.add(column_range("status"), _equal_rule(value, fill_style, font))
    
    cf.add(column_range("due"), _equal_rule("DUE", BAD[0], Font(bold = True, color = "9C0006")))
    
    for value, color in (("P1", "C00000"), ("P2", ORANGE), ("P3", GREY)):
        cf.add(column_range("priority"), _equal_rule(value, font = Font(bold = True, color = color)))


def _add_scale_formats(ws: Worksheet) -> None:

    '''
    Colour scales for the company frequencies (0-100) and the confidence (1-5).

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.

    Returns
    -------
    None
    '''
    
    ws.conditional_formatting.add(
                                    f"{COL[COMPANY_KEYS[0]]}2:{COL[COMPANY_KEYS[-1]]}{MAX_ROW}",
                                    ColorScaleRule(start_type = "num", start_value = 0, start_color = "FFFFFF", end_type = "num", end_value = 100, end_color = "F4B183")
                                )
    ws.conditional_formatting.add(column_range("confidence"), _confidence_scale())


def _add_flag_and_solved_formats(ws: Worksheet) -> None:

    '''
    Highlight flagged problems, and tint ID + title green once solved so progress shows while scrolling.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.

    Returns
    -------
    None
    '''

    ws.conditional_formatting.add(column_range("flag"), _equal_rule("Yes", cf_fill(TINT[PURPLE]), Font(bold = True, color = PURPLE)))
    ws.conditional_formatting.add(
                                    f"A2:{COL['title']}{MAX_ROW}",
                                    FormulaRule(formula=[f'${COL["status"]}2="Solved"'], fill = cf_fill(TINT[GREEN]))
                                )


def style_problems(wb: Workbook) -> None:

    '''
    Style the Problems sheet: headers with tips, column widths, every row and the conditional formats.

    Parameters
    ----------
    wb : Workbook
        The tracker.

    Returns
    -------
    None
    '''

    ws = wb[PROBLEMS]
    ws.sheet_properties.tabColor = TAB_COLORS[PROBLEMS]
    ws.sheet_view.zoomScale = 90
    ws.freeze_panes = "C2"
    ws.row_dimensions[1].height = 42
    _style_problem_headers(ws)
    ws.column_dimensions[COL["slug"]].hidden = True
    
    for r in range(2, last_row(ws) + 1):
        style_problem_row(ws, r)
    
    _reset_cf(ws)
    _add_value_formats(ws)
    _add_scale_formats(ws)
    _add_flag_and_solved_formats(ws)


def _header(cell: Cell, color: str) -> None:

    '''
    Style a header cell: bold white text on a coloured background.

    Parameters
    ----------
    cell : Cell
        The header cell.
    color : str
        The background colour.

    Returns
    -------
    None
    '''
    
    cell.font = Font(name = FONT, size = 10, bold = True, color = "FFFFFF")
    cell.fill = fill(color)
    cell.alignment = Alignment(horizontal = "center", vertical = "center", wrap_text = True)
    cell.border = Border(left=Side(style = "thin", color = "FFFFFF"), right = Side(style = "thin", color = "FFFFFF"))


def _style_log_headers(ws: Worksheet) -> None:

    '''
    Colour each header (Date and Type stand out), add its tip and set the column width.

    Parameters
    ----------
    ws : Worksheet
        The Review Log sheet.

    Returns
    -------
    None
    '''
    
    for i, ((_name, width), tip) in enumerate(zip(LOG_COLUMNS, LOG_TIPS), start = 1):
    
        cell = cast(Cell, ws.cell(row = 1, column = i))
        _header(cell, ORANGE if i in (1, 4) else NAVY)
        cell.comment = _tip(tip)
        ws.column_dimensions[get_column_letter(i)].width = width


def _confidence_scale() -> Rule:

    '''
    Red-yellow-green colour scale for confidence values 1..5.

    Returns
    -------
    ColorScaleRule
        The rule.
    '''
    
    return ColorScaleRule(start_type = "num", start_value = 1, start_color = "F8696B",
                          mid_type = "num", mid_value = 3, mid_color = "FFEB84",
                          end_type = "num", end_value = 5, end_color = "63BE7B")


def _add_log_formats(ws: Worksheet) -> None:

    '''
    Colour the Type column by Solve / Review and the Confidence column on a scale.

    Parameters
    ----------
    ws : Worksheet
        The Review Log sheet.

    Returns
    -------
    None
    '''
    
    _reset_cf(ws)
    types = f"D2:D{MAX_ROW}"
    ws.conditional_formatting.add(types, _equal_rule("Solve", cf_fill(TINT[GREEN]), Font(bold = True, color = "375623")))
    ws.conditional_formatting.add(types, _equal_rule("Review", cf_fill(TINT[ORANGE]), Font(bold = True, color = "843C0C")))
    ws.conditional_formatting.add(f"E2:E{MAX_ROW}", _confidence_scale())


def style_log(wb: Workbook) -> None:

    '''
    Style the Review Log sheet: headers with tips, column widths, every row and the conditional formats.

    Parameters
    ----------
    wb : Workbook
        The tracker.

    Returns
    -------
    None
    '''

    ws = wb[LOG]
    ws.sheet_properties.tabColor = TAB_COLORS[LOG]
    ws.sheet_view.zoomScale = 90
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(LOG_COLUMNS))}{MAX_ROW}"
    ws.row_dimensions[1].height = 30
    _style_log_headers(ws)

    for r in range(2, last_row(ws) + 1):
        style_log_row(ws, r)
    
    _add_log_formats(ws)


def style_data_sheets(wb: Workbook) -> None:

    '''
    Restyle Problems, Review Log and Settings and colour every sheet tab.

    Every conditional format is regenerated (Guide/Dashboard rebuilt, Problems/Log reset), so the old differential
    styles are dropped instead of letting stale ones pile up in styles.xml on each rebuild.

    Parameters
    ----------
    wb : Workbook
        The tracker.

    Returns
    -------
    None
    '''

    wb._differential_styles = DifferentialStyleList()  # pyright: ignore[reportAttributeAccessIssue]
    style_problems(wb)
    style_log(wb)
    style_settings(wb)

    for name, color in TAB_COLORS.items():
        if name in wb.sheetnames:
            wb[name].sheet_properties.tabColor = color


def _merge(ws: Worksheet, ref: str) -> None:

    '''
    Merge a range, first removing any merged range that overlaps it (overlaps make Excel 'repair' the file).

    Parameters
    ----------
    ws : Worksheet
        The sheet.

    ref : str
        The range to merge, e.g. "A1:I1".

    Returns
    -------
    None
    '''

    target = CellRange(ref)
    
    for merged in list(ws.merged_cells.ranges):
        if str(merged) != ref and not merged.isdisjoint(target):
            ws.unmerge_cells(str(merged))
    
    if ref not in {str(m) for m in ws.merged_cells.ranges}:
        ws.merge_cells(ref)


def _merged_text(ws: Worksheet, ref: str, text: str, font: Font, alignment: Alignment) -> Cell:

    '''
    Merge a range and write a styled text in it.

    Parameters
    ----------
    ws : Worksheet
        The sheet.
    
    ref : str
        The range to merge.
    
    text : str
        The text.
    
    font : Font
        The font.
    
    alignment : Alignment
        The alignment.

    Returns
    -------
    Cell
        The top-left cell.
    '''
    
    _merge(ws, ref)
    cell = ws[ref.split(":")[0]]
    cell.value = text
    cell.font = font
    cell.alignment = alignment
    
    return cell


def _settings_banner(ws: Worksheet) -> None:
    
    '''
    Title and subtitle bars across A..I.

    Parameters
    ----------
    ws : Worksheet
        The Settings sheet.

    Returns
    -------
    None
    '''
    
    _merged_text(ws, "A1:I1", "Settings", Font(name = FONT, size = 20, bold = True, color = "FFFFFF"), Alignment(vertical = "center", indent = 1))
    _merged_text(ws, "A2:I2", "Tune the review schedule. Blue numbers are editable; the lists on the right feed the dropdowns.",
                 Font(name = FONT, size = 11, italic = True, color = "FFFFFF"), Alignment(vertical = "center", indent = 1))
    
    for col in "ABCDEFGHI":
        ws[f"{col}1"].fill = fill(NAVY)
        ws[f"{col}2"].fill = fill(BLUE)
    
    ws.row_dimensions[1].height = 36
    ws.row_dimensions[2].height = 22
    ws.row_dimensions[3].height = 30


def _settings_section_titles(ws: Worksheet) -> None:

    '''
    Underlined titles above the intervals and the dropdown lists.

    Parameters
    ----------
    ws : Worksheet
        The Settings sheet.

    Returns
    -------
    None
    '''

    for ref, text, color in (("A3:C3", "Spaced repetition", NAVY), ("E3:I3", "Dropdown lists", TEAL)):

        _merged_text(ws, ref, text, Font(name = FONT, size = 13, bold = True, color = color), Alignment(vertical = "bottom"))
        cells = CellRange(ref)

        for i in range(cells.min_col, cells.max_col + 1):
            ws[f"{get_column_letter(i)}3"].border = Border(bottom=Side(style = "medium", color = color))


def _interval_rows(ws: Worksheet) -> None:

    '''
    Header and rows of the intervals table, each confidence level in its colour.

    Parameters
    ----------
    ws : Worksheet
        The Settings sheet.

    Returns
    -------
    None
    '''

    for col in "ABC":
        _header(ws[f"{col}{SETTINGS_HEADER_ROW}"], NAVY)
    
    ws.row_dimensions[SETTINGS_HEADER_ROW].height = 22
    
    for r, color in zip(INTERVAL_ROWS, LEVEL_COLORS):
    
        ws[f"A{r}"].font = Font(name = FONT, size = 11, bold = True, color = "FFFFFF")
        ws[f"A{r}"].fill = fill(color)
        ws[f"A{r}"].alignment = Alignment(horizontal = "center", vertical = "center")
        ws[f"C{r}"].font = Font(name = FONT, size = 10, color = "262626")
        ws[f"C{r}"].alignment = Alignment(vertical = "center", indent = 1)
        ws.row_dimensions[r].height = 20
    
        for col in "ABC":
            ws[f"{col}{r}"].border = BOX


def _editable_intervals(ws: Worksheet) -> None:

    '''
    Blue-on-blue style for the interval values the user may edit.

    Parameters
    ----------
    ws : Worksheet
        The Settings sheet.

    Returns
    -------
    None
    '''
    
    for r in [*INTERVAL_ROWS, DEFAULT_INTERVAL_ROW]:
    
        cell = ws[f"B{r}"]
        cell.font = Font(name = FONT, size = 11, bold = True, color = "0000FF")
        cell.fill = fill(TINT[BLUE])
        cell.alignment = Alignment(horizontal = "center", vertical = "center")


def _default_interval_row(ws: Worksheet) -> None:

    '''
    Label, box and explanation of the fallback interval.

    Parameters
    ----------
    ws : Worksheet
        The Settings sheet.

    Returns
    -------
    None
    '''
    
    r = DEFAULT_INTERVAL_ROW
    for col in "AB":
        ws[f"{col}{r}"].border = BOX
    
    ws[f"A{r}"].font = Font(name = FONT, size = 10, bold = True, color = "262626")
    ws[f"A{r}"].alignment = Alignment(vertical = "center", indent = 1)
    ws[f"C{r}"] = "Used when Confidence is left empty."
    ws[f"C{r}"].font = Font(name = FONT, size = 9, italic = True, color = GREY)
    ws[f"C{r}"].alignment = Alignment(vertical = "center", indent = 1)
    ws.row_dimensions[r].height = 20


def _schedule_note(ws: Worksheet) -> None:

    '''
    Tinted box explaining how Next Review is computed.

    Parameters
    ----------
    ws : Worksheet
        The Settings sheet.

    Returns
    -------
    None
    '''
    
    _merged_text(ws, "A13:C15",
                 "Next Review = latest of (Date Solved, Last Reviewed) + Base interval x (1 + Reviews).\n"
                      "Each review you log pushes the next one further out: a confidence-5 problem reviewed twice "
                      "comes back after 30 x 3 = 90 days.",
                 Font(name = FONT, size = 10, italic = True, color = "1F4E79"),
                 Alignment(wrap_text = True, vertical = "top", indent = 1))
    
    for r in (13, 14, 15):
        ws.row_dimensions[r].height = 18
        for col in "ABC":
            ws[f"{col}{r}"].fill = fill(TINT[BLUE])


def _dropdown_lists(ws: Worksheet) -> None:

    '''
    Teal headers and striped rows for every dropdown list.

    Parameters
    ----------
    ws : Worksheet
        The Settings sheet.

    Returns
    -------
    None
    '''
    
    for dropdown in DROPDOWNS:
    
        col = dropdown.column
        _header(ws[f"{col}{SETTINGS_HEADER_ROW}"], TEAL)
        r = DROPDOWN_FIRST_ROW
    
        while ws[f"{col}{r}"].value not in (None, ""):

            cell = ws[f"{col}{r}"]
            cell.font = Font(name = FONT, size = 10, color = "262626")
            cell.fill = fill(TINT[TEAL] if r % 2 else "FFFFFF")
            cell.border = BOX
            cell.alignment = Alignment(vertical = "center", indent = 1)
            r += 1


def _pattern_tip(ws: Worksheet) -> None:

    '''
    Note explaining how to add a pattern to the dropdown.

    Parameters
    ----------
    ws : Worksheet
        The Settings sheet.

    Returns
    -------
    None
    '''
    
    _merged_text(ws, "A17:C18",
                 "To add a pattern, type it below the last one in the Pattern list (column H): the dropdown picks it "
                      "up the next time a tracker command saves the file.",
                 Font(name = FONT, size = 9, italic = True, color = GREY), Alignment(wrap_text = True, vertical = "top", indent = 1))


def style_settings(wb: Workbook) -> None:
    
    '''
    Format Settings around its fixed cells: the intervals (A..C) and the dropdown lists (E..I).

    Parameters
    ----------
    wb : Workbook
        The tracker.

    Returns
    -------
    None
    '''

    ws = wb[SETTINGS]
    ws.sheet_properties.tabColor = TAB_COLORS[SETTINGS]
    ws.sheet_view.showGridLines = False
    
    for i, width in enumerate(SETTINGS_WIDTHS, start=1):
        ws.column_dimensions[get_column_letter(i)].width = width
    
    _settings_banner(ws)
    _settings_section_titles(ws)
    _interval_rows(ws)
    _editable_intervals(ws)
    _default_interval_row(ws)
    _schedule_note(ws)
    _dropdown_lists(ws)
    _pattern_tip(ws)