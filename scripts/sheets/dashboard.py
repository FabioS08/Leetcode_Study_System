from workbook import BLUE, COL, COMPANY_KEYS, DASHBOARD, DIFFICULTIES, EDGE, FONT, GREEN, GREY, GUIDE, LOG, MONO_FONT, NAVY, ORANGE, PROBLEMS, PURPLE, TEAL, TINT, cf_fill

from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font
from openpyxl.worksheet.worksheet import Worksheet
from openpyxl.cell.cell import Cell
from openpyxl import Workbook

from sheets.canvas import Canvas, setup_page

from typing import Any, NamedTuple

from catalog import PATTERNS

COLS = "BCDEFGHIJKLM"
COL_WIDTH = 11.5
RED = "C00000"
CF_BOX = Border(left=EDGE, right=EDGE, top=EDGE, bottom=EDGE)
DIFFICULTY_COLORS = {"Easy": GREEN, "Medium": "BF8F00", "Hard": RED}
STUDY_LISTS = [("Blind 75", "Blind 75"), ("Grind 75", "Grind 75"), ("NeetCode 150", "NeetCode 150"), ("Top:", "Company top")]  # (text searched in Lists, label)
HOT = 50                                                                                                                       # company frequency from which a problem counts as asked a lot
ACTIVITY_WEEKS = 8

P = PROBLEMS
L = f"'{LOG}'"
N_LOG = f"COUNTA({L}!$A:$A)"


def col(key: str) -> str:

    '''
    Whole-column reference to a Problems column.

    Parameters
    ----------
    key : str
        The column key.

    Returns
    -------
    str
        A reference such as "Problems!$P:$P".
    '''

    return f"{P}!${COL[key]}:${COL[key]}"


def solved() -> str:

    '''
    COUNTIFS criterion: the problem has been solved.

    Returns
    -------
    str
        A criteria pair such as 'Problems!$P:$P,">0"'.
    '''

    return f'{col("date_solved")},">0"'


def last_days(ref: str, days: int) -> str:

    '''
    COUNTIFS criterion: the date in a column falls in the last N days, today included.

    Parameters
    ----------
    ref : str
        The date column reference.
    days : int
        The size of the window in days.

    Returns
    -------
    str
        A criteria pair such as 'Problems!$P:$P,">="&(TODAY()-6)'.
    '''

    return f'{ref},">="&(TODAY()-{days - 1})'


def bar(pct_ref: str, n: int) -> str:

    '''
    Text progress bar of n characters for a 0..1 value.

    Parameters
    ----------
    pct_ref : str
        The cell holding the value.
    n : int
        The bar length in characters.

    Returns
    -------
    str
        The formula.
    '''

    return f'=REPT("█",ROUND(N({pct_ref})*{n},0))&REPT("░",{n}-ROUND(N({pct_ref})*{n},0))'


def white(size: float, bold: bool = True, italic: bool = False) -> Font:

    '''
    White Arial font, for text on coloured backgrounds.

    Parameters
    ----------
    size : float
        The font size.
    bold : bool
        Whether it is bold.
    italic : bool
        Whether it is italic.

    Returns
    -------
    Font
        The font.
    '''

    return Font(name = FONT, size = size, bold = bold, italic = italic, color = "FFFFFF")


def note_font() -> Font:

    '''
    Small grey italic font for footnotes.

    Returns
    -------
    Font
        The font.
    '''
    
    return Font(name = FONT, size = 8, italic = True, color = GREY)


def label_font(size: float = 10) -> Font:
    
    '''
    Bold dark font for row labels.

    Parameters
    ----------
    size : float
        The font size.

    Returns
    -------
    Font
        The font.
    '''
    
    return Font(name = FONT, size = size, bold = True, color = "262626")


class Dash(Canvas):

    '''
    Drawing primitives of the Dashboard sheet.

    Parameters
    ----------
    ws : Worksheet
        The Dashboard sheet.

    Returns
    -------
    None
    '''

    def __init__(self, ws: Worksheet) -> None:
        super().__init__(ws, COLS, gap_height=12)


    def put(self, first: str, last: str, row: int, value: Any, font: Font | None = None, fill_color: str | None = None, align: str = "center", border: bool = False,
            fmt: str | None = None, valign: str = "center", indent: int = 0) -> Cell:
       
        '''
        Write a value across first..last.

        Parameters
        ----------
        first : str
            The first column.
      
          last : str
            The last column.
        
        row : int
            The row.
        
        value : object
            The value or formula.
        
        font : Font or None
            The font (default: dark Arial 10).
        
        fill_color : str or None
            Background colour.
        
        align : str
            Horizontal alignment.
        
        border : bool
            Whether to box the cells.
        
        fmt : str or None
            Number format.
        
        valign : str
            Vertical alignment.
        
        indent : int
            Text indent.

        Returns
        -------
        Cell
            The top-left cell.
        '''
        
        return self.write(first, last, row, value, 
                          font or Font(name = FONT, size = 10, color = "262626"),
                          Alignment(horizontal=align, vertical=valign, indent=indent), fill_color, border, fmt)


    def section(self, title: str, first: str = "B", last: str = "M", color: str = NAVY, row: int | None = None) -> int:
        
        '''
        Underlined section title.

        Parameters
        ----------
        title : str
            The title.
       
         first : str
            The first column.
       
         last : str
            The last column.
       
         color : str
            Text and underline colour.
      
          row : int or None
            The row (default: the current row).

        Returns
        -------
        int
            The row after the title.
        '''

        r = row or self.row
        self.put(first, last, r, title, Font(name = FONT, size = 13, bold = True, color = color), align = "left")
        self.underline(first, last, r, color)
        self.height(r, 22)

        return r + 1


    def header(self, row: int, cells: list[tuple[str, str, str]]) -> None:

        '''
        Navy table header.

        Parameters
        ----------
        row : int
            The row.

                    cells : list of tuple
            (first column, last column, text) per header cell.

        Returns
        -------
        None
        '''

        for first, last, text in cells:
            self.put(first, last, row, text, Font(name = FONT, size = 9, bold = True, color = "FFFFFF"), NAVY, border = True)
        
        self.height(row, 18)


    def bar_cell(self, first: str, last: str, row: int, pct_ref: str, n: int, color: str = BLUE) -> None:

        '''
        Boxed text progress bar.

        Parameters
        ----------
        first : str
            The first column.

        last : str
            The last column.
        
        row : int
            The row.
        
        pct_ref : str
            The cell holding the 0..1 value.
        
        n : int
            The bar length in characters.
        
        color : str
            The bar colour.

        Returns
        -------
        None
        '''
        self.put(first, last, row, bar(pct_ref, n), Font(name = MONO_FONT, size = 9, color = color), border = True, align = "left", indent = 1)


class Kpi(NamedTuple):

    '''
    One KPI card.

    Parameters
    ----------
    label : str
        The card title.
    
    value : str
        The formula of the big number.
    
    fmt : str
        Number format of the big number.
    
    caption : str
        The formula of the caption under it.
    
    color : str
        The card colour.
    '''
    
    label: str
    value: str
    fmt: str
    caption: str
    color: str


def _banner(d: Dash) -> None:

    '''
    Title bar, tagline and today's date.

    Parameters
    ----------
    d : Dash
        The Dashboard canvas.

    Returns
    -------
    None
    '''
   
    d.put("B", "M", 1, "LeetCode Progress", white(22), NAVY, align = "left", indent = 1)
    d.height(1, 40)
    d.put("B", "J", 2, "Your interview prep at a glance. Every number updates by itself.", 
          white(11, bold=False, italic=True), BLUE, align="left", indent=1)
    d.put("K", "M", 2, "=TODAY()", white(11, bold=True), BLUE, align="right", fmt="dddd d mmm yyyy", indent=1)
    d.height(2, 24)
    d.row = 3
    d.gap(14)


def _build_kpis(total: str, due: str) -> list[Kpi]:

    '''
    Build the list of KPI cards.

    Parameters
    ----------
    total : str
        Formula fragment counting every problem.
    due : str
        Formula fragment counting the problems due for review.

    Returns
    -------
    list of Kpi
        The cards, left to right.
    '''

    return [
                Kpi("SOLVED", f"=COUNT({col('date_solved')})", "0", f'="of "&{total}&" problems"', GREEN),
                Kpi("COMPLETE", f"=IFERROR(COUNT({col('date_solved')})/{total},0)", "0%",
                    f'="P1 lists: "&COUNTIFS({col("priority")},"P1",{solved()})&" / "&COUNTIF({col("priority")},"P1")', BLUE),
                Kpi("DUE FOR REVIEW", f"={due}", "0", f'=IF({due}=0,"all caught up","ask Claude: what should I review?")',
                    ORANGE),
                Kpi("AVG CONFIDENCE", f'=IFERROR(AVERAGE({col("confidence")}),"-")', "0.0",
                    f'="solved on your own: "&COUNTIF({col("how")},"On my own")', PURPLE),
                Kpi("SOLVED · 7 DAYS", f'=COUNTIFS({last_days(col("date_solved"), 7)})', "0",
                    f'="last 30 days: "&COUNTIFS({last_days(col("date_solved"), 30)})', TEAL),
                Kpi("REVIEWS · 7 DAYS", f'=COUNTIFS({last_days(f"{L}!$A:$A", 7)},{L}!$D:$D,"Review")', "0",
                    f'="all time: "&SUM({col("reviews")})', NAVY),
            ]


def _kpis() -> list[Kpi]:

    '''
    The six KPI cards, left to right.

    Returns
    -------
    list of Kpi
        The cards.
    '''

    total = f"COUNT({col('id')})"
    due = f'COUNTIF({col("due")},"DUE")'
    kpis = _build_kpis(total, due)

    return kpis


def _colour_due_kpi(ws: Worksheet, cell: str) -> None:
    
    '''
    Red when problems are due, green when all caught up.

    Parameters
    ----------
    ws : Worksheet
        The Dashboard sheet.
    cell : str
        The "due for review" number.

    Returns
    -------
    None
    '''
    
    ws.conditional_formatting.add(cell, CellIsRule(operator="greaterThan", formula=["0"],  font=Font(bold=True, color=RED)))
    ws.conditional_formatting.add(cell, CellIsRule(operator="equal", formula=["0"], font=Font(bold=True, color=GREEN)))


def _kpi_cards(d: Dash) -> int:
    
    '''
    Row of KPI cards: label, big number and caption, each card two columns wide.

    Parameters
    ----------
    d : Dash
        The Dashboard canvas.

    Returns
    -------
    int
        The row of the big numbers (referenced by the overall progress bar).
    '''

    head, big, cap = d.row, d.row + 1, d.row + 2

    for i, kpi in enumerate(_kpis()):

        first, last = COLS[2 * i], COLS[2 * i + 1]
        d.put(first, last, head, kpi.label, white(9), kpi.color, border=True)
        d.put(first, last, big, kpi.value, Font(name=FONT, size=26, bold=True, color=kpi.color), TINT[kpi.color],
              border=True, fmt=kpi.fmt)
        d.put(first, last, cap, kpi.caption, Font(name=FONT, size=8, italic=True, color=GREY), TINT[kpi.color],
              border=True)
    
    d.height(head, 20)
    d.height(big, 44)
    d.height(cap, 18)
    _colour_due_kpi(d.ws, f"{COLS[4]}{big}")
    d.row = cap + 1
    d.gap(16)

    return big


def _overall_progress(d: Dash, kpi_row: int) -> None:

    '''
    Full-width bar of the share of problems solved.

    Parameters
    ----------
    d : Dash
        The Dashboard canvas.
    kpi_row : int
        The row of the KPI numbers (the COMPLETE card is in column D).

    Returns
    -------
    None
    '''
    
    d.row = d.section("Overall progress")
    d.put("B", "M", d.row, bar(f"{COLS[2]}{kpi_row}", 105), Font(name=MONO_FONT, size=12, color=GREEN), align="left", indent=1)
    d.height(d.row, 24)
    d.row += 1
    d.gap(16)


def _difficulty_row(d: Dash, r: int, difficulty: str) -> None:

    '''
    Solved / total / % / bar for one difficulty.

    Parameters
    ----------
    d : Dash
        The Dashboard canvas.
    r : int
        The row.
    difficulty : str
        Easy, Medium or Hard.

    Returns
    -------
    None
    '''
    
    color = DIFFICULTY_COLORS[difficulty]
    d.put("B", "B", r, difficulty, white(10), color, border=True)
    d.put("C", "C", r, f'=COUNTIFS({col("difficulty")},"{difficulty}",{solved()})', border=True)
    d.put("D", "D", r, f'=COUNTIF({col("difficulty")},"{difficulty}")', border=True)
    d.put("E", "E", r, f"=IFERROR(C{r}/D{r},0)", border=True, fmt="0%")
    d.bar_cell("F", "G", r, f"E{r}", 18, color)


def _study_list_row(d: Dash, r: int, name: str, label: str) -> None:

    '''
    Solved / total / % / bar for one study list.

    Parameters
    ----------
    d : Dash
        The Dashboard canvas.
    
    r : int
        The row.
    
    name : str
        The text searched in the Lists column.
    
    label : str
        The row label.

    Returns
    -------
    None
    '''
    
    criterion = f'{col("lists")},"*{name}*"'
    d.put("H", "H", r, label, label_font(9), TINT[NAVY], border=True)
    d.put("I", "I", r, f"=COUNTIFS({criterion},{solved()})", border=True)
    d.put("J", "J", r, f"=COUNTIF({criterion})", border=True)
    d.put("K", "K", r, f"=IFERROR(I{r}/J{r},0)", border=True, fmt="0%")
    d.bar_cell("L", "M", r, f"K{r}", 18)


def _difficulty_and_list_rows(d: Dash, first_row: int) -> None:

    '''
    Body rows of the two side-by-side tables: one row per study list, with the difficulty rows alongside.

    Parameters
    ----------
    d : Dash
        The Dashboard canvas.
    first_row : int
        The row of the first body row.

    Returns
    -------
    None
    '''

    for i, (name, label) in enumerate(STUDY_LISTS):

        r = first_row + i
        
        if i < len(DIFFICULTIES):
            _difficulty_row(d, r, DIFFICULTIES[i])
        
        _study_list_row(d, r, name, label)
        d.height(r, 20)


def _difficulty_and_list_header() -> list[tuple[str, str, str]]:

    '''
    Header cells of the two side-by-side tables: difficulty (B..G) and study list (H..M).

    Returns
    -------
    list of tuple of (str, str, str)
        The (first column, last column, text) of each header cell.
    '''

    return [("B", "B", "Difficulty"), ("C", "C", "Solved"), ("D", "D", "Total"), ("E", "E", "%"),
            ("F", "G", "Progress"), ("H", "H", "List"), ("I", "I", "Solved"), ("J", "J", "Total"),
            ("K", "K", "%"), ("L", "M", "Progress")]


def _by_difficulty_and_list(d: Dash) -> None:

    '''
    Side-by-side progress by difficulty (B..G) and by study list (H..M).

    Parameters
    ----------
    d : Dash
        The Dashboard canvas.

    Returns
    -------
    None
    '''
    
    top = d.row
    d.section("By difficulty", "B", "G", row=top)
    d.section("By study list", "H", "M", row=top)
    d.header(top + 1, _difficulty_and_list_header())
    _difficulty_and_list_rows(d, top + 2)
    note = top + 2 + len(STUDY_LISTS)
    d.put("H", "M", note, "Company top = the most-asked problems per company in the last 6 months.", note_font(), align="left")
    d.row = note + 1
    d.gap(16)


def _company_header() -> list[tuple[str, str, str]]:

    '''
    Header cells of the by-company table (B..M).

    Returns
    -------
    list of tuple of (str, str, str)
        The (first column, last column, text) of each header cell.
    '''

    return [("B", "B", "Company"), ("C", "C", "Tagged"), ("D", "D", "Solved"), ("E", "E", "%"),
            ("F", "G", "Progress"), ("H", "H", "Hot"), ("I", "I", "Hot solved"), ("J", "J", "Hot %"),
            ("K", "L", "Hot progress"), ("M", "M", "Due")]


def _company_row(d: Dash, r: int, company: str) -> None:

    '''
    One company's tagged / hot progress and due count.

    Parameters
    ----------
    d : Dash
        The Dashboard canvas.
    
    r : int
        The row.
    
    company : str
        The company column key.

    Returns
    -------
    None
    '''
    
    rng = col(company)
    d.put("B", "B", r, company, label_font(), TINT[NAVY], border=True)
    d.put("C", "C", r, f'=COUNTIF({rng},">0")', border=True)
    d.put("D", "D", r, f'=COUNTIFS({rng},">0",{solved()})', border=True)
    d.put("E", "E", r, f"=IFERROR(D{r}/C{r},0)", border=True, fmt="0%")
    d.bar_cell("F", "G", r, f"E{r}", 18)
    d.put("H", "H", r, f'=COUNTIF({rng},">={HOT}")', border=True)
    d.put("I", "I", r, f'=COUNTIFS({rng},">={HOT}",{solved()})', border=True)
    d.put("J", "J", r, f"=IFERROR(I{r}/H{r},0)", border=True, fmt="0%")
    d.bar_cell("K", "L", r, f"J{r}", 18, ORANGE)
    d.put("M", "M", r, f'=COUNTIFS({rng},">0",{col("due")},"DUE")', border=True)


def _company_rows(d: Dash) -> None:

    '''
    One row per company, starting at the current row; leaves the current row just below the last one.

    Parameters
    ----------
    d : Dash
        The Dashboard canvas.

    Returns
    -------
    None
    '''

    for company in COMPANY_KEYS:

        _company_row(d, d.row, company)
        d.height(d.row, 20)
        d.row += 1


def _by_company(d: Dash) -> str:

    '''
    Progress on each company's tagged and hot problems, plus how many are due.

    Parameters
    ----------
    d : Dash
        The Dashboard canvas.

    Returns
    -------
    str
        The range of the Due column (highlighted later).
    '''
    
    d.row = d.section(f"By company   ·   Hot = asked with frequency {HOT} or more")
    d.header(d.row, _company_header())
    d.row += 1
    first = d.row
    _company_rows(d)
    d.gap(16)
    return f"M{first}:M{first + len(COMPANY_KEYS) - 1}"


def _pattern_header() -> list[tuple[str, str, str]]:

    '''
    Header cells of the by-pattern table (B..M).

    Returns
    -------
    list of tuple of (str, str, str)
        The (first column, last column, text) of each header cell.
    '''

    return [("B", "C", "Pattern"), ("D", "D", "Solved"), ("E", "E", "Total"), ("F", "F", "%"),
            ("G", "I", "Progress"), ("J", "J", "Avg conf."), ("K", "K", "Due"), ("L", "M", "Status")]


def _pattern_row(d: Dash, r: int, pattern: str) -> None:

    '''
    One pattern's progress, average confidence, due count and status.

    Parameters
    ----------
    d : Dash
        The Dashboard canvas.
    r : int
        The row.
    pattern : str
        The pattern.

    Returns
    -------
    None
    '''
    
    by_pattern = f'{col("pattern")},B{r}'
    d.put("B", "C", r, pattern, label_font(), TINT[NAVY], border=True, align="left", indent=1)
    d.put("D", "D", r, f"=COUNTIFS({by_pattern},{solved()})", border=True)
    d.put("E", "E", r, f"=COUNTIF({by_pattern})", border=True)
    d.put("F", "F", r, f"=IFERROR(D{r}/E{r},0)", border=True, fmt="0%")
    d.bar_cell("G", "I", r, f"F{r}", 28)
    d.put("J", "J", r, f'=IFERROR(AVERAGEIFS({col("confidence")},{by_pattern}),"-")', border=True, fmt="0.0")
    d.put("K", "K", r, f'=COUNTIFS({by_pattern},{col("due")},"DUE")', border=True)
    d.put("L", "M", r, f'=IF(E{r}=0,"",IF(D{r}=0,"Not started",IF(K{r}>0,"Review due",'
                       f'IF(D{r}=E{r},"Done","In progress"))))', border=True)


def _pattern_rows(d: Dash) -> None:

    '''
    One row per roadmap pattern, starting at the current row; leaves the current row just below the last one.

    Parameters
    ----------
    d : Dash
        The Dashboard canvas.

    Returns
    -------
    None
    '''

    for pattern in PATTERNS:

        _pattern_row(d, d.row, pattern)
        d.height(d.row, 19)
        d.row += 1


def _colour_pattern_status(ws: Worksheet, status: str) -> None:

    '''
    Colour the pattern Status column by value.

    Parameters
    ----------
    ws : Worksheet
        The Dashboard sheet.
    status : str
        The Status range.

    Returns
    -------
    None
    '''
    
    for text, color, font_color in (("Done", TINT[GREEN], "375623"), ("Review due", TINT[ORANGE], "843C0C"), ("In progress", TINT[BLUE], "1F4E79")):
        ws.conditional_formatting.add(status, CellIsRule(operator="equal", formula=[f'"{text}"'], fill=cf_fill(color), font=Font(bold=True, color=font_color)))

    ws.conditional_formatting.add(status, CellIsRule(operator="equal", formula=['"Not started"'], font=Font(italic=True, color="A6A6A6")))


def _by_pattern(d: Dash) -> str:

    '''
    Progress, confidence, due count and status of each roadmap pattern.

    Parameters
    ----------
    d : Dash
        The Dashboard canvas.

    Returns
    -------
    str
        The range of the Due column (highlighted later).
    '''
    
    d.row = d.section("By pattern   ·   NeetCode roadmap order: work top to bottom")
    d.header(d.row, _pattern_header())
    d.row += 1
    first = d.row
    _pattern_rows(d)
    last = d.row - 1
    _colour_pattern_status(d.ws, f"L{first}:M{last}")
    d.gap(16)

    return f"K{first}:K{last}"


def _highlight_due_counts(ws: Worksheet, ranges: tuple[str, ...]) -> None:

    '''
    Red background on due counts above zero.

    Parameters
    ----------
    ws : Worksheet
        The Dashboard sheet.
    ranges : tuple of str
        The ranges holding due counts.

    Returns
    -------
    None
    '''
    
    for rng in ranges:
        ws.conditional_formatting.add(rng, CellIsRule(operator="greaterThan", formula=["0"], fill=cf_fill("FFC7CE"), font=Font(bold=True, color="9C0006")))


def _activity_header() -> list[tuple[str, str, str]]:

    '''
    Header cells of the two side-by-side activity tables: recent entries (B..G) and weekly counts (H..M).

    Returns
    -------
    list of tuple of (str, str, str)
        The (first column, last column, text) of each header cell.
    '''

    return [("B", "B", "Date"), ("C", "C", "ID"), ("D", "F", "Problem"), ("G", "G", "Type"),
            ("H", "H", "Week of"), ("I", "I", "Solved"), ("J", "J", "Reviews"), ("K", "M", "Activity")]


def _log_entry(column: str, k: int) -> str:

    '''
    Formula picking a column of the k-th latest Review Log row.

    Parameters
    ----------
    column : str
        The Review Log column.
    
    k : int
        0 for the latest row, 1 for the one before, ...

    Returns
    -------
    str
        The formula (empty when the log has fewer rows).
    '''
    
    return f'=IF({N_LOG}-{k}<2,"",INDEX({L}!${column}:${column},{N_LOG}-{k}))'


def _recent_entry_row(d: Dash, r: int, k: int) -> None:

    '''
    One recent Review Log entry. Its borders come from conditional formatting, so unused slots stay invisible.

    Parameters
    ----------
    d : Dash
        The Dashboard canvas.
    
    r : int
        The row.
    
    k : int
        0 for the latest entry, 1 for the one before, ...

    Returns
    -------
    None
    '''
    
    d.put("B", "B", r, _log_entry("A", k), fmt="d mmm")
    d.put("C", "C", r, _log_entry("B", k))
    d.put("D", "F", r, f'=IF(C{r}="","",IFERROR(INDEX({P}!$B:$B,MATCH(C{r},{P}!$A:$A,0)),""))', align="left", indent=1)
    d.put("G", "G", r, _log_entry("D", k))


def _week_row(d: Dash, r: int, k: int) -> None:

    '''
    Solves and reviews of one week, the current week being tinted.

    Parameters
    ----------
    d : Dash
        The Dashboard canvas.
    
    r : int
        The row.
    
    k : int
        0 for this week, 1 for last week, ...

    Returns
    -------
    None
    '''
    
    week_fill = TINT[TEAL] if k == 0 else None
    d.put("H", "H", r, f"=TODAY()-WEEKDAY(TODAY(),2)+1-7*{k}", border=True, fmt="d mmm", fill_color=week_fill)
    d.put("I", "I", r, f'=COUNTIFS({col("date_solved")},">="&H{r},{col("date_solved")},"<"&(H{r}+7))', border=True, fill_color=week_fill)
    d.put("J", "J", r, f'=COUNTIFS({L}!$A:$A,">="&H{r},{L}!$A:$A,"<"&(H{r}+7),{L}!$D:$D,"Review")', border=True, fill_color=week_fill)
    d.put("K", "M", r, f'=REPT("■",MIN(I{r},25))&REPT("□",MIN(J{r},25-MIN(I{r},25)))',
          Font(name=MONO_FONT, size=10, color=TEAL), border=True, align="left", indent=1, fill_color=week_fill)


def _activity_rows(d: Dash, first_row: int) -> None:

    '''
    Body rows of the two side-by-side activity tables: one row per week, with the recent entry alongside.

    Parameters
    ----------
    d : Dash
        The Dashboard canvas.
    first_row : int
        The row of the first body row.

    Returns
    -------
    None
    '''

    for k in range(ACTIVITY_WEEKS):

        r = first_row + k
        _recent_entry_row(d, r, k)
        _week_row(d, r, k)
        d.height(r, 19)


def _colour_recent_entries(ws: Worksheet, first: int, last: int) -> None:

    '''
    Box the filled recent-activity rows and colour their Type.

    Parameters
    ----------
    ws : Worksheet
        The Dashboard sheet.
    
    first : int
        The first activity row.
    
    last : int
        The last activity row.

    Returns
    -------
    None
    '''
    
    ws.conditional_formatting.add(f"B{first}:G{last}", FormulaRule(formula=[f'$C{first}<>""'], border=CF_BOX))
    types = f"G{first}:G{last}"
    ws.conditional_formatting.add(types, CellIsRule(operator="equal", formula=['"Solve"'], font=Font(bold=True, color="375623")))
    ws.conditional_formatting.add(types, CellIsRule(operator="equal", formula=['"Review"'], font=Font(bold=True, color="843C0C")))


def _activity(d: Dash) -> None:

    '''
    Side-by-side latest Review Log entries (B..G) and solves / reviews per week (H..M).

    Parameters
    ----------
    d : Dash
        The Dashboard canvas.

    Returns
    -------
    None
    '''
    
    top = d.row
    d.section("Recent activity", "B", "G", row=top)
    d.section(f"Last {ACTIVITY_WEEKS} weeks", "H", "M", row=top)
    d.header(top + 1, _activity_header())
    _activity_rows(d, top + 2)
    _colour_recent_entries(d.ws, top + 2, top + 1 + ACTIVITY_WEEKS)
    d.row = top + 2 + ACTIVITY_WEEKS
    d.put("H", "M", d.row, "■ = solved   □ = reviewed.   Top row = this week.", note_font(), align="left")
    d.put("B", "G", d.row, "From the Review Log sheet (filled by Claude / tracker.py).", note_font(), align="left")


def build_dashboard(wb: Workbook) -> Worksheet:

    '''
    (Re)create the Dashboard sheet, right after the Guide.

    Parameters
    ----------
    wb : Workbook
        The tracker.

    Returns
    -------
    Worksheet
        The Dashboard sheet.
    '''
    
    if DASHBOARD in wb.sheetnames:
        wb.remove(wb[DASHBOARD])
    
    ws = wb.create_sheet(DASHBOARD, 1 if GUIDE in wb.sheetnames else 0)
    setup_page(ws, COLS, COL_WIDTH)
    d = Dash(ws)
    _banner(d)
    kpi_row = _kpi_cards(d)
    _overall_progress(d, kpi_row)
    _by_difficulty_and_list(d)
    company_due = _by_company(d)
    pattern_due = _by_pattern(d)
    _highlight_due_counts(ws, (company_due, pattern_due))
    _activity(d)
    
    return ws