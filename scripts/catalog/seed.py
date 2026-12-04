from catalog.study_lists import BLIND_75, EXTRA_PATTERNS, GRIND_75, NEETCODE_150, PATTERNS
from catalog.patterns import pattern_from_topics
from catalog.problem_row import new_problem_row

from leetcode.companies import company_data, company_top
from leetcode.api import all_problems, fetch_question

from typing import Any, NamedTuple


COMPANY_TOP_N = 40  # The most frequent problems (last 6 months) added per company on top of the study lists
NEETCODE_150_SLUGS = {slug for slugs in NEETCODE_150.values() for slug in slugs}
STUDY_LISTS = (("Blind 75", BLIND_75), ("Grind 75", GRIND_75), ("NeetCode 150", NEETCODE_150_SLUGS))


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


def download_seed_data(companies: list[str]) -> SeedData:

    '''
    Download the LeetCode index and the company dataset.

    Parameters
    ----------
    companies : list of str
        The companies to download.

    Returns
    -------
    SeedData
        The downloaded data.
    '''
    
    print("Downloading LeetCode index and company data...")
    
    problems = {p["slug"]: p for p in all_problems().values()}
    freq, topics = company_data(companies)
    top = company_top(companies, COMPANY_TOP_N)
    
    return SeedData(problems, freq, topics, top)


def companies_by_slug(top: dict[str, list[str]]) -> dict[str, list[str]]:

    '''
    Invert the company top lists.

    Parameters
    ----------
    top : dict
        {company: [slug, ...]}.

    Returns
    -------
    dict
        {slug: [company, ...]}, companies in column order.
    '''
    
    by_slug = {}
    
    for company, slugs in top.items():
        for slug in slugs:
            by_slug.setdefault(slug, []).append(company)
    
    return by_slug


def _study_list_order() -> list[tuple[str, str]]:

    '''
    Order the study-list problems: NeetCode 150 by pattern, then the Blind 75 / Grind 75 extras.

    Returns
    -------
    list of tuple
        (slug, pattern) pairs.
    '''
    
    ordered = [(slug, pattern) for pattern in PATTERNS for slug in NEETCODE_150.get(pattern, [])]
    # Sets have no stable iteration order (it changes between runs), so ties follow the EXTRA_PATTERNS order.
    extra_order = list(EXTRA_PATTERNS)
    extras = sorted((BLIND_75 | GRIND_75) - NEETCODE_150_SLUGS, key = lambda s: (PATTERNS.index(EXTRA_PATTERNS[s]), extra_order.index(s)))
    
    return ordered + [(slug, EXTRA_PATTERNS[slug]) for slug in extras]


def _seed_order(top: dict[str, list[str]], companies: list[str]) -> list[tuple[str, str | None]]:

    '''
    Order the slugs of the new tracker.

    Parameters
    ----------
    top : dict
        {company: [slug, ...]}, each company's most asked problems.
  
    companies : list of str
        The companies, in column order.

    Returns
    -------
    list of tuple
        (slug, pattern) pairs; pattern is None for company extras, whose pattern is inferred from their topics.
    '''
    
    ordered = _study_list_order()
    known = {slug for slug, _ in ordered}
    seeds: list[tuple[str, str | None]] = [*ordered]
    seeds.extend((slug, None) for slug in _company_extras(top, companies, known))
    
    return seeds


def seed_problems(companies: list[str]) -> list[dict[str, Any]]:

    '''
    Return the ordered problem rows to put in a new tracker.

    Parameters
    ----------
    companies : list of str
        The companies whose tags and most asked problems are included.

    Returns
    -------
    list of dict
        One {column key: value} dict per problem, in tracker order.
    '''
    
    data = download_seed_data(companies)
    top_by_slug = companies_by_slug(data.top)
    rows = (_problem_row(slug, pattern, data, top_by_slug) for slug, pattern in _seed_order(data.top, companies))
    
    return [row for row in rows if row]


def _topics_for(slug: str, topics: dict[str, list[str]]) -> list[str]:

    '''
    Topic tags of a problem, downloaded from LeetCode when the company dataset lacks them.

    Parameters
    ----------
    slug : str
        The problem's title slug.
    
    topics : dict
        {slug: [topics]} from the company dataset.

    Returns
    -------
    list of str
        The topic tags.
    '''
    
    tags = topics.get(slug)
    
    if tags is None:
        tags = fetch_question(slug)["topics"]
    
    return tags


def list_names(slug: str, top_by_slug: dict[str, list[str]]) -> str:

    '''
    Describe which study lists contain a problem.

    Parameters
    ----------
    slug : str
        The problem's title slug.
    
    top_by_slug : dict
        {slug: [company, ...]} for the company top lists.

    Returns
    -------
    str
        E.g. "Blind 75, NeetCode 150, Top: Google, Meta".
    '''
    
    lists = [name for name, members in STUDY_LISTS if slug in members]
    
    if slug in top_by_slug:
        lists.append("Top: " + ", ".join(top_by_slug[slug]))
    
    return ", ".join(lists)


def _problem_row(slug: str, pattern: str | None, data: SeedData, top_by_slug: dict[str, list[str]]) -> dict[str, Any] | None:

    '''
    Build the row of one seeded problem.

    Parameters
    ----------
    slug : str
        The problem's title slug.

    pattern : str or None
        The roadmap pattern, or None to infer it from the topics.

    data : SeedData
        The downloaded data.

    top_by_slug : dict
        {slug: [company, ...]} for the company top lists.

    Returns
    -------
    dict or None
        The row, or None for unknown slugs and for untagged (JavaScript-only) or SQL company extras.
    '''

    meta = data.problems.get(slug)
    
    if not meta:
        print(f"  ! skipping unknown slug {slug}")
        return None
    
    topics = _topics_for(slug, data.topics)
    
    if pattern is None and (not topics or "Database" in topics):
        return None
    
    row = new_problem_row(meta, topics, pattern or pattern_from_topics(topics), list_names(slug, top_by_slug))
    row.update(data.freq.get(slug, {}))
    
    return row


def _company_extras(top: dict[str, list[str]], companies: list[str], known: set[str]) -> list[str]:

    '''
    List each company's most asked problems that are not known yet, without duplicates.

    Parameters
    ----------
    top : dict
        {company: [slug, ...]}, each company's most asked problems.
   
    companies : list of str
        The companies, in column order.
    
    known : set of str
        The slugs to leave out.

    Returns
    -------
    list of str
        The slugs, company by company in column order, most asked first.
    '''
    
    seen = set(known)
    extras = []
    
    for company in companies:
    
        for slug in top[company]:
    
            if slug not in seen:

                seen.add(slug)
                extras.append(slug)
    
    return extras


def company_extra_rows(data: SeedData, companies: list[str], tracked: set[str]) -> list[dict[str, Any]]:
    
    '''
    Return the rows of the companies' most asked problems that are not tracked yet.

    Parameters
    ----------
    data : SeedData
        The downloaded data.
  
      companies : list of str
        The companies, in column order.
    
    tracked : set of str
        The slugs already in the tracker.

    Returns
    -------
    list of dict
        One {column key: value} dict per new problem, in tracker order.
    '''
    
    top_by_slug = companies_by_slug(data.top)
    rows = (_problem_row(slug, None, data, top_by_slug) for slug in _company_extras(data.top, companies, tracked))
    
    return [row for row in rows if row]