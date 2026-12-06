from workbook import COLUMNS, DEFAULT_INTERVAL_ROW, DIFFICULTIES, DROPDOWN_FIRST_ROW, DROPDOWNS, FLAG_YES, HOW_SOLVED,      \
                     INTERVAL_ROWS, LAST_COL, LOG, LOG_COLUMNS, PROBLEMS, SETTINGS, SETTINGS_HEADER_ROW, STATUSES,          \
                     TABLE_NAME, write_row

from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.worksheet.worksheet import Worksheet
from openpyxl import Workbook

from catalog import PATTERNS

from typing import Any


# The mapping is : (Confidence, Base Interval in days, Meaning) for Settings A..C
INTERVALS = [
                (1, 1, "Could not solve it / no idea"),
                (2, 3, "Solved with heavy hints or after seeing the solution"),
                (3, 7, "Solved, but slow or with bugs"),
                (4, 14, "Solved cleanly, minor hesitation"),
                (5, 30, "Instant: could explain it in an interview")
            ]
DEFAULT_INTERVAL_DAYS = 3
DROPDOWN_VALUES = {"difficulty": DIFFICULTIES, "status": STATUSES, "how": HOW_SOLVED, "pattern": PATTERNS, "flag": [FLAG_YES]}


def build_problems(wb: Workbook, problems: list[dict[str, Any]]) -> Worksheet:

    '''
    Create the Problems sheet with its header, one row per problem and the Excel table.

    Parameters
    ----------
    wb : Workbook
        The new tracker.

    problems : list of dict
        The problem rows, in order.

    Returns
    -------
    Worksheet
        The Problems sheet.
    '''

    ws = wb.create_sheet(PROBLEMS)
    
    for i, (_key, header, _width, _kind) in enumerate(COLUMNS, start=1):
        ws.cell(row = 1, column = i, value = header)
    
    for r, problem in enumerate(problems, start=2):
        write_row(ws, r, problem)
    
    table = Table(displayName = TABLE_NAME, ref = f"A1:{LAST_COL}{len(problems) + 1}")
    table.tableStyleInfo = TableStyleInfo(name = "TableStyleLight1", showRowStripes = True)
    ws.add_table(table)

    return ws


def build_log(wb: Workbook) -> Worksheet:

    '''
    Create the Review Log sheet with its header.

    Parameters
    ----------
    wb : Workbook
        The new tracker.

    Returns
    -------
    Worksheet
        The Review Log sheet.
    '''
    
    ws = wb.create_sheet(LOG)
    
    for i, (header, _width) in enumerate(LOG_COLUMNS, start=1):
        ws.cell(row = 1, column = i, value = header)
    
    return ws


def _write_intervals(ws: Worksheet) -> None:
    '''
    Write the confidence / base interval / meaning table and the fallback interval.

    Parameters
    ----------
    ws : Worksheet
        The Settings sheet.

    Returns
    -------
    None
    '''

    for col, header in zip("ABC", ("Confidence", "Base interval (days)", "Meaning")):
        ws[f"{col}{SETTINGS_HEADER_ROW}"] = header
    
    for r, (confidence, days, meaning) in zip(INTERVAL_ROWS, INTERVALS):
        ws[f"A{r}"], ws[f"B{r}"], ws[f"C{r}"] = confidence, days, meaning
    
    ws[f"A{DEFAULT_INTERVAL_ROW}"] = "No confidence set"
    ws[f"B{DEFAULT_INTERVAL_ROW}"] = DEFAULT_INTERVAL_DAYS


def _write_dropdown_lists(ws: Worksheet) -> None:

    '''
    Write the values of every dropdown list under its header.

    Parameters
    ----------
    ws : Worksheet
        The Settings sheet.

    Returns
    -------
    None
    '''

    for dropdown in DROPDOWNS:
    
        ws[f"{dropdown.column}{SETTINGS_HEADER_ROW}"] = dropdown.header
    
        for r, value in enumerate(DROPDOWN_VALUES[dropdown.key], start = DROPDOWN_FIRST_ROW):
            ws[f"{dropdown.column}{r}"] = value


def build_settings(wb: Workbook) -> Worksheet:
    
    '''
    Create the Settings sheet: review intervals and dropdown lists. Formulas reference these cell positions.

    Parameters
    ----------
    wb : Workbook
        The new tracker.

    Returns
    -------
    Worksheet
        The Settings sheet.
    '''
    
    ws = wb.create_sheet(SETTINGS)
    _write_intervals(ws)
    _write_dropdown_lists(ws)
    
    return ws