"""The Guide sheet of LeetCode_Tracker.xlsx: a one-page, card-style how-to."""

import math

from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from tracker_core import FONT, HEADER_FILL, SETTINGS

GUIDE = "Guide"
COLS = "BCDEFG"  # content columns; A is a left margin
COL_WIDTH = 24
CHARS_PER_WIDTH = 1.2  # slightly conservative, so wrapped text never gets clipped
LINE_HEIGHT = 13.5

NAVY, BLUE, TEAL, PURPLE, GREEN, ORANGE, GREY = (
    "1F3864", "2F75B5", "1F7A7A", "7030A0", "548235", "C55A11", "595959")
TINT = {NAVY: "DDE3EE", BLUE: "DDEBF7", TEAL: "DCEFEF", PURPLE: "EDE2F6", GREEN: "E2EFDA", ORANGE: "FCE4D6",
        GREY: "F2F2F2"}

EDGE = Side(style="thin", color="BFBFBF")
BOX = Border(left=EDGE, right=EDGE, top=EDGE, bottom=EDGE)


def fill(color):
    return PatternFill("solid", fgColor=color)


def cf_fill(color):
    """Fill for conditional formatting: Excel reads a solid dxf fill from bgColor, LibreOffice from fgColor."""
    return PatternFill("solid", fgColor=color, bgColor=color)


def text_height(text, span_cols, size=10):
    chars = COL_WIDTH * span_cols * CHARS_PER_WIDTH * (10 / size)
    lines = sum(max(1, math.ceil(len(line) / chars)) for line in text.split("\n"))
    return lines * LINE_HEIGHT * size / 10 + 10


class Guide:
    def __init__(self, ws):
        self.ws = ws
        self.row = 1

    def merge(self, first, last, row, value, font, fill_color=None, align="left", border=False, height=None,
              valign=None):
        ws = self.ws
        ref = f"{first}{row}:{last}{row}"
        if first != last:
            ws.merge_cells(ref)
        cell = ws[f"{first}{row}"]
        cell.value = value
        cell.font = font
        cell.alignment = Alignment(horizontal=align, vertical=valign or ("top" if height else "center"),
                                   wrap_text=True, indent=1 if align == "left" else 0)
        for col in COLS[COLS.index(first):COLS.index(last) + 1]:
            c = ws[f"{col}{row}"]
            if fill_color:
                c.fill = fill(fill_color)
            if border:
                c.border = BOX
        if height:
            ws.row_dimensions[row].height = max(ws.row_dimensions[row].height or 0, height)

    def gap(self, height=10):
        self.ws.row_dimensions[self.row].height = height
        self.row += 1

    def banner(self, title, subtitle):
        self.merge("B", "G", self.row, title, Font(name=FONT, size=22, bold=True, color="FFFFFF"), NAVY)
        self.ws.row_dimensions[self.row].height = 40
        self.row += 1
        self.merge("B", "G", self.row, subtitle, Font(name=FONT, size=11, italic=True, color="FFFFFF"), BLUE)
        self.ws.row_dimensions[self.row].height = 24
        self.row += 1
        self.gap(16)

    def section(self, title, color=NAVY):
        self.merge("B", "G", self.row, title, Font(name=FONT, size=14, bold=True, color=color))
        for col in COLS:
            self.ws[f"{col}{self.row}"].border = Border(bottom=Side(style="medium", color=color))
        self.ws.row_dimensions[self.row].height = 24
        self.row += 1
        self.gap(6)

    def paragraph(self, text, italic=False, size=10, color="262626"):
        font = Font(name=FONT, size=size, italic=italic, color=color)
        self.merge("B", "G", self.row, text, font, height=text_height(text, len(COLS), size))
        self.row += 1

    def cards(self, cards, span):
        """cards: [(title, body, color, monospace_body)] laid out left to right, each `span` columns wide."""
        head, body = self.row, self.row + 1
        height = max(text_height(text, span, 9 if mono else 10) for _t, text, _c, mono in cards)
        for i, (title, text, color, mono) in enumerate(cards):
            first, last = COLS[i * span], COLS[i * span + span - 1]
            self.merge(first, last, head, title, Font(name=FONT, size=11, bold=True, color="FFFFFF"), color,
                       align="center", border=True)
            body_font = Font(name="Consolas", size=9) if mono else Font(name=FONT, size=10, color="262626")
            self.merge(first, last, body, text, body_font, TINT[color], border=True, height=height)
        self.ws.row_dimensions[head].height = 22
        self.row += 2

    def table(self, headers, rows, spans, fills=None):
        """Simple table; spans = number of columns each field occupies; fills = per-row colour of field 0."""
        def place(values, row, font_for, fill_for):
            col = 0
            for i, (value, span) in enumerate(zip(values, spans)):
                first, last = COLS[col], COLS[col + span - 1]
                self.merge(first, last, row, value, font_for(i), fill_for(i), align="center" if span == 1
                           else "left", border=True)
                col += span

        place(headers, self.row, lambda i: Font(name=FONT, size=10, bold=True, color="FFFFFF"), lambda i: NAVY)
        self.ws.row_dimensions[self.row].height = 20
        self.row += 1
        for n, values in enumerate(rows):
            color = fills[n] if fills else None
            place(values, self.row,
                  lambda i: Font(name="Consolas", size=9) if isinstance(values[i], str) and
                  values[i].startswith("python ") else Font(name=FONT, size=10, bold=i == 0 and bool(fills),
                                                            color="FFFFFF" if i == 0 and color else "262626"),
                  lambda i: color if i == 0 and color else None)
            longest = max(text_height(str(v), s) for v, s in zip(values, spans))
            self.ws.row_dimensions[self.row].height = max(20, longest)
            self.row += 1


def build_guide(wb):
    if GUIDE in wb.sheetnames:
        del wb[GUIDE]
    ws = wb.create_sheet(GUIDE, 0)
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = 3
    for col in COLS:
        ws.column_dimensions[col].width = COL_WIDTH
    ws.column_dimensions["H"].width = 3
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True

    g = Guide(ws)
    g.banner("LeetCode Tracker", "Pick  →  Solve  →  Log it  →  Review when due.   This page explains each step.")

    # ------------------------------------------------------------------ loop
    g.section("Your study loop")
    g.cards([
        ("1 · PICK", "Choose what to solve next.\n\n• Problems sheet: filter by Priority (P1 first), Pattern or a "
                     "company column\n• or ask Claude: \"what should I do next?\"", NAVY, False),
        ("2 · START", "In Claude Code:\n\n/new-problem 42\n\nCreates the folder, description and solution.py stub, "
                      "and marks the row In Progress.", BLUE, False),
        ("3 · SOLVE", "Write your solution in solution.py.\n\n• Time yourself, you'll log the minutes\n• Aim for "
                      "the optimal time complexity", TEAL, False),
        ("4 · STUCK?", "In Claude Code:\n\n/hint 42 <your idea>\n\nYou get a small nudge, never the solution. Say "
                       "\"more\" for a stronger one.", PURPLE, False),
        ("5 · LOG IT", "Record the solve: see \"Once you've solved a problem\" below.\n\nThis fills the Dashboard "
                       "and schedules your first review.", GREEN, False),
        ("6 · REVIEW", "When the row shows DUE, re-solve it from scratch and log the review: see \"When a problem "
                       "is due\" below.", ORANGE, False),
    ], span=1)
    g.gap(18)

    # ------------------------------------------------------------------ after solving
    g.section("✅  Once you've solved a problem", GREEN)
    g.paragraph("Logging takes 30 seconds. Pick ONE of these three ways; they all do the same thing.")
    g.gap(6)
    g.cards([
        ("A · Tell Claude  (easiest)",
         "In Claude Code, just write what happened, e.g.:\n\n\"I solved 42 on my own in 25 min, O(n) time, O(1) "
         "space, confidence 4. Key insight: always move the pointer on the shorter wall.\"\n\nClaude fills in the "
         "row and the Review Log. If you leave something out, it asks.", GREEN, False),
        ("B · Command line",
         "Close this Excel file first, then from the repo folder:\n\n"
         "python scripts/tracker.py solve 42\n  --how \"On my own\" --time 25\n  --tc \"O(n)\" --sc \"O(1)\"\n"
         "  --confidence 4\n  --insight \"move the shorter wall\"\n\n(all on one line)", GREEN, True),
        ("C · By hand, here in Excel",
         "On the problem's row in the Problems sheet, fill in:\n\n• Status → Solved\n• Date Solved → today "
         "(Ctrl + ;)\n• How Solved, Time (min), Time Cx, Space Cx\n• Confidence (1-5): see the scale below\n"
         "• Key Insight: the trick, in your own words\n• Notes / Mistakes: what tripped you up\n\nLeave Reviews at "
         "0 and Last Reviewed empty.", GREEN, False),
    ], span=2)
    g.gap(6)
    g.paragraph("What happens next:  Next Review is calculated for you (Date Solved + the interval for your "
                "confidence). On that day, Review Due turns red (DUE) and the Dashboard's \"Due for Review\" "
                "counter goes up. Then commit your solution to git as usual.", italic=True, color="385723")
    g.gap(18)

    # ------------------------------------------------------------------ review
    g.section("🔁  When a problem is due for review", ORANGE)
    g.paragraph("1.  Find what's due: the Dashboard's \"Due for Review\" counter, filter the Problems sheet on "
                "Review Due = DUE, or ask Claude \"what should I review?\".\n2.  Re-solve it from scratch in a "
                "blank file. Don't look at your old solution or your Key Insight first.\n3.  Log the review, "
                "again in one of three ways:")
    g.gap(6)
    g.cards([
        ("A · Tell Claude",
         "\"I reviewed 42, confidence 5.\"\n\nIf you couldn't do it:\n\"I failed 42.\"  → it is marked Needs Redo "
         "and stays DUE until you solve it again.", ORANGE, False),
        ("B · Command line",
         "python scripts/tracker.py review 42\n  --confidence 5\n\nAdd --redo if you failed it.\nAdd --notes "
         "\"...\" to record what you forgot.", ORANGE, True),
        ("C · By hand, here in Excel",
         "• Reviews → add 1\n• Last Reviewed → today (Ctrl + ;)\n• Confidence → your new rating\n• Status → Needs "
         "Redo if you failed it\n• Optional: add a row to the Review Log sheet", ORANGE, False),
    ], span=2)
    g.gap(6)
    g.paragraph("Each review pushes the next one further out:  interval × (1 + Reviews).  For example, a "
                "confidence-5 problem reviewed twice comes back after 30 × 3 = 90 days.", italic=True,
                color="843C0C")
    g.gap(18)

    # ------------------------------------------------------------------ scales
    g.section("How to rate yourself")
    g.table(
        ["Confidence", "What it means", "First review after (days)"],
        [[1, "Couldn't solve it / no idea where to start", f"={SETTINGS}!B5"],
         [2, "Solved only with heavy hints, or after reading the solution", f"={SETTINGS}!B6"],
         [3, "Solved it, but slowly or with bugs", f"={SETTINGS}!B7"],
         [4, "Solved it cleanly, with a little hesitation", f"={SETTINGS}!B8"],
         [5, "Instant: could explain it in an interview", f"={SETTINGS}!B9"]],
        spans=[1, 4, 1],
        fills=["C00000", "ED7D31", "BF8F00", "70AD47", "375623"])
    g.gap(8)
    g.table(
        ["How Solved", "Use it when…"],
        [["On my own", "No hints, no peeking. Using /hint with only a level-1 question still counts."],
         ["With hints", "/hint or the LeetCode hints got you unstuck."],
         ["Saw solution", "You read or watched the solution. Also set Confidence to 2 or lower so it comes "
                          "back soon."]],
        spans=[1, 5])
    g.paragraph("The intervals can be changed in the Settings sheet (blue numbers).", italic=True, size=9,
                color=GREY)
    g.gap(18)

    # ------------------------------------------------------------------ legend
    g.section("Reading the Problems sheet")
    legend = [
        (HEADER_FILL["ref"].fgColor.rgb[-6:], "Dark blue header",
         "Filled in for you: ID, Problem (click it to open LeetCode), Difficulty, Pattern, Topics, Lists, company "
         "columns, Folder. You may change Pattern if you classify a problem differently."),
        (HEADER_FILL["input"].fgColor.rgb[-6:], "Blue header",
         "Your progress. These are the columns you fill in."),
        (HEADER_FILL["formula"].fgColor.rgb[-6:], "Grey header",
         "Formulas: Priority, Companies, Next Review, Review Due. Never type over them."),
    ]
    for color, label, text in legend:
        g.merge("B", "B", g.row, label, Font(name=FONT, size=10, bold=True, color="FFFFFF"), color,
                align="center", border=True)
        g.merge("C", "G", g.row, text, Font(name=FONT, size=10, color="262626"), border=True,
                height=max(22, text_height(text, 5)), valign="center")
        g.row += 1
    g.gap(6)
    g.paragraph("Priority:  P1 = Blind 75 or Grind 75 (start here)  ·  P2 = NeetCode 150  ·  P3 = extra "
                "problems the companies ask a lot.\nCompany columns:  how often that company asks the problem "
                "(0-100, all time). Blank = not tagged. 50 or more = asked a lot.\nColours:  a green row = solved  "
                "·  red DUE = review today  ·  Flag Review = Yes forces a problem into the due list.")
    g.gap(18)

    # ------------------------------------------------------------------ commands
    g.section("Command cheat sheet  (run from the repo folder, with this file closed)")
    g.table(
        ["Command", "What it does"],
        [["python scripts/tracker.py next -n 5", "Suggests what to solve next (add --company Meta, "
                                                  "--pattern Trees or --difficulty Medium)"],
         ["python scripts/tracker.py due", "Lists the problems to review today"],
         ["python scripts/tracker.py solve 42 ...", "Logs a solve (see \"Once you've solved a problem\")"],
         ["python scripts/tracker.py review 42 --confidence 4", "Logs a review (--redo if you failed it)"],
         ["python scripts/tracker.py readme", "Rebuilds README.md from your problem folders"],
         ["python scripts/build_tracker.py --refresh-companies", "Updates the company frequencies, keeps your "
                                                                 "progress"]],
        spans=[3, 3])
    g.gap(18)

    # ------------------------------------------------------------------ sources
    g.paragraph("Sources:  Blind 75 (original list) · Grind 75 (techinterviewhandbook.org/grind75) · NeetCode 150 "
                "(neetcode.io) · company tags from github.com/liquidslr/leetcode-company-wise-problems (scraped "
                "from LeetCode Premium, so treat the frequencies as a guide, not exact numbers). Problems marked "
                "(Premium) need LeetCode Premium.", italic=True, size=9, color=GREY)
    return ws
