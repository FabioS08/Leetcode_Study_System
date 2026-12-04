from workbook.layout import NOT_STARTED
from typing import Any


PREMIUM_SUFFIX = " (Premium)"


def display_title(title: str, paid_only: bool) -> str:
    
    '''
    Title shown in the tracker: Premium-only problems are marked as such.

    Parameters
    ----------
    title : str
        The LeetCode title.
    paid_only : bool
        Whether the problem needs LeetCode Premium.

    Returns
    -------
    txt:str
        The title, with PREMIUM_SUFFIX for Premium problems.
    '''

    return title + (PREMIUM_SUFFIX if paid_only else "")


def strip_premium(title: str) -> str:

    '''
    Remove the Premium marker added by display_title.

    Parameters
    ----------
    title : str
        A tracker title.

    Returns
    -------
    txt:str
        The plain LeetCode title.
    '''

    return title.replace(PREMIUM_SUFFIX, "")


def new_problem_row(meta: dict[str, Any], topics: list[str], pattern: str, lists: str = "") -> dict[str, Any]:
   
    '''
    Values of a new, not yet started Problems row.

    Parameters
    ----------
    meta : dict
        Problem metadata with id, title, difficulty, paid_only and slug.

    topics : list of str
        The problem's topic tags.
    
    pattern : str
        The roadmap pattern the problem is filed under.
    
    lists : str
        Comma-separated study lists containing the problem.

    Returns
    -------
    row:dict
        {column key: value}, ready for workbook.rows.write_row.
    '''

    return {
                "id": meta["id"],
                "title": display_title(meta["title"], meta["paid_only"]),
                "difficulty": meta["difficulty"],
                "pattern": pattern,
                "topics": ", ".join(topics),
                "lists": lists,
                "status": NOT_STARTED,
                "reviews": 0,
                "slug": meta["slug"]
            }