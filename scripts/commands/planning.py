from __future__ import annotations

from workbook import FLAG_YES, NEEDS_REDO, PROBLEMS, is_unstarted, iter_rows, open_tracker, priority, ReviewSchedule
from typing import Any
import datetime as dt


def _due_problems() -> list[tuple[dt.date | None, dict[str, Any]]]:

    '''
    Read the problems due for review, the most overdue and least confident first.

    Returns
    -------
    list of tuple
        (next review date, problem row) of every due problem.
    '''

    wb = open_tracker()
    schedule = ReviewSchedule.from_workbook(wb)
    due = [(schedule.next_review(row), row) for _r, row in iter_rows(wb[PROBLEMS]) if schedule.is_due(row)]
    due.sort(key = lambda item: (item[0] or dt.date.min, item[1]["confidence"] or 0))

    return due


def _due_reason(row: dict[str, Any], nxt: dt.date | None) -> str:

    '''
    Why a problem is due.

    Parameters
    ----------
    row : dict
        The problem row.
    
    nxt : datetime.date or None
        Its next review date.

    Returns
    -------
    str
        "flagged", "needs redo" or "due <date>".
    '''
    
    if row["flag"] == FLAG_YES:
        return "flagged"
    
    if row["status"] == NEEDS_REDO:
        return "needs redo"
    
    return f"due {nxt}"


def _due_line(row: dict[str, Any], nxt: dt.date | None) -> str:

    '''
    Console line of one due problem.

    Parameters
    ----------
    row : dict
        The problem row.

    nxt : datetime.date or None
        Its next review date.

    Returns
    -------
    str
        The line.
    '''

    text = (f"  #{row['id']:<5} {row['title']:<50} {row['difficulty']:<7} {row['pattern']:<22} "
            f"Confidence = {row['confidence'] or '-'}  ({_due_reason(row, nxt)})")

    return text


def list_due(limit: int = 50) -> None:

    '''
    Print the problems due for review, the most overdue and least confident first.

    Parameters
    ----------
    limit : int
        How many problems to print at most.

    Returns
    -------
    None
    '''

    due = _due_problems()

    if not due:
        print("Nothing due for review.")
        return

    print(f"{len(due)} problem(s) due for review:")

    for nxt, row in due[:limit]:
        print(_due_line(row, nxt))


def _is_candidate(row: dict[str, Any], company: str | None, pattern: str | None, difficulty: str | None) -> bool:
    
    '''
    Whether an unstarted problem matches the filters.

    Parameters
    ----------
    row : dict
        The problem row.

    company : str or None
        Required company tag.

    pattern : str or None
        Required pattern.

    difficulty : str or None
        Required difficulty.

    Returns
    -------
    bool
        True when the problem should be suggested.
    '''

    unstarted = is_unstarted(row)
    company_ok = not company or bool(row[company])
    pattern_ok = not pattern or row["pattern"] == pattern
    difficulty_ok = not difficulty or row["difficulty"] == difficulty

    return unstarted and company_ok and pattern_ok and difficulty_ok


def _rank(row: dict[str, Any], order: int, company: str | None) -> tuple[int, float, int]:

    '''
    Sort key of a suggestion.

    Parameters
    ----------
    row : dict
        The problem row.

    order : int
        Its position in the tracker.

    company : str or None
        The company filter, whose frequency breaks priority ties.

    Returns
    -------
    tuple
        (priority, minus the company frequency, tracker position).
    '''

    company_freq = -(row[company] or 0) if company else 0

    return priority(row["lists"] or ""), company_freq, order


def _candidates(company: str | None, pattern: str | None, difficulty: str | None) -> list[tuple[tuple[int, float, int], dict[str, Any]]]:

    '''
    Read the unstarted problems that match the filters, best suggestion first.

    Parameters
    ----------
    company : str or None
        Only problems this company asks.

    pattern : str or None
        Only problems of this pattern.

    difficulty : str or None
        Only problems of this difficulty.

    Returns
    -------
    list of tuple
        (ranking, problem row) of every candidate, sorted by ranking (see _rank).
    '''

    wb = open_tracker()
    candidates = []

    for order, (_r, row) in enumerate(iter_rows(wb[PROBLEMS])):
        if _is_candidate(row, company, pattern, difficulty):
            candidates.append((_rank(row, order, company), row))

    candidates.sort(key = lambda item: item[0])

    return candidates


def _suggestion_line(level: int, row: dict[str, Any], company: str | None) -> str:

    '''
    Console line of one suggested problem.

    Parameters
    ----------
    level : int
        Its priority level (1 is the most urgent).

    row : dict
        The problem row.

    company : str or None
        The company filter, whose frequency is shown next to the problem.

    Returns
    -------
    str
        The line.
    '''

    frequency = f" {company}={row[company]}" if company else ""
    text = f"  P{level} #{row['id']:<5} {row['title']:<50} {row['difficulty']:<7} {row['pattern']}{frequency}"

    return text


def suggest_next(n: int = 5, company: str | None = None, pattern: str | None = None, difficulty: str | None = None) -> None:

    '''
    Print the unstarted problems to solve next: P1 lists first, then by company frequency, then in tracker order.

    Parameters
    ----------
    n : int
        How many problems to print.

    company : str or None
        Only problems this company asks, most frequent first.
    
    pattern : str or None
        Only problems of this pattern.
    
    difficulty : str or None
        Only problems of this difficulty.

    Returns
    -------
    None
    '''
    
    candidates = _candidates(company, pattern, difficulty)

    if not candidates:
        print("No unsolved problems match those filters.")
        return

    for ranking, row in candidates[:n]:
        print(_suggestion_line(ranking[0], row, company))