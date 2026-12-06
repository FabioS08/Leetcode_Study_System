from workbook import BLUE, FONT, GREEN, GREY, GUIDE, HEADER_COLOR, LEVEL_COLORS, MONO_FONT, NAVY, ORANGE, TINT, interval_ref

from openpyxl.worksheet.worksheet import Worksheet
from openpyxl.styles import Alignment, Font
from openpyxl import Workbook

from sheets.canvas import Canvas, setup_page
from sheets import guide_content as text

from typing import Any

import math


COLS = "BCDEFG"                     # The content columns, where A is a left margin
COL_WIDTH = 24
CHARS_PER_WIDTH = 1.2               # Slightly conservative, so wrapped text never gets clipped
LINE_HEIGHT = 13.5

Card = tuple[str, str, str, bool]   # (Title, Body, Colour, Monospace body)


def text_height(value: str, span_cols: int, size: float = 10) -> float:

    '''
    Row height needed to show a wrapped text.

    Parameters
    ----------
    value : str
        The text.
    
    span_cols : int
        How many content columns the text spans.
    
    size : float
        The font size.

    Returns
    -------
    float
        The height in points.
    '''
    
    chars = COL_WIDTH * span_cols * CHARS_PER_WIDTH * (10 / size)
    lines = sum(max(1, math.ceil(len(line) / chars)) for line in value.split("\n"))
    
    return lines * LINE_HEIGHT * size / 10 + 10


class Guide(Canvas):

    '''
    Drawing primitives of the Guide sheet: banner, sections, paragraphs, cards and tables.
    '''

    def __init__(self, ws: Worksheet) -> None:
        super().__init__(ws, COLS, gap_height = 10)


    def merge(self, first: str, last: str, row: int, value: Any, font: Font, fill_color: str | None = None, align: str = "left", border: bool = False, height: float | None = None,
              valign: str | None = None) -> None:
        
        '''
        Write a wrapped text across first..last, growing the row to the given height.

        Parameters
        ----------
        first : str
            The first column.
        
        last : str
            The last column.
        
        row : int
            The row.
        
        value : object
            The text or formula.
        
        font : Font
            The font.
        
        fill_color : str or None
            Background colour.
        
        align : str
            Horizontal alignment; left-aligned text gets an indent.
        
        border : bool
            Whether to box the cells.
        
        height : float or None
            Minimum row height; the text is then top-aligned unless valign says otherwise.
        
        valign : str or None
            Vertical alignment override.

        Returns
        -------
        None
        '''

        alignment = Alignment(horizontal = align, vertical = valign or ("top" if height else "center"), wrap_text = True, indent = 1 if align == "left" else 0)
        self.write(first, last, row, value, font, alignment, fill_color, border)

        if height:
            self.height(row, max(self.ws.row_dimensions[row].height or 0, height))


    def banner(self, title: str, subtitle: str) -> None:
        
        '''
        Title and subtitle bars at the top of the sheet.

        Parameters
        ----------
        title : str
            The title.

        subtitle : str
            The subtitle.

        Returns
        -------
        None
        '''

        self.merge("B", "G", self.row, title, Font(name = FONT, size = 22, bold = True, color = "FFFFFF"), NAVY)
        self.height(self.row, 40)
        self.row += 1
        self.merge("B", "G", self.row, subtitle, Font(name = FONT, size = 11, italic = True, color = "FFFFFF"), BLUE)
        self.height(self.row, 24)
        self.row += 1
        self.gap(16)


    def section(self, title: str, color: str = NAVY) -> None:

        '''
        Underlined section title.

        Parameters
        ----------
        title : str
            The title.

        color : str
            Text and underline colour.

        Returns
        -------
        None
        '''
        
        self.merge("B", "G", self.row, title, Font(name=FONT, size=14, bold=True, color=color))
        self.underline("B", "G", self.row, color)
        self.height(self.row, 24)
        self.row += 1
        self.gap(6)


    def paragraph(self, value: str, italic: bool = False, size: float = 10, color: str = "262626") -> None:
        
        '''
        Full-width wrapped paragraph.

        Parameters
        ----------
        value : str
            The text.
        
        italic : bool
            Whether to italicize it.
        
        size : float
            The font size.
        
        color : str
            The text colour.

        Returns
        -------
        None
        '''
        
        font = Font(name = FONT, size = size, italic = italic, color = color)
        self.merge("B", "G", self.row, value, font, height = text_height(value, len(COLS), size))
        self.row += 1


    def _card(self, first: str, last: str, card: Card, height: float) -> None:
       
        '''
        Draw one card on the current row and the next one.

        Parameters
        ----------
        first : str
            The first column.
       
        last : str
            The last column.
        
        card : tuple
            (title, body, colour, monospace body).
        
        height : float
            Height of the body row.

        Returns
        -------
        None
        '''
        
        title, body, color, mono = card
        self.merge(first, last, self.row, title, Font(name = FONT, size = 11, bold = True, color = "FFFFFF"), color,
                   align = "center", border = True)
        body_font = Font(name = MONO_FONT, size = 9) if mono else Font(name = FONT, size = 10, color = "262626")
        self.merge(first, last, self.row + 1, body, body_font, TINT[color], border = True, height = height)


    def cards(self, cards: list[Card], span: int) -> None:

        '''
        Cards laid out left to right: a coloured title row above a tinted body row.

        Parameters
        ----------
        cards : list of tuple
            (title, body, colour, monospace body) per card.
        
        span : int
            How many columns each card is wide.

        Returns
        -------
        None
        '''
        
        head = self.row
        height = max(text_height(body, span, 9 if mono else 10) for _title, body, _color, mono in cards)
        
        for i, card in enumerate(cards):
            self._card(self.cols[i * span], self.cols[i * span + span - 1], card, height)
        
        self.height(head, 22)
        self.row += 2


    def _table_row(self, values: list[Any], spans: list[int], fonts: list[Font], fills: list[str | None]) -> None:
        
        '''
        Draw one table row on the current row: one-column fields centred, wider ones left-aligned.

        Parameters
        ----------
        values : list
            The field values.
        
        spans : list of int
            How many columns each field occupies.
        
        fonts : list of Font
            The font of each field.
        
        fills : list of str or None
            The background colour of each field.

        Returns
        -------
        None
        '''

        col = 0
        
        for value, span, font, fill_color in zip(values, spans, fonts, fills):
            first, last = self.cols[col], self.cols[col + span - 1]
            self.merge(first, last, self.row, value, font, fill_color, align = "center" if span == 1 else "left", border = True)
            col += span


    def _body_row(self, values: list[Any], spans: list[int], label_color: str | None, has_fills: bool) -> None:
       
        '''
        Draw one table body row, size it to its tallest field and move to the next row.

        Parameters
        ----------
        values : list
            The field values.
       
        spans : list of int
            How many columns each field occupies.
        
        label_color : str or None
            Background colour of the first field (it is then bold white).
        
        has_fills : bool
            Whether the table colours its first field at all.

        Returns
        -------
        None
        '''
        
        fonts = [_table_font(value, i, label_color, has_fills) for i, value in enumerate(values)]
        self._table_row(values, spans, fonts, [label_color] + [None] * (len(values) - 1))
        self.height(self.row, max(20, max(text_height(str(v), s) for v, s in zip(values, spans))))
        self.row += 1

    
    def table(self, headers: list[str], rows: list[list[Any]], spans: list[int], fills: list[str] | None = None) -> None:
        
        '''
        Simple boxed table with a navy header row.

        Parameters
        ----------
        headers : list of str
            The header texts.
        
        rows : list of list
            The body rows.
        
        spans : list of int
            How many columns each field occupies.
        
        fills : list of str or None
            Per-row colour of the first field, which is then bold white.

        Returns
        -------
        None
        '''
        
        header_font = Font(name = FONT, size = 10, bold = True, color = "FFFFFF")
        self._table_row(headers, spans, [header_font] * len(headers), [NAVY] * len(headers))
        self.height(self.row, 20)
        self.row += 1

        for n, values in enumerate(rows):
            self._body_row(values, spans, fills[n] if fills else None, bool(fills))


def _table_font(value: Any, i: int, label_color: str | None, bold_label: bool) -> Font:
   
    '''
    Font of a table body field: monospace for commands, bold white for a coloured first field.

    Parameters
    ----------
    value : object
        The field value.
   
    i : int
        The field index.
    
    label_color : str or None
        The colour of the row's first field.
    
    bold_label : bool
        Whether the first field is bold.

    Returns
    -------
    Font
        The font.
    '''
    
    if isinstance(value, str) and value.startswith("python "):
        return Font(name = MONO_FONT, size = 9)
    
    is_label = i == 0
    
    return Font(name = FONT, size = 10, bold = is_label and bold_label, color = "FFFFFF" if is_label and label_color else "262626")


def _study_loop(g: Guide) -> None:

    '''
    The six steps of the study loop, as cards.

    Parameters
    ----------
    g : Guide
        The Guide canvas.

    Returns
    -------
    None
    '''
    
    g.section(text.LOOP_TITLE)
    g.cards(text.LOOP_CARDS, span = 1)
    g.gap(18)


def _after_solving(g: Guide) -> None:

    '''
    The three ways to log a solve.

    Parameters
    ----------
    g : Guide
        The Guide canvas.

    Returns
    -------
    None
    '''
    
    g.section(text.SOLVED_TITLE, GREEN)
    g.paragraph(text.SOLVED_INTRO)
    g.gap(6)
    g.cards(text.SOLVED_CARDS, span = 2)
    g.gap(6)
    g.paragraph(text.SOLVED_NOTE, italic = True, color = "385723")
    g.gap(18)


def _when_due(g: Guide) -> None:

    '''
    How to review a due problem and the three ways to log it.

    Parameters
    ----------
    g : Guide
        The Guide canvas.

    Returns
    -------
    None
    '''
    
    g.section(text.REVIEW_TITLE, ORANGE)
    g.paragraph(text.REVIEW_STEPS)
    g.gap(6)
    g.cards(text.REVIEW_CARDS, span = 2)
    g.gap(6)
    g.paragraph(text.REVIEW_NOTE, italic = True, color = "843C0C")
    g.gap(18)


def _rating_scales(g: Guide) -> None:
    
    '''
    The confidence scale (with the live intervals from Settings) and the How Solved values.

    Parameters
    ----------
    g : Guide
        The Guide canvas.

    Returns
    -------
    None
    '''
    
    g.section(text.SCALES_TITLE)
    confidence_rows = [[level, meaning, f"={interval_ref(level)}"] for level, meaning in enumerate(text.CONFIDENCE_MEANINGS, start = 1)]
    g.table(text.CONFIDENCE_HEADERS, confidence_rows, spans = [1, 4, 1], fills = LEVEL_COLORS)
    g.gap(8)
    g.table(text.HOW_SOLVED_HEADERS, text.HOW_SOLVED_ROWS, spans = [1, 5])
    g.paragraph(text.SCALES_NOTE, italic = True, size = 9, color = GREY)
    g.gap(18)


def _legend(g: Guide) -> None:

    '''
    What the Problems header colours mean, plus Priority, company columns and colours.

    Parameters
    ----------
    g : Guide
        The Guide canvas.

    Returns
    -------
    None
    '''

    g.section(text.LEGEND_TITLE)
    for kind, label, explanation in text.LEGEND:
    
        g.merge("B", "B", g.row, label, Font(name=FONT, size=10, bold=True, color="FFFFFF"), HEADER_COLOR[kind],
                align="center", border=True)
        g.merge("C", "G", g.row, explanation, Font(name=FONT, size=10, color="262626"), border=True,
                height=max(22, text_height(explanation, 5)), valign="center")
        g.row += 1
    
    g.gap(6)
    g.paragraph(text.LEGEND_NOTE)
    g.gap(18)


def _commands(g: Guide) -> None:

    '''
    Cheat sheet of the command-line commands.

    Parameters
    ----------
    g : Guide
        The Guide canvas.

    Returns
    -------
    None
    '''
    
    g.section(text.COMMANDS_TITLE)
    g.table(text.COMMANDS_HEADERS, text.COMMANDS, spans = [3, 3])
    g.gap(18)


def build_guide(wb: Workbook) -> Worksheet:

    '''
    (Re)create the Guide sheet as the first sheet of the tracker.

    Parameters
    ----------
    wb : Workbook
        The tracker.

    Returns
    -------
    Worksheet
        The Guide sheet.
    '''
    
    if GUIDE in wb.sheetnames:
        del wb[GUIDE]
    
    ws = wb.create_sheet(GUIDE, 0)
    setup_page(ws, COLS, COL_WIDTH)
    
    g = Guide(ws)
    g.banner(*text.BANNER)
    _study_loop(g)
    _after_solving(g)
    _when_due(g)
    _rating_scales(g)
    _legend(g)
    _commands(g)
    g.paragraph(text.SOURCES, italic = True, size = 9, color = GREY)

    return ws