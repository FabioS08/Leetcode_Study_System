from openpyxl.utils import column_index_from_string, get_column_letter
from openpyxl.worksheet.properties import PageSetupProperties
from openpyxl.styles import Alignment, Border, Font, Side
from openpyxl.worksheet.worksheet import Worksheet
from openpyxl.cell.cell import Cell

from workbook import BOX, fill

from typing import Any


MARGIN_WIDTH = 3


def setup_page(ws: Worksheet, cols: str, width: float) -> None:

    '''
    Hide the grid, size the content columns between two narrow margins and print landscape, one page wide.

    Parameters
    ----------
    ws : Worksheet
        The sheet.

    cols : str
        The content columns, e.g. "BCDEFG" (column A is the left margin).
    
    width : float
        The width of each content column.

    Returns
    -------
    None
    '''
    
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = MARGIN_WIDTH
    
    for col in cols:
        ws.column_dimensions[col].width = width
    
    ws.column_dimensions[get_column_letter(column_index_from_string(cols[-1]) + 1)].width = MARGIN_WIDTH
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage = True)


class Canvas:

    def __init__(self, ws: Worksheet, cols: str, gap_height: float) -> None:

        '''
        Start drawing on the first row.

        Parameters
        ----------
        ws : Worksheet
            The sheet to draw on.

        cols : str
            The content columns, e.g. "BCDEFG".
        
        gap_height : float
            Default height of the empty rows added by gap().

        Returns
        -------
        None
        '''
        
        self.ws = ws
        self.cols = cols
        self.gap_height = gap_height
        self.row = 1


    def span(self, first: str, last: str) -> str:

        '''
        Columns from first to last, both included.

        Parameters
        ----------
        first : str
            The first column.
        
        last : str
            The last column.

        Returns
        -------
        str
            The column letters.
        '''
        
        return self.cols[self.cols.index(first):self.cols.index(last) + 1]


    def write(self, first: str, last: str, row: int, value: Any, font: Font, alignment: Alignment, fill_color: str | None = None, border: bool = False, fmt: str | None = None) -> Cell:
        
        '''
        Merge first..last on a row and write a styled value in it.

        Parameters
        ----------
        first : str
            The first column.
        
        last : str
            The last column (merged with first when different).
        
        row : int
            The row.
        
        value : object
            The value or formula.
        
        font : Font
            The font.
        
        alignment : Alignment
            The alignment.
        
        fill_color : str or None
            Background colour of every merged cell.
        
        border : bool
            Whether to box every merged cell.
        
        fmt : str or None
            Number format.

        Returns
        -------
        Cell
            The top-left cell.
        '''

        if first != last:
            self.ws.merge_cells(f"{first}{row}:{last}{row}")
        
        cell = self.ws[f"{first}{row}"]
        cell.value = value
        cell.font = font
        cell.alignment = alignment
        
        if fmt:
            cell.number_format = fmt
        
        for col in self.span(first, last):
        
            if fill_color:
                self.ws[f"{col}{row}"].fill = fill(fill_color)
        
            if border:
                self.ws[f"{col}{row}"].border = BOX
        
        return cell


    def underline(self, first: str, last: str, row: int, color: str) -> None:
       
        '''
        Draw a medium bottom border under first..last.

        Parameters
        ----------
        first : str
            The first column.
       
        last : str
            The last column.
       
         row : int
            The row.
        
        color : str
            The border colour.

        Returns
        -------
        None
        '''
        
        for col in self.span(first, last):
            self.ws[f"{col}{row}"].border = Border(bottom=Side(style="medium", color=color))


    def height(self, row: int, h: float) -> None:
        
        '''
        Set a row height.

        Parameters
        ----------
        row : int
            The row.

                    h : float
            The height in points.

        Returns
        -------
        None
        '''

        self.ws.row_dimensions[row].height = h


    def gap(self, h: float | None = None) -> None:

        '''
        Leave the current row empty and move to the next one.

        Parameters
        ----------
        h : float or None
            The empty row's height (default: gap_height).

        Returns
        -------
        None
        '''
       
        self.height(self.row, h or self.gap_height)
        self.row += 1