"""The Dashboard sheet of LeetCode_Tracker.xlsx: KPI cards, progress bars and breakdowns - all formulas.

Bars are REPT() text rather than Excel charts: openpyxl drops charts when it re-saves the workbook, so a chart
would vanish after the first `tracker.py` command.
"""

from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, Side

from guide_sheet import BLUE, BOX, EDGE, GREEN, GREY, NAVY, ORANGE, PURPLE, TEAL, TINT, cf_fill, fill
from seed_lists import PATTERNS
from tracker_core import COL, COMPANY_KEYS, DIFFICULTIES, FONT, LOG, PROBLEMS

DASHBOARD = "Dashboard"
COLS = "BCDEFGHIJKLM"
COL_WIDTH = 11.5
RED = "C00000"
CF_BOX = Border(left=EDGE, right=EDGE, top=EDGE, bottom=EDGE)

P = PROBLEMS
L = f"'{LOG}'"


def col(key):
    return f"{P}!${COL[key]}:${COL[key]}"


SOLVED = f'{col("date_solved")},">0"'


def bar(pct_ref, n):
    """Text progress bar of n characters for a 0..1 value."""
    return f'=REPT("█",ROUND(N({pct_ref})*{n},0))&REPT("░",{n}-ROUND(N({pct_ref})*{n},0))'


class Dash:
    def __init__(self, ws):
        self.ws = ws
        self.row = 1

    def put(self, first, last, row, value, font=None, fill_color=None, align="center", border=False,
            fmt=None, valign="center", indent=0):
        ws = self.ws
        if first != last:
            ws.merge_cells(f"{first}{row}:{last}{row}")
        cell = ws[f"{first}{row}"]
        cell.value = value
        cell.font = font or Font(name=FONT, size=10, color="262626")
        cell.alignment = Alignment(horizontal=align, vertical=valign, indent=indent)
        if fmt:
            cell.number_format = fmt
        for c in COLS[COLS.index(first):COLS.index(last) + 1]:
            if fill_color:
                ws[f"{c}{row}"].fill = fill(fill_color)
            if border:
                ws[f"{c}{row}"].border = BOX
        return cell

    def height(self, row, h):
        self.ws.row_dimensions[row].height = h

    def gap(self, h=12):
        self.height(self.row, h)
        self.row += 1

    def section(self, title, first="B", last="M", color=NAVY, row=None):
        r = row or self.row
        self.put(first, last, r, title, Font(name=FONT, size=13, bold=True, color=color), align="left")
        for c in COLS[COLS.index(first):COLS.index(last) + 1]:
            self.ws[f"{c}{r}"].border = Border(bottom=Side(style="medium", color=color))
        self.height(r, 22)
        return r + 1

    def header(self, row, cells):
        """cells: [(first, last, text)]"""
        for first, last, text in cells:
            self.put(first, last, row, text, Font(name=FONT, size=9, bold=True, color="FFFFFF"), NAVY,
                     border=True)
        self.height(row, 18)

    def bar_cell(self, first, last, row, pct_ref, n, color=BLUE):
        self.put(first, last, row, bar(pct_ref, n), Font(name="Consolas", size=9, color=color), border=True,
                 align="left", indent=1)


def build_dashboard(wb):
    if DASHBOARD in wb.sheetnames:
        wb.remove(wb[DASHBOARD])
    ws = wb.create_sheet(DASHBOARD, 1 if "Guide" in wb.sheetnames else 0)
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = 3
    for c in COLS:
        ws.column_dimensions[c].width = COL_WIDTH
    ws.column_dimensions["N"].width = 3
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True

    d = Dash(ws)
    white = lambda size, bold=True, italic=False: Font(name=FONT, size=size, bold=bold, italic=italic,  # noqa
                                                       color="FFFFFF")

    # ------------------------------------------------------------------ banner
    d.put("B", "M", 1, "LeetCode Progress", white(22), NAVY, align="left", indent=1)
    d.height(1, 40)
    d.put("B", "J", 2, "Your interview prep at a glance. Every number updates by itself.",
          white(11, bold=False, italic=True), BLUE, align="left", indent=1)
    d.put("K", "M", 2, "=TODAY()", white(11, bold=True), BLUE, align="right", fmt="dddd d mmm yyyy", indent=1)
    d.height(2, 24)
    d.row = 3
    d.gap(14)

    # ------------------------------------------------------------------ KPI cards
    head, big, cap = d.row, d.row + 1, d.row + 2
    total = f"COUNT({col('id')})"
    kpis = [
        ("SOLVED", f"=COUNT({col('date_solved')})", "0", f'="of "&{total}&" problems"', GREEN),
        ("COMPLETE", f"=IFERROR(COUNT({col('date_solved')})/{total},0)", "0%",
         f'="P1 lists: "&COUNTIFS({col("priority")},"P1",{SOLVED})&" / "&COUNTIF({col("priority")},"P1")', BLUE),
        ("DUE FOR REVIEW", f'=COUNTIF({col("due")},"DUE")', "0",
         f'=IF(COUNTIF({col("due")},"DUE")=0,"all caught up","ask Claude: what should I review?")', ORANGE),
        ("AVG CONFIDENCE", f'=IFERROR(AVERAGE({col("confidence")}),"-")', "0.0",
         f'="solved on your own: "&COUNTIF({col("how")},"On my own")', PURPLE),
        ("SOLVED · 7 DAYS", f'=COUNTIFS({col("date_solved")},">="&(TODAY()-6))', "0",
         f'="last 30 days: "&COUNTIFS({col("date_solved")},">="&(TODAY()-29))', TEAL),
        ("REVIEWS · 7 DAYS", f'=COUNTIFS({L}!$A:$A,">="&(TODAY()-6),{L}!$D:$D,"Review")', "0",
         f'="all time: "&SUM({col("reviews")})', NAVY),
    ]
    for i, (label, value, fmt, caption, color) in enumerate(kpis):
        first, last = COLS[2 * i], COLS[2 * i + 1]
        d.put(first, last, head, label, white(9), color, border=True)
        d.put(first, last, big, value, Font(name=FONT, size=26, bold=True, color=color), TINT[color],
              border=True, fmt=fmt)
        d.put(first, last, cap, caption, Font(name=FONT, size=8, italic=True, color=GREY), TINT[color],
              border=True)
    d.height(head, 20)
    d.height(big, 44)
    d.height(cap, 18)
    due_cell = f"F{big}"
    ws.conditional_formatting.add(due_cell, CellIsRule(operator="greaterThan", formula=["0"],
                                                       font=Font(bold=True, color=RED)))
    ws.conditional_formatting.add(due_cell, CellIsRule(operator="equal", formula=["0"],
                                                       font=Font(bold=True, color=GREEN)))
    d.row = cap + 1
    d.gap(16)

    # ------------------------------------------------------------------ overall bar
    d.row = d.section("Overall progress")
    d.put("B", "M", d.row, bar(f"D{big}", 105), Font(name="Consolas", size=12, color=GREEN), align="left",
          indent=1)
    d.height(d.row, 24)
    d.row += 1
    d.gap(16)

    # ------------------------------------------------------------------ difficulty + lists (side by side)
    top = d.row
    d.section("By difficulty", "B", "G", row=top)
    d.section("By study list", "H", "M", row=top)
    d.header(top + 1, [("B", "B", "Difficulty"), ("C", "C", "Solved"), ("D", "D", "Total"), ("E", "E", "%"),
                       ("F", "G", "Progress"), ("H", "H", "List"), ("I", "I", "Solved"), ("J", "J", "Total"),
                       ("K", "K", "%"), ("L", "M", "Progress")])
    diff_colors = {"Easy": GREEN, "Medium": "BF8F00", "Hard": RED}
    lists = ["Blind 75", "Grind 75", "NeetCode 150", "Top:"]
    list_labels = {"Top:": "Company top"}
    for i in range(4):
        r = top + 2 + i
        if i < len(DIFFICULTIES):
            diff = DIFFICULTIES[i]
            d.put("B", "B", r, diff, white(10), diff_colors[diff], border=True)
            d.put("C", "C", r, f'=COUNTIFS({col("difficulty")},"{diff}",{SOLVED})', border=True)
            d.put("D", "D", r, f'=COUNTIF({col("difficulty")},"{diff}")', border=True)
            d.put("E", "E", r, f"=IFERROR(C{r}/D{r},0)", border=True, fmt="0%")
            d.bar_cell("F", "G", r, f"E{r}", 18, diff_colors[diff])
        name = lists[i]
        crit = f'{col("lists")},"*{name}*"'
        d.put("H", "H", r, list_labels.get(name, name), Font(name=FONT, size=9, bold=True, color="262626"),
              TINT[NAVY], border=True)
        d.put("I", "I", r, f"=COUNTIFS({crit},{SOLVED})", border=True)
        d.put("J", "J", r, f"=COUNTIF({crit})", border=True)
        d.put("K", "K", r, f"=IFERROR(I{r}/J{r},0)", border=True, fmt="0%")
        d.bar_cell("L", "M", r, f"K{r}", 18)
        d.height(r, 20)
    note = top + 6
    d.put("H", "M", note, "Company top = the most-asked problems per company in the last 6 months.",
          Font(name=FONT, size=8, italic=True, color=GREY), align="left")
    d.row = note + 1
    d.gap(16)

    # ------------------------------------------------------------------ companies
    d.row = d.section("By company   ·   Hot = asked with frequency 50 or more")
    d.header(d.row, [("B", "B", "Company"), ("C", "C", "Tagged"), ("D", "D", "Solved"), ("E", "E", "%"),
                     ("F", "G", "Progress"), ("H", "H", "Hot"), ("I", "I", "Hot solved"), ("J", "J", "Hot %"),
                     ("K", "L", "Hot progress"), ("M", "M", "Due")])
    d.row += 1
    for company in COMPANY_KEYS:
        r = d.row
        rng = f"{P}!${COL[company]}:${COL[company]}"
        d.put("B", "B", r, company, Font(name=FONT, size=10, bold=True, color="262626"), TINT[NAVY], border=True)
        d.put("C", "C", r, f'=COUNTIF({rng},">0")', border=True)
        d.put("D", "D", r, f'=COUNTIFS({rng},">0",{SOLVED})', border=True)
        d.put("E", "E", r, f"=IFERROR(D{r}/C{r},0)", border=True, fmt="0%")
        d.bar_cell("F", "G", r, f"E{r}", 18)
        d.put("H", "H", r, f'=COUNTIF({rng},">=50")', border=True)
        d.put("I", "I", r, f'=COUNTIFS({rng},">=50",{SOLVED})', border=True)
        d.put("J", "J", r, f"=IFERROR(I{r}/H{r},0)", border=True, fmt="0%")
        d.bar_cell("K", "L", r, f"J{r}", 18, ORANGE)
        d.put("M", "M", r, f'=COUNTIFS({rng},">0",{col("due")},"DUE")', border=True)
        d.height(r, 20)
        d.row += 1
    company_due = f"M{d.row - len(COMPANY_KEYS)}:M{d.row - 1}"
    d.gap(16)

    # ------------------------------------------------------------------ patterns
    d.row = d.section("By pattern   ·   NeetCode roadmap order: work top to bottom")
    d.header(d.row, [("B", "C", "Pattern"), ("D", "D", "Solved"), ("E", "E", "Total"), ("F", "F", "%"),
                     ("G", "I", "Progress"), ("J", "J", "Avg conf."), ("K", "K", "Due"), ("L", "M", "Status")])
    d.row += 1
    first_pattern = d.row
    for pattern in PATTERNS:
        r = d.row
        d.put("B", "C", r, pattern, Font(name=FONT, size=10, bold=True, color="262626"), TINT[NAVY],
              border=True, align="left", indent=1)
        d.put("D", "D", r, f'=COUNTIFS({col("pattern")},B{r},{SOLVED})', border=True)
        d.put("E", "E", r, f'=COUNTIF({col("pattern")},B{r})', border=True)
        d.put("F", "F", r, f"=IFERROR(D{r}/E{r},0)", border=True, fmt="0%")
        d.bar_cell("G", "I", r, f"F{r}", 28)
        d.put("J", "J", r, f'=IFERROR(AVERAGEIFS({col("confidence")},{col("pattern")},B{r}),"-")', border=True,
              fmt="0.0")
        d.put("K", "K", r, f'=COUNTIFS({col("pattern")},B{r},{col("due")},"DUE")', border=True)
        d.put("L", "M", r, f'=IF(E{r}=0,"",IF(D{r}=0,"Not started",IF(K{r}>0,"Review due",'
                           f'IF(D{r}=E{r},"Done","In progress"))))', border=True)
        d.height(r, 19)
        d.row += 1
    last_pattern = d.row - 1
    status = f"L{first_pattern}:M{last_pattern}"
    for text, color, font_color in (("Done", TINT[GREEN], "375623"), ("Review due", TINT[ORANGE], "843C0C"),
                                    ("In progress", TINT[BLUE], "1F4E79")):
        ws.conditional_formatting.add(status, CellIsRule(operator="equal", formula=[f'"{text}"'],
                                                         fill=cf_fill(color),
                                                         font=Font(bold=True, color=font_color)))
    ws.conditional_formatting.add(status, CellIsRule(operator="equal", formula=['"Not started"'],
                                                     font=Font(italic=True, color="A6A6A6")))
    for rng in (company_due, f"K{first_pattern}:K{last_pattern}"):
        ws.conditional_formatting.add(rng, CellIsRule(operator="greaterThan", formula=["0"], fill=cf_fill("FFC7CE"),
                                                      font=Font(bold=True, color="9C0006")))
    d.gap(16)

    # ------------------------------------------------------------------ activity (side by side)
    top = d.row
    d.section("Recent activity", "B", "G", row=top)
    d.section("Last 8 weeks", "H", "M", row=top)
    d.header(top + 1, [("B", "B", "Date"), ("C", "C", "ID"), ("D", "F", "Problem"), ("G", "G", "Type"),
                       ("H", "H", "Week of"), ("I", "I", "Solved"), ("J", "J", "Reviews"), ("K", "M", "Activity")])
    n_log = f"COUNTA({L}!$A:$A)"
    for k in range(8):
        r = top + 2 + k
        week_fill = TINT[TEAL] if k == 0 else None  # top row = this week
        pick = lambda column: f'=IF({n_log}-{k}<2,"",INDEX({L}!${column}:${column},{n_log}-{k}))'  # noqa: E731
        # Recent-activity cells get their borders from conditional formatting, so unused slots stay invisible
        d.put("B", "B", r, pick("A"), fmt="d mmm")
        d.put("C", "C", r, pick("B"))
        d.put("D", "F", r, f'=IF(C{r}="","",IFERROR(INDEX({P}!$B:$B,MATCH(C{r},{P}!$A:$A,0)),""))',
              align="left", indent=1)
        d.put("G", "G", r, pick("D"))
        d.put("H", "H", r, f"=TODAY()-WEEKDAY(TODAY(),2)+1-7*{k}", border=True, fmt="d mmm",
              fill_color=week_fill)
        d.put("I", "I", r, f'=COUNTIFS({col("date_solved")},">="&H{r},{col("date_solved")},"<"&(H{r}+7))',
              border=True, fill_color=week_fill)
        d.put("J", "J", r, f'=COUNTIFS({L}!$A:$A,">="&H{r},{L}!$A:$A,"<"&(H{r}+7),{L}!$D:$D,"Review")',
              border=True, fill_color=week_fill)
        d.put("K", "M", r, f'=REPT("■",MIN(I{r},25))&REPT("□",MIN(J{r},25-MIN(I{r},25)))',
              Font(name="Consolas", size=10, color=TEAL), border=True, align="left", indent=1,
              fill_color=week_fill)
        d.height(r, 19)
    ws.conditional_formatting.add(f"B{top + 2}:G{top + 9}",
                                  FormulaRule(formula=[f'$C{top + 2}<>""'], border=CF_BOX))
    types = f"G{top + 2}:G{top + 9}"
    ws.conditional_formatting.add(types, CellIsRule(operator="equal", formula=['"Solve"'],
                                                    font=Font(bold=True, color="375623")))
    ws.conditional_formatting.add(types, CellIsRule(operator="equal", formula=['"Review"'],
                                                    font=Font(bold=True, color="843C0C")))
    d.row = top + 10
    d.put("H", "M", d.row, "■ = solved   □ = reviewed.   Top row = this week.",
          Font(name=FONT, size=8, italic=True, color=GREY), align="left")
    d.put("B", "G", d.row, "From the Review Log sheet (filled by Claude / tracker.py).",
          Font(name=FONT, size=8, italic=True, color=GREY), align="left")
    return ws
