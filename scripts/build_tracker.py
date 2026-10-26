"""Build LeetCode_Tracker.xlsx from the curated lists + company-tag data.

Usage:
    python scripts/build_tracker.py                     # create the tracker (refuses to overwrite)
    python scripts/build_tracker.py --force             # recreate from scratch (progress is LOST)
    python scripts/build_tracker.py --refresh-companies # update company frequencies, keep progress
    python scripts/build_tracker.py --rebuild-views     # redraw Guide + Dashboard, restyle the rest, keep progress
    python scripts/build_tracker.py --out other.xlsx    # write somewhere else
"""

import argparse
from pathlib import Path

from openpyxl import Workbook
from openpyxl.worksheet.table import Table, TableStyleInfo

import lc_api
from dashboard_sheet import build_dashboard
from data_sheets import style_data_sheets
from guide_sheet import build_guide
from seed_lists import BLIND_75, EXTRA_PATTERNS, GRIND_75, NEETCODE_150, PATTERNS, pattern_from_topics
from tracker_core import (COL, COLUMNS, COMPANY_KEYS, DIFFICULTIES, HOW_SOLVED, LAST_COL, LOG, LOG_COLUMNS,
                          PROBLEMS, SETTINGS, STATUSES, TABLE_NAME, TRACKER_PATH, open_tracker, rows, save_tracker,
                          write_row)

COMPANY_TOP_N = 40  # most frequent problems (last 6 months) added per company on top of the study lists


# --------------------------------------------------------------------------- data

def seed_problems():
    """Return the ordered list of problem dicts to put in the tracker."""
    print("Downloading LeetCode index and company data...")
    index = {p["slug"]: p for p in lc_api.all_problems().values()}
    freq, topics = lc_api.company_data()
    top = lc_api.company_top(COMPANY_TOP_N)

    ordered = []  # (slug, pattern or None to infer from topics)
    for pattern in PATTERNS:
        ordered += [(slug, pattern) for slug in NEETCODE_150.get(pattern, [])]
    nc150 = {slug for slugs in NEETCODE_150.values() for slug in slugs}
    for slug in sorted((BLIND_75 | GRIND_75) - nc150, key=lambda s: PATTERNS.index(EXTRA_PATTERNS[s])):
        ordered.append((slug, EXTRA_PATTERNS[slug]))

    in_lists = {slug for slug, _ in ordered}
    top_by_slug = {}
    for company, slugs in top.items():
        for slug in slugs:
            top_by_slug.setdefault(slug, []).append(company)
    for company in COMPANY_KEYS:
        for slug in top[company]:
            if slug not in in_lists:
                in_lists.add(slug)
                ordered.append((slug, None))

    problems = []
    for slug, pattern in ordered:
        meta = index.get(slug)
        if not meta:
            print(f"  ! skipping unknown slug {slug}")
            continue
        tags = topics.get(slug)
        if tags is None:
            tags = lc_api.fetch_question(slug)["topics"]
        if pattern is None and (not tags or "Database" in tags):
            continue  # skip JavaScript-only (untagged) and SQL company extras
        lists = [name for name, members in (("Blind 75", BLIND_75), ("Grind 75", GRIND_75),
                                            ("NeetCode 150", nc150)) if slug in members]
        if slug in top_by_slug:
            lists.append("Top: " + ", ".join(top_by_slug[slug]))
        title = meta["title"] + (" (Premium)" if meta["paid_only"] else "")
        row = {
            "id": meta["id"],
            "title": title,
            "difficulty": meta["difficulty"],
            "pattern": pattern or pattern_from_topics(tags),
            "topics": ", ".join(tags),
            "lists": ", ".join(lists),
            "status": "Not Started",
            "reviews": 0,
            "slug": slug,
        }
        row.update(freq.get(slug, {}))
        problems.append(row)
    return problems


# --------------------------------------------------------------------------- sheets

def build_problems(wb, problems):
    ws = wb.create_sheet(PROBLEMS)
    for i, (_key, header, _width, _kind) in enumerate(COLUMNS, start=1):
        ws.cell(row=1, column=i, value=header)
    for r, problem in enumerate(problems, start=2):
        write_row(ws, r, problem)
    table = Table(displayName=TABLE_NAME, ref=f"A1:{LAST_COL}{len(problems) + 1}")
    table.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True)
    ws.add_table(table)
    # Formatting: data_sheets.style_problems. Dropdowns: tracker_core.apply_validations (on every save).
    return ws


def build_log(wb):
    ws = wb.create_sheet(LOG)
    for i, (header, _width) in enumerate(LOG_COLUMNS, start=1):
        ws.cell(row=1, column=i, value=header)
    return ws


def build_settings(wb):
    """Values only - formatting lives in data_sheets.style_settings. Cell positions are referenced by formulas."""
    ws = wb.create_sheet(SETTINGS)
    for col, header in zip("ABC", ("Confidence", "Base interval (days)", "Meaning")):
        ws[f"{col}4"] = header
    meanings = [
        (1, 1, "Could not solve it / no idea"),
        (2, 3, "Solved with heavy hints or after seeing the solution"),
        (3, 7, "Solved, but slow or with bugs"),
        (4, 14, "Solved cleanly, minor hesitation"),
        (5, 30, "Instant: could explain it in an interview"),
    ]
    for r, (conf, days, meaning) in enumerate(meanings, start=5):
        ws[f"A{r}"], ws[f"B{r}"], ws[f"C{r}"] = conf, days, meaning
    ws["A11"] = "No confidence set"
    ws["B11"] = 3
    lists = {"E": ("Difficulty", DIFFICULTIES), "F": ("Status", STATUSES), "G": ("How Solved", HOW_SOLVED),
             "H": ("Pattern", PATTERNS), "I": ("Flag", ["Yes"])}
    for col, (header, values) in lists.items():
        ws[f"{col}4"] = header
        for r, value in enumerate(values, start=5):
            ws[f"{col}{r}"] = value
    return ws


# --------------------------------------------------------------------------- commands

def build(out, force):
    out = Path(out)
    if out.exists() and not force:
        raise SystemExit(f"{out.name} already exists. Use --refresh-companies to update it, or --force to "
                         "rebuild from scratch (this wipes your progress).")
    problems = seed_problems()
    wb = Workbook()
    wb.remove(wb.worksheets[0])
    build_problems(wb, problems)
    build_log(wb)
    build_settings(wb)
    build_dashboard(wb)
    build_guide(wb)
    style_data_sheets(wb)
    wb.active = 1  # Dashboard
    save_tracker(wb, out)
    print(f"Wrote {out} with {len(problems)} problems.")


def refresh_companies():
    wb = open_tracker()
    ws = wb[PROBLEMS]
    freq, _topics = lc_api.company_data()
    updated = 0
    for r, row in rows(ws):
        values = freq.get(row["slug"], {})
        for company in COMPANY_KEYS:
            ws[f"{COL[company]}{r}"] = values.get(company)
        updated += bool(values)
    save_tracker(wb)
    print(f"Refreshed company frequencies on {updated} problems.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", default=str(TRACKER_PATH))
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--refresh-companies", action="store_true")
    parser.add_argument("--rebuild-views", "--rebuild-guide", dest="rebuild_views", action="store_true")
    args = parser.parse_args()
    if args.refresh_companies:
        refresh_companies()
    elif args.rebuild_views:
        wb = open_tracker()
        build_dashboard(wb)
        build_guide(wb)
        style_data_sheets(wb)
        wb.active = 1  # Dashboard
        save_tracker(wb)
        print("Guide and Dashboard rebuilt; Problems, Review Log and Settings restyled.")
    else:
        build(args.out, args.force)


if __name__ == "__main__":
    main()
