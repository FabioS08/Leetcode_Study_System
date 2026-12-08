from typing import NamedTuple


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