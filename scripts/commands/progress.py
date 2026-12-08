from __future__ import annotations

from workbook import COL, COMPANY_KEYS, IN_PROGRESS, LOG_REVIEW, LOG_SOLVE, NEEDS_REDO, PROBLEMS, SOLVED, append_log,   \
                      append_note, clear_cell, find_row, is_unstarted, last_row, open_tracker, read_row, resize_table,  \
                      ReviewSchedule, save_tracker, set_cell, write_row

from leetcode import fetch_question, problem_id, resolve_slug
from catalog import new_problem_row, pattern_from_topics
from utils import parse_date_or_today
from typing import Any
import datetime as dt

from openpyxl.worksheet.worksheet import Worksheet
from openpyxl import Workbook


def _insert_problem(ws: Worksheet, problem: str, pid: int, pattern: str | None) -> int:

    '''
    Download a problem and append it as a new row.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.
    
    problem : str
        ID, slug, URL or title.
    
    pid : int
        The problem number.
    
    pattern : str or None
        Roadmap pattern, or None to infer it from the topics.

    Returns
    -------
    int
        The new row number.
    '''
    
    question = fetch_question(resolve_slug(str(problem)))
    topics = question["topics"]
    r = last_row(ws) + 1
    write_row(ws, r, new_problem_row(question, topics, pattern or pattern_from_topics(topics)))
    resize_table(ws)
    print(f"Added #{pid} - {question['title']} (row {r}).")
    
    return r


def _problem_summary(pid: int, row: dict[str, Any]) -> str:

    '''
    Describe a problem: title, difficulty, pattern, status, lists and company frequencies.

    Parameters
    ----------
    pid : int
        The problem number.
    
    row : dict
        The problem row.

    Returns
    -------
    str
        A three-line summary.
    '''

    companies = ", ".join(f"{c} = {row[c]}" for c in COMPANY_KEYS if row[c]) or "-"
    lists = row["lists"] or "-"

    header =            f"[#{pid}] {row['title']} | {row['difficulty']} | {row['pattern']} | status: {row['status']}"
    lists_line =        f"      Lists: {lists}"
    companies_line =    f"      Company frequency (0-100): {companies}"

    summary = "\n".join([header, lists_line, companies_line])

    return summary


def add_problem(problem: str, pattern: str | None = None, folder: str | None = None, status: str = IN_PROGRESS) -> None:

    '''
    Add a problem to the tracker (downloading it from LeetCode if needed) or mark it as started.

    Parameters
    ----------
    problem : str
        ID, slug, URL or title.

    pattern : str or None
        Roadmap pattern; overrides the current one, or the one inferred from the topics for a new problem.

    folder : str or None
        The solution folder name, linked from the row.

    status : str
        Status given to a problem that was not started yet.

    Returns
    -------
    None
    '''

    wb = open_tracker()
    ws = wb[PROBLEMS]
    pid = problem_id(problem)
    r = find_row(ws, pid)

    if r is None:
        r = _insert_problem(ws, problem, pid, pattern)
    
    elif pattern:
        set_cell(ws, r, "pattern", pattern)
    
    if is_unstarted(read_row(ws, r)):
        set_cell(ws, r, "status", status)
    
    write_row(ws, r, {"folder": folder})
    save_tracker(wb)
    print(_problem_summary(pid, read_row(ws, r)))


def _load_problem(ws: Worksheet, problem: str) -> tuple[int, int, dict[str, Any]]:
    
    '''
    Find a tracked problem, stopping with a hint when it is not in the tracker.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.
    
    problem : str
        ID, slug, URL or title.

    Returns
    -------
    tuple
        (problem number, row number, row values).
    '''
    
    pid = problem_id(problem)
    r = find_row(ws, pid)
    
    if r is None:
        raise SystemExit(f"#{pid} is not in the tracker -> Run the following command: tracker.py add {pid}")
    
    return pid, r, read_row(ws, r)


def _set_cells(ws: Worksheet, r: int, fields: dict[str, Any]) -> None:

    '''
    Write several cells of a problem row, leaving the ones whose value is None untouched.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.

    r : int
        The row number.

    fields : dict
        {column key: new value}.

    Returns
    -------
    None
    '''

    for key, value in fields.items():
        set_cell(ws, r, key, value)


def _close_attempt(ws: Worksheet, r: int, redo: bool, notes: str | None, day: dt.date) -> None:

    '''
    Set the status after an attempt, clear the review flag and append the notes.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.

    r : int
        The row number.

    redo : bool
        Whether the attempt failed (Needs Redo) or succeeded (Solved).

    notes : str or None
        Notes to append.

    day : datetime.date
        The attempt date.

    Returns
    -------
    None
    '''

    ws[f"{COL['status']}{r}"] = NEEDS_REDO if redo else SOLVED
    clear_cell(ws, r, "flag")
    append_note(ws, r, notes, day)


def _save_and_schedule(wb: Workbook, ws: Worksheet, r: int) -> dt.date | None:

    '''
    Save the tracker and compute the problem's next review.

    Parameters
    ----------
    wb : Workbook
        The tracker.
    
    ws : Worksheet
        The Problems sheet.
    
    r : int
        The row number.

    Returns
    -------
    datetime.date or None
        The next review date.
    '''
    
    save_tracker(wb)
    return ReviewSchedule.from_workbook(wb).next_review(read_row(ws, r))


def solve_problem(problem: str, how: str | None = None, time: int | None = None, tc: str | None = None, sc: str | None = None, confidence: int | None = None, insight: str | None = None,
                  notes: str | None = None, date: str | None = None, redo: bool = False, folder: str | None = None) -> None:
    
    '''
    Record a solved problem. 
    Solving an already solved problem again counts as a review.

    Parameters
    ----------
    problem : str
        ID, slug, URL or title.
    
    how : str or None
        On my own, With hints or Saw solution.
    
    time : int or None
        Minutes spent.
    
    tc : str or None
        Time complexity, e.g. O(n).
    
    sc : str or None
        Space complexity, e.g. O(1).
    
    confidence : int or None
        Confidence, 1 to 5.
    
    insight : str or None
        Replaces the Key Insight.
    
    notes : str or None
        Appended to Notes / Mistakes with the date.
    
    date : str or None
        yyyy-mm-dd (default: today).
    
    redo : bool
        Mark the problem as Needs Redo.
    
    folder : str or None
        The solution folder name.

    Returns
    -------
    None
    '''
    
    wb = open_tracker()
    ws = wb[PROBLEMS]
    pid, r, row = _load_problem(ws, problem)
    day = parse_date_or_today(date)
    first_time = row["date_solved"] is None

    if first_time:
        set_cell(ws, r, "date_solved", day)
    
    else:
        _count_review(ws, r, row, day)
    
    _set_cells(ws, r, {"how": how, "time": time, "tc": tc, "sc": sc, "confidence": confidence, "insight": insight})
    _close_attempt(ws, r, redo, notes, day)
    write_row(ws, r, {"folder": folder})
    append_log(wb, pid, LOG_SOLVE if first_time else LOG_REVIEW, confidence, time, notes, day)
    nxt = _save_and_schedule(wb, ws, r)
    outcome = "solved" if first_time else "re-solved (counted as review)"

    print(f"[#{pid}] {row['title']}: {outcome} on {day}. Next review scheduled for: {nxt}")


def _count_review(ws: Worksheet, r: int, row: dict[str, Any], day: dt.date) -> None:

    '''
    Increment Reviews and set Last Reviewed.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.
    r : int
        The row number.
    row : dict
        The row values before the update.
    day : datetime.date
        The review date.

    Returns
    -------
    None
    '''
    
    set_cell(ws, r, "reviews", int(row["reviews"] or 0) + 1)
    set_cell(ws, r, "last_reviewed", day)


def review_problem(problem: str, confidence: int | None = None, time: int | None = None, notes: str | None = None, insight: str | None = None, date: str | None = None,
                   redo: bool = False) -> None:
    
    '''
    Record a spaced-repetition review of a solved problem.

    Parameters
    ----------
    problem : str
        ID, slug, URL or title.
    
    confidence : int or None
        Confidence, 1 to 5.
    
    time : int or None
        Minutes spent.
    
    notes : str or None
        Appended to Notes / Mistakes with the date.
    
    insight : str or None
        Replaces the Key Insight.
    
    date : str or None
        yyyy-mm-dd (default: today).
    
    redo : bool
        Mark the problem as Needs Redo.

    Returns
    -------
    None
    '''

    wb = open_tracker()
    ws = wb[PROBLEMS]
    pid, r, row = _load_problem(ws, problem)
    day = parse_date_or_today(date)

    if row["date_solved"] is None:
        raise SystemExit(f"#{pid} has no Date Solved yet ->  Run the following command: tracker.py solve {pid}")
    
    _count_review(ws, r, row, day)
    _set_cells(ws, r, {"confidence": confidence, "insight": insight})
    _close_attempt(ws, r, redo, notes, day)
    write_row(ws, r, {})
    append_log(wb, pid, LOG_REVIEW, confidence, time, notes, day)
    nxt = _save_and_schedule(wb, ws, r)
    
    print(f"[#{pid}] {row['title']}: review #{int(row['reviews'] or 0) + 1} logged. Next review scheduled for: {nxt}")