from __future__ import annotations

from workbook.layout import DROPDOWN_FIRST_ROW, DROPDOWNS, PROBLEMS, SETTINGS, column_range
from workbook.blocks import Dropdown

from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.worksheet import Worksheet
from openpyxl import Workbook, load_workbook

from utils import TRACKER_PATH

from pathlib import Path


def open_tracker(path: Path = TRACKER_PATH) -> Workbook:
    
    '''
    Load the tracker.

    Parameters
    ----------
    path : Path
        The workbook to open.

    Returns
    -------
    Workbook
        The loaded workbook.
    '''
    
    if not path.exists():
        raise SystemExit(f"{path.name} not found -> Run the following command: python scripts/build_tracker.py")
   
    return load_workbook(path)


def save_tracker(wb: Workbook, path: Path | str = TRACKER_PATH) -> None:
    
    '''
    Save the tracker, asking Excel to recalculate every formula when the file is next opened.

    Parameters
    ----------
    wb : Workbook
        The tracker.
    
    path : Path or str
        Where to save it.

    Returns
    -------
    None
    '''

    apply_validations(wb)
    wb.calculation.fullCalcOnLoad = True
   
    try:
      
        wb.save(path)
    
    except PermissionError:
        raise SystemExit(f"Can not write {Path(path).name}: close it in Excel and run the command again.")


def _last_list_row(settings: Worksheet, col: str) -> int:
   
    '''
    Last row of a Settings dropdown list (lists are contiguous from DROPDOWN_FIRST_ROW).

    Parameters
    ----------
    settings : Worksheet
        The Settings sheet.
   
     col : str
        The list's column.

    Returns
    -------
    int
        The row of the last value.
    '''
    
    last = DROPDOWN_FIRST_ROW
    while settings[f"{col}{last + 1}"].value not in (None, ""):
        last += 1
    
    return last


def _add_dropdown(wb: Workbook, ws: Worksheet, dropdown: Dropdown) -> None:

    '''
    Point a defined name at a Settings list and use it as a Problems dropdown.

    Parameters
    ----------
    wb : Workbook
        The tracker.

    ws : Worksheet
        The Problems sheet.

    dropdown : Dropdown
        The list and the column it applies to.

    Returns
    -------
    None
    '''

    col, last = dropdown.column, _last_list_row(wb[SETTINGS], dropdown.column)
    wb.defined_names[dropdown.name] = DefinedName(dropdown.name, attr_text = f"{SETTINGS}!${col}${DROPDOWN_FIRST_ROW}:${col}${last}")
    dv = DataValidation(type = "list", formula1 = dropdown.name, allow_blank = True)
    dv.add(column_range(dropdown.key))
    ws.add_data_validation(dv)


def _add_confidence_check(ws: Worksheet) -> None:
    
    '''
    Allow only whole numbers from 1 to 5 in the Confidence column.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.

    Returns
    -------
    None
    '''

    dv = DataValidation(type = "whole", operator = "between", formula1 = "1", formula2 = "5", allow_blank = True,
                        error = "Confidence must be a whole number from 1 to 5", showErrorMessage = True)
    dv.add(column_range("confidence"))
    ws.add_data_validation(dv)


def _add_date_check(ws: Worksheet, key: str) -> None:

    '''
    Allow only dates (after 2000-01-01) in a column.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.

    key : str
        The column key.

    Returns
    -------
    None
    '''

    dv = DataValidation(type = "date", operator = "greaterThan", formula1 = "36526", allow_blank = True,
                        error = "Enter a date (yyyy-mm-dd)", showErrorMessage = True)
    dv.add(column_range(key))
    ws.add_data_validation(dv)


def apply_validations(wb: Workbook) -> None:
    
    '''
    (Re)create the Problems dropdowns and input checks.

    Lists go through defined names: Excel moves list validations that point straight at another sheet into an
    extension block, which openpyxl drops on load - so they would vanish after the first CLI save.

    Parameters
    ----------
    wb : Workbook
        The tracker.

    Returns
    -------
    None
    '''

    ws = wb[PROBLEMS]
    ws.data_validations.dataValidation = []

    for dropdown in DROPDOWNS:
        _add_dropdown(wb, ws, dropdown)

    _add_confidence_check(ws)

    for key in ("date_solved", "last_reviewed"):
        _add_date_check(ws, key)