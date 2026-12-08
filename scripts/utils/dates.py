from __future__ import annotations

import datetime as dt


def as_date(value: dt.datetime | dt.date | str | None) -> dt.date | None:

    '''
    Convert a cell value to a date.

    Parameters
    ----------
     value:datetime.datetime or datetime.date or str or None
      A date, a datetime, an ISO string (only the first 10 characters are read) or an empty value.

    Returns
    -------
     datetime.date or None
      The date, or None when the value is empty or of another type.
    '''
    if isinstance(value, dt.datetime):
        return value.date()
    
    if isinstance(value, dt.date):
        return value
    
    if isinstance(value, str) and value:
        return dt.date.fromisoformat(value[:10])
    
    return None


def parse_date_or_today(text: str | None) -> dt.date:
    
    '''
    Parse an optional yyyy-mm-dd command-line value.

    Parameters
    ----------
     text:str or None
      The date as yyyy-mm-dd, or None.

    Returns
    -------
     datetime.date
      The parsed date, or today when text is empty.
    '''
    
    return dt.date.fromisoformat(text) if text else dt.date.today()