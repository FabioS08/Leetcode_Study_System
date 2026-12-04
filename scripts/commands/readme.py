from utils import PROBLEMS_DIR, README_PATH, TEMPLATES_DIR
from workbook import PROBLEMS, iter_rows, open_tracker
from collections.abc import Iterator
from catalog import strip_premium
from pathlib import Path
from typing import Any
import urllib.parse
import re


FOLDER_RE = re.compile(r"^(\d+) - (.+)$")
DIFFICULTY_EMOJI = {"Easy": "🟢", "Medium": "🟡", "Hard": "🔴"}
INTRO_TEMPLATE = "readme_intro.md"
HOW_TO_TEMPLATE = "readme_how_to.md"
LANGUAGES = {".py": "Python", ".java": "Java", ".cpp": "C++", ".js": "JavaScript", ".ts": "TypeScript", ".go": "Go", ".rs": "Rust", 
             ".c": "C", ".cs": "C#", ".kt": "Kotlin", ".swift": "Swift"}


def _tracked_rows() -> dict[int, dict[str, Any]]:
    
    '''
    Read the Problems sheet of the tracker.

    Returns
    -------
    dict
        {problem number: tracker row}.
    '''

    wb = open_tracker()
    return {int(row["id"]): row for _r, row in iter_rows(wb[PROBLEMS])}


def _folder_entry(folder: Path, match: re.Match[str], tracked: dict[int, dict[str, Any]]) -> dict[str, Any]:

    '''
    Describe one problem folder, completed with the tracker data.

    Parameters
    ----------
    folder : Path
        The problem folder.
    
    match : re.Match
        FOLDER_RE matched on the folder name (ID and title).
    
    tracked : dict
        {problem number: tracker row}.

    Returns
    -------
    dict
        {id, title, difficulty, pattern, folder (URL-quoted path), description (bool), solutions [(language, file)]}.
    '''
    
    pid = int(match.group(1))
    row = tracked.get(pid, {})
    solutions = sorted(p for p in folder.glob("solution.*") if p.suffix in LANGUAGES)
    
    return {
                "id": pid,
                "title": strip_premium(row.get("title") or match.group(2)),
                "difficulty": row.get("difficulty"),
                "pattern": row.get("pattern") or "",
                "folder": urllib.parse.quote(f"{PROBLEMS_DIR.name}/{folder.name}"),
                "description": (folder / "description.md").exists(),
                "solutions": [(LANGUAGES[p.suffix], p.name) for p in solutions]
            }


def _folder_entries(tracked: dict[int, dict[str, Any]]) -> Iterator[dict[str, Any]]:

    '''
    Describe every "<id> - <Title>" folder of Solved Problems.

    Parameters
    ----------
    tracked : dict
        {problem number: tracker row}.

    Returns
    -------
    generator of dict
        One entry per problem folder (see _folder_entry).
    '''
    
    folders = PROBLEMS_DIR.iterdir() if PROBLEMS_DIR.is_dir() else []
    
    for folder in folders:
    
        match = FOLDER_RE.match(folder.name)
    
        if folder.is_dir() and match:
            yield _folder_entry(folder, match, tracked)


def _count_difficulties(entries: list[dict[str, Any]]) -> dict[str, int]:

    '''
    Count the problems of every difficulty.

    Parameters
    ----------
    entries : list of dict
        The problem entries.

    Returns
    -------
    dict
        {difficulty: number of problems}.
    '''

    return {d: sum(e["difficulty"] == d for e in entries) for d in DIFFICULTY_EMOJI}


def _template(name: str) -> str:

    '''
    Read a README template.

    Parameters
    ----------
    name : str
        The file name in scripts/templates.

    Returns
    -------
    str
        The template text.
    '''

    return (TEMPLATES_DIR / name).read_text(encoding = "utf-8")


def _stats_lines(counts: dict[str, int]) -> list[str]:

    '''
    Markdown lines of the Stats section.

    Parameters
    ----------
    counts : dict
        {difficulty: number of problems}.

    Returns
    -------
    list of str
        The lines.
    '''

    difficulty_lines = [f"- **{emoji} {difficulty}**: {counts[difficulty]}" for difficulty, emoji in DIFFICULTY_EMOJI.items()]
    text = ["## 📊 Stats",
            "LeetCode organizes challenges into three levels of difficulty. Here are my current stats:",
            "",
            *difficulty_lines]

    return text


def _table_row(entry: dict[str, Any], width: int) -> str:

    '''
    Markdown table row of one problem.

    Parameters
    ----------
    entry : dict
        The problem entry.
    width : int
        The zero-padded width of the ID.

    Returns
    -------
    str
        The row.
    '''

    difficulty = f"{DIFFICULTY_EMOJI[entry['difficulty']]} {entry['difficulty']}" if entry["difficulty"] else "—"
    description = f"[Read](./{entry['folder']}/description.md)" if entry["description"] else "—"
    solution = " · ".join(f"[{lang}](./{entry['folder']}/{name})" for lang, name in entry["solutions"]) or "—"
    text = (f"| {entry['id']:0{width}d} | {entry['title']} | {difficulty} | {entry['pattern']} | {description} | {solution} |")

    return text


def _table_lines(entries: list[dict[str, Any]]) -> list[str]:
    
    '''
    Markdown lines of the Solved Problems section.

    Parameters
    ----------
    entries : list of dict
        The problem entries, sorted by ID.

    Returns
    -------
    list of str
        The lines.
    '''

    width = max(3, len(str(max((e["id"] for e in entries), default = 0))))
    row_lines = [_table_row(entry, width) for entry in entries]

    text = ["## ✅ Solved Problems",
            "",
            "| ID | Problem | Difficulty | Pattern | Description | Solution |",
            "| :--- | :--- | :---: | :---: | :---: | :---: |",
            *row_lines]

    return text


def _readme_lines(entries: list[dict[str, Any]], counts: dict[str, int]) -> list[str]:

    '''
    Markdown lines of the whole README: intro, stats, solved problems and how-to.

    Parameters
    ----------
    entries : list of dict
        The problem entries, sorted by ID.
    
    counts : dict
        {difficulty: number of problems}.

    Returns
    -------
    list of str
        The lines.
    '''
    
    return [_template(INTRO_TEMPLATE), "", *_stats_lines(counts), "", "", *_table_lines(entries), "", "", _template(HOW_TO_TEMPLATE)]


def generate_readme() -> None:

    '''
    Regenerate README.md: intro, stats, table of solved problems and how-to.

    Returns
    -------
    None
    '''
    
    tracked = _tracked_rows()
    entries = sorted(_folder_entries(tracked), key = lambda e: e["id"])
    counts = _count_difficulties(entries)

    README_PATH.write_text("\n".join(_readme_lines(entries, counts)), encoding = "utf-8")
    
    print(f"README.md updated: {len(entries)} problems ({counts['Easy']} easy, {counts['Medium']} medium, {counts['Hard']} hard).")