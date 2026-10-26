"""Day-to-day commands for LeetCode_Tracker.xlsx (close the file in Excel first).

    python scripts/tracker.py add 42 --folder "42 - Trapping Rain Water"   # add / mark In Progress
    python scripts/tracker.py solve 42 --how "On my own" --time 25 --tc "O(n)" --sc "O(1)" \\
                                       --confidence 4 --insight "two pointers, move the smaller wall"
    python scripts/tracker.py review 42 --confidence 5 --notes "forgot the empty input case"
    python scripts/tracker.py due                 # problems to review today
    python scripts/tracker.py next -n 5 --company Google
    python scripts/tracker.py readme              # regenerate README.md from folders + tracker
"""

import argparse
import datetime as dt
import re
import urllib.parse

import lc_api
from seed_lists import pattern_from_topics
from tracker_core import (COL, COMPANY_KEYS, HOW_SOLVED, PROBLEMS, REPO, append_log, configure_stdout, find_row,
                          is_due, last_row, next_review, open_tracker, read_row, resize_table, review_intervals,
                          rows, save_tracker, write_row)

FOLDER_RE = re.compile(r"^(\d+) - (.+)$")
LANGUAGES = {".py": "Python", ".java": "Java", ".cpp": "C++", ".js": "JavaScript", ".ts": "TypeScript",
             ".go": "Go", ".rs": "Rust", ".c": "C", ".cs": "C#", ".kt": "Kotlin", ".swift": "Swift"}
DIFFICULTY_EMOJI = {"Easy": "🟢", "Medium": "🟡", "Hard": "🔴"}


def problem_id(ref):
    ref = str(ref)
    if ref.isdigit():
        return int(ref)
    return lc_api.fetch_question(lc_api.resolve_slug(ref))["id"]


def set_cell(ws, r, key, value):
    if value is not None:
        ws[f"{COL[key]}{r}"] = value


def append_note(ws, r, text, date):
    if not text:
        return
    cell = ws[f"{COL['notes']}{r}"]
    entry = f"[{date.isoformat()}] {text}"
    cell.value = f"{cell.value}\n{entry}" if cell.value else entry


# --------------------------------------------------------------------------- commands

def cmd_add(args):
    wb = open_tracker()
    ws = wb[PROBLEMS]
    pid = problem_id(args.problem)
    r = find_row(ws, pid)
    if r is None:
        q = lc_api.fetch_question(lc_api.resolve_slug(str(args.problem)))
        r = last_row(ws) + 1
        write_row(ws, r, {
            "id": q["id"],
            "title": q["title"] + (" (Premium)" if q["paid_only"] else ""),
            "difficulty": q["difficulty"],
            "pattern": args.pattern or pattern_from_topics(q["topics"]),
            "topics": ", ".join(q["topics"]),
            "status": "Not Started",
            "reviews": 0,
            "slug": q["slug"],
        })
        resize_table(ws)
        print(f"Added #{pid} {q['title']} (row {r}).")
    elif args.pattern:
        ws[f"{COL['pattern']}{r}"] = args.pattern
    if read_row(ws, r)["status"] in (None, "", "Not Started"):
        ws[f"{COL['status']}{r}"] = args.status
    write_row(ws, r, {"folder": args.folder})  # also refreshes formulas + styling
    save_tracker(wb)
    row = read_row(ws, r)
    companies = ", ".join(f"{c}={row[c]}" for c in COMPANY_KEYS if row[c]) or "-"
    print(f"#{pid} {row['title']} | {row['difficulty']} | {row['pattern']} | status: {row['status']}\n"
          f"  lists: {row['lists'] or '-'}\n  company frequency (0-100): {companies}")


def cmd_solve(args):
    wb = open_tracker()
    ws = wb[PROBLEMS]
    pid = problem_id(args.problem)
    r = find_row(ws, pid)
    if r is None:
        raise SystemExit(f"#{pid} is not in the tracker - run: tracker.py add {pid}")
    date = dt.date.fromisoformat(args.date) if args.date else dt.date.today()
    row = read_row(ws, r)
    first_time = row["date_solved"] is None
    if first_time:
        set_cell(ws, r, "date_solved", date)
    else:
        set_cell(ws, r, "reviews", int(row["reviews"] or 0) + 1)
        set_cell(ws, r, "last_reviewed", date)
    ws[f"{COL['status']}{r}"] = "Needs Redo" if args.redo else "Solved"
    for key in ("how", "time", "tc", "sc", "confidence", "insight"):
        set_cell(ws, r, key, getattr(args, key))
    ws[f"{COL['flag']}{r}"] = None
    append_note(ws, r, args.notes, date)
    write_row(ws, r, {"folder": args.folder})
    append_log(wb, pid, "Solve" if first_time else "Review", args.confidence, args.time, args.notes, date)
    save_tracker(wb)
    intervals, default = review_intervals(wb)
    nxt = next_review(read_row(ws, r), intervals, default)
    print(f"#{pid} {row['title']}: {'solved' if first_time else 're-solved (counted as review)'} on {date}. "
          f"Next review: {nxt}")


def cmd_review(args):
    wb = open_tracker()
    ws = wb[PROBLEMS]
    pid = problem_id(args.problem)
    r = find_row(ws, pid)
    if r is None:
        raise SystemExit(f"#{pid} is not in the tracker - run: tracker.py add {pid}")
    row = read_row(ws, r)
    date = dt.date.fromisoformat(args.date) if args.date else dt.date.today()
    if row["date_solved"] is None:
        raise SystemExit(f"#{pid} has no Date Solved yet - use: tracker.py solve {pid}")
    set_cell(ws, r, "reviews", int(row["reviews"] or 0) + 1)
    set_cell(ws, r, "last_reviewed", date)
    set_cell(ws, r, "confidence", args.confidence)
    set_cell(ws, r, "insight", args.insight)
    ws[f"{COL['status']}{r}"] = "Needs Redo" if args.redo else "Solved"
    ws[f"{COL['flag']}{r}"] = None
    append_note(ws, r, args.notes, date)
    write_row(ws, r, {})
    append_log(wb, pid, "Review", args.confidence, args.time, args.notes, date)
    save_tracker(wb)
    intervals, default = review_intervals(wb)
    nxt = next_review(read_row(ws, r), intervals, default)
    print(f"#{pid} {row['title']}: review #{int(row['reviews'] or 0) + 1} logged. Next review: {nxt}")


def cmd_due(args):
    wb = open_tracker()
    intervals, default = review_intervals(wb)
    due = [(next_review(row, intervals, default), row) for _r, row in rows(wb[PROBLEMS])
           if is_due(row, intervals, default)]
    due.sort(key=lambda item: (item[0] or dt.date.min, item[1]["confidence"] or 0))
    if not due:
        print("Nothing due for review.")
        return
    print(f"{len(due)} problem(s) due for review:")
    for nxt, row in due[:args.limit]:
        reason = "flagged" if row["flag"] == "Yes" else "needs redo" if row["status"] == "Needs Redo" \
            else f"due {nxt}"
        print(f"  #{row['id']:<5} {row['title']:<50} {row['difficulty']:<7} {row['pattern']:<22} "
              f"conf={row['confidence'] or '-'}  ({reason})")


def cmd_next(args):
    wb = open_tracker()
    candidates = []
    for order, (_r, row) in enumerate(rows(wb[PROBLEMS])):
        if row["status"] not in (None, "", "Not Started"):
            continue
        if args.company and not row[args.company]:
            continue
        if args.pattern and row["pattern"] != args.pattern:
            continue
        if args.difficulty and row["difficulty"] != args.difficulty:
            continue
        lists = row["lists"] or ""
        priority = 1 if ("Blind 75" in lists or "Grind 75" in lists) else 2 if "NeetCode 150" in lists else 3
        company_freq = -(row[args.company] or 0) if args.company else 0
        candidates.append(((priority, company_freq, order), row))
    candidates.sort(key=lambda item: item[0])
    for (priority, *_), row in candidates[:args.n]:
        freq = f" {args.company}={row[args.company]}" if args.company else ""
        print(f"  P{priority} #{row['id']:<5} {row['title']:<50} {row['difficulty']:<7} {row['pattern']}{freq}")
    if not candidates:
        print("No unsolved problems match those filters.")


def cmd_readme(_args):
    wb = open_tracker()
    tracked = {int(row["id"]): row for _r, row in rows(wb[PROBLEMS])}
    entries = []
    for folder in REPO.iterdir():
        m = FOLDER_RE.match(folder.name)
        if not folder.is_dir() or not m:
            continue
        pid = int(m.group(1))
        row = tracked.get(pid, {})
        solutions = sorted(p for p in folder.glob("solution.*") if p.suffix in LANGUAGES)
        entries.append({
            "id": pid,
            "title": (row.get("title") or m.group(2)).replace(" (Premium)", ""),
            "difficulty": row.get("difficulty"),
            "pattern": row.get("pattern") or "",
            "folder": urllib.parse.quote(folder.name),
            "description": (folder / "description.md").exists(),
            "solutions": [(LANGUAGES[p.suffix], p.name) for p in solutions],
        })
    entries.sort(key=lambda e: e["id"])

    counts = {d: sum(e["difficulty"] == d for e in entries) for d in DIFFICULTY_EMOJI}
    width = max(3, len(str(max((e["id"] for e in entries), default=0))))
    lines = [
        "# 📚 LeetCode Solutions",
        "In this repository, I document my solutions to [LeetCode](https://leetcode.com/) problems.",
        "",
        "## 📊 Stats",
        "LeetCode organizes challenges into three levels of difficulty. Here are my current stats:",
        "",
        f"- **🟢 Easy**: {counts['Easy']}",
        f"- **🟡 Medium**: {counts['Medium']}",
        f"- **🔴 Hard**: {counts['Hard']}",
        "",
        "Progress, spaced-repetition reviews and FAANG study lists are tracked in "
        "[LeetCode_Tracker.xlsx](./LeetCode_Tracker.xlsx).",
        "",
        "---",
        "",
        "## 🚀 Solved Problems",
        "",
        "| ID | Problem | Difficulty | Pattern | Description | Solution |",
        "| :--- | :--- | :---: | :---: | :---: | :---: |",
    ]
    for e in entries:
        difficulty = f"{DIFFICULTY_EMOJI[e['difficulty']]} {e['difficulty']}" if e["difficulty"] else "—"
        description = f"[Read](./{e['folder']}/description.md)" if e["description"] else "—"
        solution = " · ".join(f"[{lang}](./{e['folder']}/{name})" for lang, name in e["solutions"]) or "—"
        lines.append(f"| {e['id']:0{width}d} | {e['title']} | {difficulty} | {e['pattern']} | {description} | "
                     f"{solution} |")
    lines += ["", "---", ""]
    (REPO / "README.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"README.md updated: {len(entries)} problems ({counts['Easy']} easy, {counts['Medium']} medium, "
          f"{counts['Hard']} hard).")


# --------------------------------------------------------------------------- CLI

def main():
    configure_stdout()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("add", help="add a problem (or mark it In Progress)")
    p.add_argument("problem", help="ID, slug, URL or title")
    p.add_argument("--pattern")
    p.add_argument("--folder")
    p.add_argument("--status", default="In Progress")
    p.set_defaults(func=cmd_add)

    def progress_args(p):
        p.add_argument("problem", help="ID, slug, URL or title")
        p.add_argument("--confidence", type=int, choices=range(1, 6))
        p.add_argument("--time", type=int, help="minutes spent")
        p.add_argument("--notes", help="appended to Notes / Mistakes with today's date")
        p.add_argument("--insight", help="replaces Key Insight")
        p.add_argument("--date", help="yyyy-mm-dd (default: today)")
        p.add_argument("--redo", action="store_true", help="mark as Needs Redo")

    p = sub.add_parser("solve", help="record a solve")
    progress_args(p)
    p.add_argument("--how", choices=HOW_SOLVED)
    p.add_argument("--tc", help="time complexity, e.g. O(n)")
    p.add_argument("--sc", help="space complexity, e.g. O(1)")
    p.add_argument("--folder")
    p.set_defaults(func=cmd_solve)

    p = sub.add_parser("review", help="record a spaced-repetition review")
    progress_args(p)
    p.set_defaults(func=cmd_review)

    p = sub.add_parser("due", help="list problems due for review")
    p.add_argument("--limit", type=int, default=50)
    p.set_defaults(func=cmd_due)

    p = sub.add_parser("next", help="suggest unsolved problems")
    p.add_argument("-n", type=int, default=5)
    p.add_argument("--company", choices=COMPANY_KEYS)
    p.add_argument("--pattern")
    p.add_argument("--difficulty", choices=["Easy", "Medium", "Hard"])
    p.set_defaults(func=cmd_next)

    p = sub.add_parser("readme", help="regenerate README.md")
    p.set_defaults(func=cmd_readme)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
