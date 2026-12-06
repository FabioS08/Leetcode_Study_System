from __future__ import annotations

from workbook.layout import DEFAULT_INTERVAL_ROW, FLAG_YES, INTERVAL_ROWS, NEEDS_REDO, SETTINGS
from openpyxl import Workbook
from utils import as_date
from typing import Any
import datetime as dt


class ReviewSchedule:

    '''
    Review intervals read from the Settings sheet and the rules that turn them into review dates.
    '''

    def __init__(self, intervals: dict[int, float], default: float) -> None:
        '''
        Keep the intervals.

        Parameters
        ----------
        intervals : dict
            {confidence: base interval in days}.
        
        default : float
            Base interval when the confidence is missing or unknown.

        Returns
        -------
        None
        '''
        
        self.intervals = intervals
        self.default = default


    @classmethod
    def from_workbook(cls, wb: Workbook) -> ReviewSchedule:
        
        '''
        Read the intervals from the Settings sheet.

        Parameters
        ----------
        wb : Workbook
            The tracker.

        Returns
        -------
        ReviewSchedule
            The schedule.
        '''
        
        settings = wb[SETTINGS]
        intervals = {int(settings[f"A{r}"].value): float(settings[f"B{r}"].value) for r in INTERVAL_ROWS}
        
        return cls(intervals, float(settings[f"B{DEFAULT_INTERVAL_ROW}"].value))


    def base_interval(self, confidence: int | str | None) -> float:
       
        '''
        Base interval of a confidence level.

        Parameters
        ----------
        confidence : int or str or None
            The Confidence cell.

        Returns
        -------
        float
            The interval in days, or the default one for empty or unknown values.
        '''
        
        try:
          
            return self.intervals[int(confidence)]  # type: ignore[arg-type]
        
        except (TypeError, ValueError, KeyError):
           
            return self.default


    def next_review(self, row: dict[str, Any]) -> dt.date | None:
        
        '''
        When a problem should be reviewed next.

        Parameters
        ----------
        row : dict
            The problem row, as returned by workbook.rows.read_row.

        Returns
        -------
        datetime.date or None
            Latest of (Date Solved, Last Reviewed) + base interval x (1 + Reviews), or None if never solved.
        '''
       
        solved = as_date(row["date_solved"])
        
        if not solved:
            return None
        
        last = max(d for d in (solved, as_date(row["last_reviewed"])) if d)
        days = self.base_interval(row["confidence"]) * (1 + int(row["reviews"] or 0))
       
        return last + dt.timedelta(days = days)


    def is_due(self, row: dict[str, Any], today: dt.date | None = None) -> bool:
       
        '''
        Whether a problem is due for review.

        Parameters
        ----------
        row : dict
            The problem row, as returned by workbook.rows.read_row.
       
         today : datetime.date or None
            The reference date (default: today).

        Returns
        -------
        bool
            True when flagged, marked Needs Redo or past its next review date.
        '''
       
        today = today or dt.date.today()
        nxt = self.next_review(row)
       
        return row["flag"] == FLAG_YES or row["status"] == NEEDS_REDO or (nxt is not None and nxt <= today)