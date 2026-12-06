from openpyxl.styles import Border, PatternFill, Side

FONT = "Arial"
MONO_FONT = "Consolas"

NAVY, BLUE, TEAL, PURPLE, GREEN, ORANGE, GREY = ("1F3864", "2F75B5", "1F7A7A", "7030A0", "548235", "C55A11", "595959")
FORMULA_GREY = "7F7F7F"
TINT = {NAVY: "DDE3EE", BLUE: "DDEBF7", TEAL: "DCEFEF", PURPLE: "EDE2F6", GREEN: "E2EFDA", ORANGE: "FCE4D6", GREY: "F2F2F2"}
LEVEL_COLORS = ["C00000", "ED7D31", "BF8F00", "70AD47", "375623"]       # confidence 1..5
HEADER_COLOR = {"ref": NAVY, "input": BLUE, "formula": FORMULA_GREY}    # Problems headers by column kind

EDGE = Side(style = "thin", color = "BFBFBF")
BOX = Border(left = EDGE, right = EDGE, top = EDGE, bottom = EDGE)
THIN = Side(style = "thin", color = "D9D9D9")
GRID = Border(left = THIN, right = THIN, top = THIN, bottom = THIN)     # Problems rows
DATE_FMT = "yyyy-mm-dd"


def fill(color: str) -> PatternFill:
    
    '''
    Solid cell fill.

    Parameters
    ----------
    color : str
        RGB hex colour, e.g. "1F3864".

    Returns
    -------
    PatternFill
        The fill.
    '''
    
    return PatternFill("solid", fgColor=color)


def cf_fill(color: str) -> PatternFill:
   
    '''
    Solid fill for conditional formatting: Excel reads a solid dxf fill from bgColor, LibreOffice from fgColor.

    Parameters
    ----------
    color : str
        RGB hex colour.

    Returns
    -------
    PatternFill
        The fill, with both colours set.
    '''

    return PatternFill("solid", fgColor = color, bgColor = color)