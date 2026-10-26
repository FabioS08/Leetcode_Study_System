"""Layout of LeetCode_Tracker.xlsx and helpers to read/write its rows."""

import datetime as dt
import sys
import urllib.parse
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation

REPO = Path(__file__).resolve().parent.parent
TRACKER_PATH = REPO / "LeetCode_Tracker.xlsx"

PROBLEMS = "Problems"
LOG = "Review Log"
SETTINGS = "Settings"
TABLE_NAME = "ProblemsTable"
MAX_ROW = 2000  # validation / conditional formatting reach

FONT = "Arial"

# (key, header, width, kind) — kind: ref = reference data, input = you fill in, formula = computed
COLUMNS = [
    ("id", "ID", 7, "ref"),
    ("title", "Problem", 42, "ref"),
    ("difficulty", "Difficulty", 11, "ref"),
    ("pattern", "Pattern", 20, "ref"),
    ("topics", "Topics", 34, "ref"),
    ("lists", "Lists", 30, "ref"),
    ("priority", "Priority", 9, "formula"),
    ("Google", "Google", 9, "ref"),
    ("Meta", "Meta", 9, "ref"),
    ("Amazon", "Amazon", 9, "ref"),
    ("Apple", "Apple", 9, "ref"),
    ("Netflix", "Netflix", 9, "ref"),
    ("Microsoft", "Microsoft", 10, "ref"),
    ("companies", "Companies", 11, "formula"),
    ("status", "Status", 13, "input"),
    ("date_solved", "Date Solved", 12, "input"),
    ("how", "How Solved", 14, "input"),
    ("time", "Time (min)", 10, "input"),
    ("tc", "Time Cx", 11, "input"),
    ("sc", "Space Cx", 11, "input"),
    ("confidence", "Confidence (1-5)", 11, "input"),
    ("reviews", "Reviews", 9, "input"),
    ("last_reviewed", "Last Reviewed", 13, "input"),
    ("next_review", "Next Review", 12, "formula"),
    ("flag", "Flag Review", 11, "input"),
    ("due", "Review Due", 11, "formula"),
    ("insight", "Key Insight", 45, "input"),
    ("notes", "Notes / Mistakes", 50, "input"),
    ("folder", "Folder", 30, "ref"),
    ("slug", "Slug", 30, "ref"),
]

COL = {key: get_column_letter(i + 1) for i, (key, *_rest) in enumerate(COLUMNS)}
COL_IDX = {key: i + 1 for i, (key, *_rest) in enumerate(COLUMNS)}
LAST_COL = get_column_letter(len(COLUMNS))

COMPANY_KEYS = ["Google", "Meta", "Amazon", "Apple", "Netflix", "Microsoft"]
STATUSES = ["Not Started", "In Progress", "Solved", "Needs Redo"]
HOW_SOLVED = ["On my own", "With hints", "Saw solution"]
DIFFICULTIES = ["Easy", "Medium", "Hard"]

HEADER_FILL = {
    "ref": PatternFill("solid", fgColor="1F3864"),
    "input": PatternFill("solid", fgColor="2F75B5"),
    "formula": PatternFill("solid", fgColor="7F7F7F"),
}
THIN = Side(style="thin", color="D9D9D9")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
DATE_FMT = "yyyy-mm-dd"

# Log sheet columns
LOG_COLUMNS = [("Date", 12), ("ID", 7), ("Problem", 42), ("Type", 10), ("Confidence", 11), ("Time (min)", 10),
               ("Notes", 60)]


def formulas(r):
    c = COL
    return {
        "priority": (
            f'=IF(OR(ISNUMBER(SEARCH("Blind 75",{c["lists"]}{r})),ISNUMBER(SEARCH("Grind 75",{c["lists"]}{r}))),'
            f'"P1",IF(ISNUMBER(SEARCH("NeetCode 150",{c["lists"]}{r})),"P2","P3"))'
        ),
        "companies": f"=COUNT({c['Google']}{r}:{c['Microsoft']}{r})",
        "next_review": (
            f'=IF({c["date_solved"]}{r}="","",MAX({c["date_solved"]}{r},{c["last_reviewed"]}{r})'
            f"+IFERROR(VLOOKUP({c['confidence']}{r},{SETTINGS}!$A$5:$B$9,2,FALSE),{SETTINGS}!$B$11)"
            f"*(1+N({c['reviews']}{r})))"
        ),
        "due": (
            f'=IF(OR({c["flag"]}{r}="Yes",{c["status"]}{r}="Needs Redo",'
            f'AND(ISNUMBER({c["next_review"]}{r}),{c["next_review"]}{r}<=TODAY())),"DUE","")'
        ),
    }


def open_tracker():
    if not TRACKER_PATH.exists():
        raise SystemExit(f"{TRACKER_PATH.name} not found - run: python scripts/build_tracker.py")
    return load_workbook(TRACKER_PATH)


LIST_NAMES = {  # defined name -> (Settings column holding the values, Problems column using them)
    "DifficultyList": ("E", "difficulty"),
    "StatusList": ("F", "status"),
    "HowSolvedList": ("G", "how"),
    "PatternList": ("H", "pattern"),
    "FlagList": ("I", "flag"),
}


def apply_validations(wb):
    """(Re)create the Problems dropdowns and input checks.

    Lists go through defined names: Excel moves list validations that point straight at another sheet into an
    extension block, which openpyxl drops on load - so they would vanish after the first CLI save.
    """
    settings, ws = wb[SETTINGS], wb[PROBLEMS]
    rng = lambda key: f"{COL[key]}2:{COL[key]}{MAX_ROW}"  # noqa: E731
    ws.data_validations.dataValidation = []
    for name, (col, key) in LIST_NAMES.items():
        last = 5
        while settings[f"{col}{last + 1}"].value not in (None, ""):
            last += 1
        wb.defined_names[name] = DefinedName(name, attr_text=f"{SETTINGS}!${col}$5:${col}${last}")
        dv = DataValidation(type="list", formula1=name, allow_blank=True)
        dv.add(rng(key))
        ws.add_data_validation(dv)
    dv = DataValidation(type="whole", operator="between", formula1="1", formula2="5", allow_blank=True,
                        error="Confidence must be a whole number from 1 to 5", showErrorMessage=True)
    dv.add(rng("confidence"))
    ws.add_data_validation(dv)
    for key in ("date_solved", "last_reviewed"):
        dv = DataValidation(type="date", operator="greaterThan", formula1="36526", allow_blank=True,
                            error="Enter a date (yyyy-mm-dd)", showErrorMessage=True)
        dv.add(rng(key))
        ws.add_data_validation(dv)


def save_tracker(wb, path=TRACKER_PATH):
    apply_validations(wb)
    wb.calculation.fullCalcOnLoad = True
    try:
        wb.save(path)
    except PermissionError:
        raise SystemExit(f"Cannot write {Path(path).name}: close it in Excel and run the command again.")


def style_row(ws, r):
    for key, _header, _width, kind in COLUMNS:
        cell = ws[f"{COL[key]}{r}"]
        cell.border = BORDER
        if cell.hyperlink:
            cell.font = Font(name=FONT, size=10, color="0563C1", underline="single")
        else:
            cell.font = Font(name=FONT, size=10, color="404040" if kind == "formula" else "000000")
        wrap = key in ("insight", "notes")
        cell.alignment = Alignment(vertical="top", wrap_text=wrap,
                                   horizontal="center" if key not in ("title", "pattern", "topics", "lists",
                                                                      "insight", "notes", "folder",
                                                                      "slug") else "left")
        if key in ("date_solved", "last_reviewed", "next_review"):
            cell.number_format = DATE_FMT


def write_row(ws, r, data):
    """Write a full problem row (values for ref/input keys present in data, formulas always)."""
    for key, value in data.items():
        if key in COL and value not in (None, ""):
            ws[f"{COL[key]}{r}"] = value
    for key, formula in formulas(r).items():
        ws[f"{COL[key]}{r}"] = formula
    if data.get("slug"):
        ws[f"{COL['title']}{r}"].hyperlink = f"https://leetcode.com/problems/{data['slug']}/"
    if data.get("folder"):
        ws[f"{COL['folder']}{r}"].hyperlink = urllib.parse.quote(data["folder"]) + "/"
    style_row(ws, r)


def last_row(ws):
    r = ws.max_row
    while r > 1 and ws[f"A{r}"].value in (None, ""):
        r -= 1
    return r


def find_row(ws, pid):
    for r in range(2, last_row(ws) + 1):
        if ws[f"A{r}"].value is not None and int(ws[f"A{r}"].value) == int(pid):
            return r
    return None


def resize_table(ws):
    ws.tables[TABLE_NAME].ref = f"A1:{LAST_COL}{max(last_row(ws), 2)}"


def read_row(ws, r):
    return {key: ws[f"{COL[key]}{r}"].value for key, *_rest in COLUMNS}


def rows(ws):
    for r in range(2, last_row(ws) + 1):
        yield r, read_row(ws, r)


def as_date(value):
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    if isinstance(value, str) and value:
        return dt.date.fromisoformat(value[:10])
    return None


def review_intervals(wb):
    s = wb[SETTINGS]
    intervals = {int(s[f"A{r}"].value): float(s[f"B{r}"].value) for r in range(5, 10)}
    return intervals, float(s["B11"].value)


def next_review(row, intervals, default):
    """Python mirror of the Next Review formula (cached values are unavailable from openpyxl)."""
    solved = as_date(row["date_solved"])
    if not solved:
        return None
    last = max(d for d in (solved, as_date(row["last_reviewed"])) if d)
    try:
        base = intervals[int(row["confidence"])]
    except (TypeError, ValueError, KeyError):
        base = default
    return last + dt.timedelta(days=base * (1 + int(row["reviews"] or 0)))


def is_due(row, intervals, default, today=None):
    today = today or dt.date.today()
    nxt = next_review(row, intervals, default)
    return row["flag"] == "Yes" or row["status"] == "Needs Redo" or (nxt is not None and nxt <= today)


def append_log(wb, pid, kind, confidence=None, time=None, notes=None, date=None):
    ws = wb[LOG]
    r = last_row(ws) + 1
    ws[f"A{r}"] = date or dt.date.today()
    ws[f"B{r}"] = int(pid)
    ws[f"C{r}"] = f'=IFERROR(INDEX({PROBLEMS}!$B:$B,MATCH(B{r},{PROBLEMS}!$A:$A,0)),"")'
    ws[f"D{r}"] = kind
    ws[f"E{r}"] = confidence
    ws[f"F{r}"] = time
    ws[f"G{r}"] = notes
    for col in "ABCDEFG":
        cell = ws[f"{col}{r}"]
        cell.font = Font(name=FONT, size=10)
        cell.border = BORDER
        cell.alignment = Alignment(vertical="top", wrap_text=col == "G",
                                   horizontal="left" if col in "CG" else "center")
    ws[f"A{r}"].number_format = DATE_FMT


def configure_stdout():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
