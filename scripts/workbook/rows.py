from __future__ import annotations

from workbook.layout import COL, COLUMNS, LAST_COL, NOT_STARTED, TABLE_NAME
from workbook.styles import DATE_FMT, FONT, GRID
from workbook.formulas import problem_formulas

from openpyxl.worksheet.worksheet import Worksheet
from openpyxl.styles import Alignment, Font
from openpyxl.cell.cell import Cell

from collections.abc import Iterator
from utils import PROBLEMS_DIR
from typing import Any
import datetime as dt
import urllib.parse


LEFT_ALIGNED = {"title", "pattern", "topics", "lists", "insight", "notes", "folder", "slug"}
DATE_KEYS = {"date_solved", "last_reviewed", "next_review"}
WRAPPED = {"insight", "notes"}
LINK_COLOR = "0563C1"


def last_row(ws: Worksheet) -> int:
   
    '''
    Last row with a value in column A.

    Parameters
    ----------
    ws : Worksheet
        Any data sheet.

    Returns
    -------
    int
        The row number (1 when the sheet only has its header).
    '''
   
    r = ws.max_row
   
    while r > 1 and ws[f"A{r}"].value in (None, ""):
        r -= 1
    
    return r


def find_row(ws: Worksheet, pid: int) -> int | None:
   
    '''
    Find the row of a problem.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.
    pid : int
        The LeetCode problem number.

    Returns
    -------
    int or None
        The row number, or None when the problem is not tracked.
    '''
   
    for r in range(2, last_row(ws) + 1):
      
        value = ws[f"{COL['id']}{r}"].value
       
        if value is not None and int(value) == int(pid):
            return r
  
    return None


def read_row(ws: Worksheet, r: int) -> dict[str, Any]:
   
    '''
    Read every column of a problem row.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.
    r : int
        The row number.

    Returns
    -------
    dict
        {column key: cell value}.
    '''
    
    return {key: ws[f"{COL[key]}{r}"].value for key, *_rest in COLUMNS}


def iter_rows(ws: Worksheet) -> Iterator[tuple[int, dict[str, Any]]]:
    
    '''
    Iterate over the problem rows.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.

    Returns
    -------
    generator of tuple
        (row number, {column key: cell value}) for every problem.
    '''
   
    for r in range(2, last_row(ws) + 1):
        yield r, read_row(ws, r)


def is_unstarted(row: dict[str, Any]) -> bool:
    
    '''
    Whether a problem has not been started yet.

    Parameters
    ----------
    row : dict
        The problem row, as returned by read_row.

    Returns
    -------
    bool
        True when the status is empty or Not Started.
    '''
    
    return row["status"] in (None, "", NOT_STARTED)


def set_cell(ws: Worksheet, r: int, key: str, value: Any) -> None:
    
    '''
    Write one cell of a problem row, leaving it untouched when the value is None.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.
    
    r : int
        The row number.
    
    key : str
        The column key.
    
    value : object
        The new value, or None to keep the current one.

    Returns
    -------
    None
    '''
    
    if value is not None:
        ws[f"{COL[key]}{r}"] = value


def clear_cell(ws: Worksheet, r: int, key: str) -> None:
    
    '''
    Empty one cell of a problem row.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.
   
    r : int
        The row number.
    
    key : str
        The column key.

    Returns
    -------
    None
    '''
    
    ws[f"{COL[key]}{r}"] = None


def append_note(ws: Worksheet, r: int, text: str | None, date: dt.date) -> None:
    
    '''
    Add a dated line to the Notes / Mistakes cell.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.
    
    r : int
        The row number.
    
    text : str or None
        The note; nothing is written when empty.
    
    date : datetime.date
        The date the note is prefixed with.

    Returns
    -------
    None
    '''
    
    if not text:
        return
    
    cell = ws[f"{COL['notes']}{r}"]
    entry = f"[{date.isoformat()}] {text}"
    cell.value = f"{cell.value}\n{entry}" if cell.value else entry


def _write_links(ws: Worksheet, r: int, data: dict[str, Any]) -> None:

    '''
    Link the title to LeetCode and the folder to the solution folder, when those values are given.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.

    r : int
        The row number.
    
    data : dict
        {column key: value}, read for "slug" and "folder".

    Returns
    -------
    None
    '''
    
    if data.get("slug"):
        ws[f"{COL['title']}{r}"].hyperlink = f"https://leetcode.com/problems/{data['slug']}/"
    
    if data.get("folder"):
        ws[f"{COL['folder']}{r}"].hyperlink = urllib.parse.quote(f"{PROBLEMS_DIR.name}/{data['folder']}") + "/"


def write_row(ws: Worksheet, r: int, data: dict[str, Any]) -> None:
   
    '''
    Write a problem row: the given values, every formula, the links and the row style.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.
   
     r : int
        The row number.
    
    data : dict
        {column key: value}; empty values and unknown keys are skipped.

    Returns
    -------
    None
    '''

    for key, value in data.items():
        if key in COL and value not in (None, ""):
            ws[f"{COL[key]}{r}"] = value
    
    for key, formula in problem_formulas(r).items():
        ws[f"{COL[key]}{r}"] = formula
    
    _write_links(ws, r, data)
    style_problem_row(ws, r)


def _problem_font(cell: Cell, kind: str) -> Font:

    '''
    Font of a problem cell: blue underlined for links, grey for formulas, black otherwise.

    Parameters
    ----------
    cell : Cell
        The cell.
    kind : str
        The column kind: "ref", "input" or "formula".

    Returns
    -------
    Font
        The font.
    '''

    if cell.hyperlink:
        return Font(name = FONT, size = 10, color = LINK_COLOR, underline = "single")
   
    return Font(name = FONT, size = 10, color = "404040" if kind == "formula" else "000000")


def style_problem_row(ws: Worksheet, r: int) -> None:
   
    '''
    Apply the border, font, alignment and number format of every cell of a problem row.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.
    r : int
        The row number.

    Returns
    -------
    None
    '''

    for key, _header, _width, kind in COLUMNS:

        cell = ws[f"{COL[key]}{r}"]
        cell.border = GRID
        cell.font = _problem_font(cell, kind)
        cell.alignment = Alignment(vertical = "top", wrap_text = key in WRAPPED, horizontal = "left" if key in LEFT_ALIGNED else "center")
        
        if key in DATE_KEYS:
            cell.number_format = DATE_FMT


def resize_table(ws: Worksheet) -> None:

    '''
    Stretch the Problems table over every problem row.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.

    Returns
    -------
    None
    '''

    ws.tables[TABLE_NAME].ref = f"A1:{LAST_COL}{max(last_row(ws), 2)}"