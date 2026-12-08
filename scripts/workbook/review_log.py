from __future__ import annotations

from openpyxl.worksheet.worksheet import Worksheet
from openpyxl.styles import Alignment, Font
from openpyxl import Workbook

from workbook.formulas import log_title_formula
from workbook.styles import BOX, DATE_FMT, FONT
from workbook.layout import LOG, LOG_LETTERS
from workbook.rows import last_row

import datetime as dt


LEFT_ALIGNED = "CG"     # Problem, Notes
WRAPPED = "G"           # Notes


def append_log(wb: Workbook, pid: int, kind: str, confidence: int | None = None, time: int | None = None, notes: str | None = None, 
               date: dt.date | None = None) -> None:
    
    '''
    Add a styled row to the Review Log.

    Parameters
    ----------
    wb : Workbook
        The tracker.
    
    pid : int
        The LeetCode problem number.
    
    kind : str
        LOG_SOLVE for a first solve, LOG_REVIEW for a later one.
    
    confidence : int or None
        Confidence after the attempt, 1 to 5.
    
    time : int or None
        Minutes spent.
    
    notes : str or None
        What was noticed or forgotten.
    
    date : datetime.date or None
        When it happened (default: today).

    Returns
    -------
    None
    '''
    
    ws = wb[LOG]
    r = last_row(ws) + 1
    values = [date or dt.date.today(), int(pid), log_title_formula(r), kind, confidence, time, notes]
    
    for col, value in zip(LOG_LETTERS, values):
        ws[f"{col}{r}"] = value
    
    style_log_row(ws, r)


def style_log_row(ws: Worksheet, r: int) -> None:
   
    '''
    Apply the font, border, alignment and date format of a Review Log row.

    Parameters
    ----------
    ws : Worksheet
        The Review Log sheet.
    r : int
        The row number.

    Returns
    -------
    None
    '''
   
    for col in LOG_LETTERS:
        cell = ws[f"{col}{r}"]
        cell.font = Font(name=FONT, size=10)
        cell.border = BOX
        cell.alignment = Alignment(vertical = "top", wrap_text = col in WRAPPED,
                                   horizontal = "left" if col in LEFT_ALIGNED else "center")
   
    ws[f"A{r}"].number_format = DATE_FMT