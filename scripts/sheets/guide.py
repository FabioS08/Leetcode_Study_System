from workbook import FONT, GREEN, GREY, GUIDE, HEADER_COLOR, LEVEL_COLORS, ORANGE, interval_ref

from openpyxl.worksheet.worksheet import Worksheet
from openpyxl.styles import Font
from openpyxl import Workbook

from sheets.blocks import GUIDE_COLS as COLS, GUIDE_COL_WIDTH as COL_WIDTH, Guide, setup_page, text_height
from sheets import guide_content as text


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