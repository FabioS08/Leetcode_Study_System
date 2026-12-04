from leetcode.slugs import slug_from_link
from leetcode.api import HEADERS
from utils.http import get_text
import urllib.parse
import csv
import io


COMPANY_DATA_URL = "https://raw.githubusercontent.com/liquidslr/leetcode-company-wise-problems/main/{company}/{file}"
ALL_TIME_FILE = "5. All.csv"
SIX_MONTHS_FILE = "3. Six Months.csv"


def company_rows(company: str, file: str) -> list[dict[str, str]]:

    '''
    Download one CSV of the dataset.

    Parameters
    ----------
    company : str
        The company folder, e.g. "Google".
    
    file : str
        The CSV name inside the folder, e.g. "5. All.csv".

    Returns
    -------
    list of dict
        One dict per CSV row (columns include Link, Frequency and Topics).
    '''
    
    url = COMPANY_DATA_URL.format(company=company, file=urllib.parse.quote(file))
    return list(csv.DictReader(io.StringIO(get_text(url, HEADERS))))


def company_data(companies: list[str],
                 file: str = ALL_TIME_FILE) -> tuple[dict[str, dict[str, float]], dict[str, list[str]]]:
    
    '''
    Collect how often each company asks each problem, plus the problems' topic tags.

    Parameters
    ----------
    companies : list of str
        The companies to download.
    
    file : str
        The CSV to read for each company.

    Returns
    -------
    tuple
        ({slug: {company: frequency}}, {slug: [topics]}).
    '''
    
    freq, topics = {}, {}
    
    for company in companies:
        for row in company_rows(company, file):
            _add_company_row(freq, topics, company, row)
    
    return freq, topics


def _add_company_row(freq: dict[str, dict[str, float]], topics: dict[str, list[str]], company: str,
                     row: dict[str, str]) -> None:
    
    '''
    Record one CSV row in the frequency and topic maps.

    Parameters
    ----------
    freq : dict
        {slug: {company: frequency}}, updated in place.
    
    topics : dict
        {slug: [topics]}, updated in place.
    
    company : str
        The company the row belongs to.
    
    row : dict
        The CSV row.

    Returns
    -------
    None
    '''
    slug = slug_from_link(row["Link"])
    
    if not slug:
        return
    
    freq.setdefault(slug, {})[company] = round(float(row["Frequency"]), 1)
    
    if row.get("Topics"):
        topics[slug] = [t.strip() for t in row["Topics"].split(",")]


def company_top(companies: list[str], n: int, file: str = SIX_MONTHS_FILE) -> dict[str, list[str]]:
    
    '''
    Find each company's most frequently asked problems.

    Parameters
    ----------
    companies : list of str
        The companies to download.
    
    n : int
        How many problems to keep per company.
    
    file : str
        The CSV to read for each company.

    Returns
    -------
    dict
        {company: [slug, ...]} with the n most frequent problems first.
    '''
    
    return {company: _most_frequent_slugs(company_rows(company, file), n) for company in companies}


def _most_frequent_slugs(rows: list[dict[str, str]], n: int) -> list[str]:
    
    '''
    Sort CSV rows by frequency and keep the first n slugs.

    Parameters
    ----------
    rows : list of dict
        The CSV rows of one company.
    
    n : int
        How many slugs to keep.

    Returns
    -------
    list of str
        The slugs, most frequent first.
    '''
    
    rows = sorted(rows, key=lambda row: -float(row["Frequency"]))
    slugs = [slug_from_link(row["Link"]) for row in rows]
    
    return [slug for slug in slugs if slug][:n]