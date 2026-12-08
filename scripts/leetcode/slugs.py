from __future__ import annotations

from leetcode.api import all_problems, fetch_question
import re


LEETCODE_URL_RE = re.compile(r"leetcode\.com/problems/([a-z0-9-]+)")
PROBLEM_PATH_RE = re.compile(r"/problems/([a-z0-9-]+)")


def slugify(text: str) -> str:

    '''
    Turn a problem title into a LeetCode-style slug.

    Parameters
    ----------
    text : str
        A title such as "Trapping Rain Water".

    Returns
    -------
    str
        The slug, e.g. "trapping-rain-water".
    '''

    text = text.strip().lower()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    
    return re.sub(r"[\s-]+", "-", text).strip("-")


def slug_from_link(link: str) -> str | None:

    '''
    Extract the slug from a link containing "/problems/<slug>".

    Parameters
    ----------
    link : str
        A LeetCode problem URL.

    Returns
    -------
    str or None
        The slug, or None when the link has no problem path.
    '''

    match = PROBLEM_PATH_RE.search(link)
    return match.group(1) if match else None


def resolve_slug(ref: str | int) -> str:

    '''
    Turn an ID, URL, slug or title into a LeetCode title slug.

    Parameters
    ----------
    ref : str or int
        The problem reference typed by the user.

    Returns
    -------
    str
        The title slug.
    '''

    ref = str(ref).strip()
    match = LEETCODE_URL_RE.search(ref)
    
    if match:
        return match.group(1)
    
    if ref.isdigit():
        return _slug_for_id(int(ref))
    
    return slugify(ref)


def _slug_for_id(pid: int) -> str:

    '''
    Look up the slug of a problem from its frontend ID.

    Parameters
    ----------
    pid : int
        The LeetCode problem number.

    Returns
    -------
    str
        The title slug.
    '''

    problem = all_problems().get(pid)
    
    if not problem:
        raise SystemExit(f"No LeetCode problem with ID {pid}")
    
    return problem["slug"]


def problem_id(ref: str | int) -> int:

    '''
    Turn an ID, URL, slug or title into a LeetCode problem number.

    Parameters
    ----------
    ref : str or int
        The problem reference typed by the user. Digits are used as they are, without any download.

    Returns
    -------
    int
        The problem's frontend ID.
    '''

    ref = str(ref)
   
    if ref.isdigit():
        return int(ref)
    
    return fetch_question(resolve_slug(ref))["id"]