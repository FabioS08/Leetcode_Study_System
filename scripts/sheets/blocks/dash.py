from __future__ import annotations

from workbook import BLUE, FONT, MONO_FONT, NAVY

from openpyxl.worksheet.worksheet import Worksheet
from openpyxl.styles import Alignment, Font
from openpyxl.cell.cell import Cell

from sheets.blocks.canvas import Canvas

from typing import Any


DASH_COLS = "BCDEFGHIJKLM"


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
        super().__init__(ws, DASH_COLS, gap_height=12)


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