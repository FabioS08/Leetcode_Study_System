from typing import NamedTuple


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