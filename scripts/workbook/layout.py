from openpyxl.utils import get_column_letter
from typing import NamedTuple


GUIDE = "Guide"
DASHBOARD = "Dashboard"
PROBLEMS = "Problems"
LOG = "Review Log"
SETTINGS = "Settings"
TABLE_NAME = "ProblemsTable"
MAX_ROW = 2000                  # validation / conditional formatting reach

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
LAST_COL = get_column_letter(len(COLUMNS))

COMPANY_KEYS = ["Google", "Meta", "Amazon", "Apple", "Netflix", "Microsoft"]
NOT_STARTED, IN_PROGRESS, SOLVED, NEEDS_REDO = STATUSES = ["Not Started", "In Progress", "Solved", "Needs Redo"]
HOW_SOLVED = ["On my own", "With hints", "Saw solution"]
DIFFICULTIES = ["Easy", "Medium", "Hard"]
FLAG_YES = "Yes"

# Review Log columns: (header, width)
LOG_COLUMNS = [("Date", 12), ("ID", 7), ("Problem", 42), ("Type", 10), ("Confidence", 11), ("Time (min)", 10), ("Notes", 60)]
LOG_LETTERS = "".join(get_column_letter(i + 1) for i in range(len(LOG_COLUMNS)))
LOG_SOLVE, LOG_REVIEW = "Solve", "Review"

# Settings: confidence 1..5 in A5:A9 with their base interval in B5:B9, the fallback interval in B11.
SETTINGS_HEADER_ROW = 4
INTERVAL_ROWS = range(5, 10)
DEFAULT_INTERVAL_ROW = 11
INTERVALS_REF = f"{SETTINGS}!$A${INTERVAL_ROWS[0]}:$B${INTERVAL_ROWS[-1]}"
DEFAULT_INTERVAL_REF = f"{SETTINGS}!$B${DEFAULT_INTERVAL_ROW}"
DROPDOWN_FIRST_ROW = 5


class Dropdown(NamedTuple):

    '''
    A Problems column whose values come from a list in the Settings sheet.

    Parameters
    ----------
    name : str
        The workbook defined name pointing at the list.
    
    column : str
        The Settings column holding the list (header in SETTINGS_HEADER_ROW, values from DROPDOWN_FIRST_ROW).
    
    header : str
        The list's header in Settings.
    
    key : str
        The Problems column key the dropdown applies to.
    '''
    
    name: str
    column: str
    header: str
    key: str


DROPDOWNS = [
                Dropdown("DifficultyList", "E", "Difficulty", "difficulty"),
                Dropdown("StatusList", "F", "Status", "status"),
                Dropdown("HowSolvedList", "G", "How Solved", "how"),
                Dropdown("PatternList", "H", "Pattern", "pattern"),
                Dropdown("FlagList", "I", "Flag", "flag"),
            ]


def column_range(key: str, last: int = MAX_ROW) -> str:
   
    '''
    Data range of a Problems column, from row 2 to MAX_ROW.

    Parameters
    ----------
    key : str
        The column key.
   
     last : int
        The last row of the range.

    Returns
    -------
    str
        A range such as "C2:C2000".
    '''
    
    return f"{COL[key]}2:{COL[key]}{last}"


def interval_ref(confidence: int) -> str:
    
    '''
    Settings cell holding the base review interval of a confidence level.

    Parameters
    ----------
    confidence : int
        The confidence level, 1 to 5.

    Returns
    -------
    str
        A reference such as "Settings!B5".
    '''
    
    return f"{SETTINGS}!B{INTERVAL_ROWS[confidence - 1]}"