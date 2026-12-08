from __future__ import annotations

from workbook import COL, COMPANY_KEYS, PROBLEMS, iter_rows, last_row, open_tracker, resize_table, save_tracker, write_row
from catalog import SeedData, companies_by_slug, company_extra_rows, download_seed_data, list_names, seed_problems
from sheets import build_dashboard, build_guide, build_log, build_problems, build_settings, style_data_sheets
from openpyxl.worksheet.worksheet import Worksheet
from openpyxl import Workbook
from pathlib import Path
from typing import Any


def _output_path(out: str | Path, force: bool) -> Path:

    '''
    Convert the output location to a Path and stop the program if the tracker already exists and force was not given,
    so progress is never overwritten by accident.

    Parameters
    ----------
    out : str or Path
        Where the tracker is going to be written.

    force : bool
        Overwrite an existing file (its progress is lost).

    Returns
    -------
    Path
        The output location.
    '''

    out = Path(out)

    if out.exists() and not force:
        raise SystemExit(f"{out.name} already exists. Use --refresh-companies to update it or --force to rebuild from scratch (this wipes your progress).")

    return out


def _draw_views(wb: Workbook) -> None:

    '''
    Draw the Guide and Dashboard, style the data sheets and open the file on the Dashboard.

    Parameters
    ----------
    wb : Workbook
        The tracker.

    Returns
    -------
    None
    '''

    build_dashboard(wb)
    build_guide(wb)
    style_data_sheets(wb)
    
    wb.active = 1  # Dashboard


def build_tracker(out: str | Path, force: bool) -> None:

    '''
    Create a new tracker from the study lists and the company data.

    Parameters
    ----------
    out : str or Path
        Where to write the tracker.

    force : bool
        Overwrite an existing file (its progress is lost).

    Returns
    -------
    None
    '''
    
    out = _output_path(out, force)
    problems = seed_problems(COMPANY_KEYS)
    wb = Workbook()
    wb.remove(wb.worksheets[0])
    build_problems(wb, problems)
    build_log(wb)
    build_settings(wb)
    _draw_views(wb)
    save_tracker(wb, out)
    print(f"Wrote '{out}' with {len(problems)} problems.")


def rebuild_views() -> None:

    '''
    Redraw the Guide and Dashboard and restyle the data sheets of the existing tracker, keeping its progress.

    Returns
    -------
    None
    '''

    wb = open_tracker()
    _draw_views(wb)
    save_tracker(wb)
    print("Guide and Dashboard rebuilt: Problems, Review Log and Settings have been restyled.")


def _set_frequencies(ws: Worksheet, r: int, values: dict[str, float]) -> bool:

    '''
    Write the company frequencies of one row, clearing companies that no longer ask it.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.

    r : int
        The row number.
    
    values : dict
        {company: frequency}.

    Returns
    -------
    bool
        Whether any company asks the problem.
    '''

    for company in COMPANY_KEYS:
        ws[f"{COL[company]}{r}"] = values.get(company)
    
    return bool(values)


def _refresh_rows(ws: Worksheet, data: SeedData) -> tuple[set[str], int]:

    '''
    Update the company frequencies and Lists of every tracked problem.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.

    data : SeedData
        The downloaded company data.

    Returns
    -------
    tuple of (set of str, int)
        The slugs of the tracked problems and how many of them are asked by at least one company.
    '''

    top_by_slug = companies_by_slug(data.top)
    tracked, updated = set(), 0

    for r, row in iter_rows(ws):

        tracked.add(row["slug"])
        updated += _set_frequencies(ws, r, data.freq.get(row["slug"], {}))
        ws[f"{COL['lists']}{r}"] = list_names(row["slug"], top_by_slug) or None

    return tracked, updated


def _append_problems(ws: Worksheet, problems: list[dict[str, Any]]) -> None:

    '''
    Write new problems below the last row of the Problems sheet and print each one.

    Parameters
    ----------
    ws : Worksheet
        The Problems sheet.

    problems : list of dict
        The rows to add.

    Returns
    -------
    None
    '''

    for r, problem in enumerate(problems, start=last_row(ws) + 1):
        
        write_row(ws, r, problem)
        print(f"  + #{problem['id']} {problem['title']}")


def refresh_companies() -> None:

    '''
    Update the company frequencies and Lists of every tracked problem and add the companies' new most asked
    problems, keeping every existing row and its progress.

    Returns
    -------
    None
    '''

    wb = open_tracker()
    ws = wb[PROBLEMS]
    data = download_seed_data(COMPANY_KEYS)
    tracked, updated = _refresh_rows(ws, data)
    added = company_extra_rows(data, COMPANY_KEYS, tracked)
    _append_problems(ws, added)
    resize_table(ws)
    save_tracker(wb)
    print(f"Refreshed company frequencies on {updated} problems: added {len(added)} new company problems.")