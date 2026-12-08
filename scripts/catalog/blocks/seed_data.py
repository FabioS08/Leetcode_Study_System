from typing import Any, NamedTuple


class SeedData(NamedTuple):

    '''
    Everything downloaded to seed the tracker.

    Parameters
    ----------
    problems : dict
        {slug: {id, title, slug, difficulty, paid_only}} for every LeetCode problem.

    freq : dict
        {slug: {company: frequency}}.

    topics : dict
        {slug: [topics]} from the company dataset.

    top : dict
        {company: [slug, ...]}, each company's most asked problems.
    '''

    problems: dict[str, dict[str, Any]]
    freq: dict[str, dict[str, float]]
    topics: dict[str, list[str]]
    top: dict[str, list[str]]