from typing import Any
from utils.http import get_text, post_json
import json


GRAPHQL_URL = "https://leetcode.com/graphql"
ALL_PROBLEMS_URL = "https://leetcode.com/api/problems/all/"

HEADERS: dict[str, str] = {
                "User-Agent": "Mozilla/5.0 (leetcode-tracker)",
                "Referer": "https://leetcode.com",
                "Content-Type": "application/json",
            }
DIFFICULTY_BY_LEVEL: dict[int, str] = {1: "Easy", 2: "Medium", 3: "Hard"}

QUESTION_QUERY = """
query q($titleSlug: String!) {
  question(titleSlug: $titleSlug) {
    questionFrontendId title titleSlug difficulty isPaidOnly content hints
    topicTags { name }
    codeSnippets { langSlug code }
  }
}
"""


def graphql(query: str, variables: dict[str, Any]) -> dict[str, Any]:

    '''
    Run a query against LeetCode's GraphQL endpoint.

    Parameters
    ----------
    query : str
        The GraphQL query.
  
      variables : dict
        Values for the query variables.

    Returns
    -------
    dict
        The "data" member of the response.
    '''
    
    return post_json(GRAPHQL_URL, {"query": query, "variables": variables}, HEADERS)["data"]


def all_problems() -> dict[int, dict[str, Any]]:

    '''
    Download the index of every LeetCode problem.

    Returns
    -------
    dict
        {frontend_id: {id, title, slug, difficulty, paid_only}} for every problem.
    '''

    data = json.loads(get_text(ALL_PROBLEMS_URL, HEADERS))
    problems = [_problem_from_index(pair) for pair in data["stat_status_pairs"]]
    
    return {problem["id"]: problem for problem in problems}


def _problem_from_index(pair: dict[str, Any]) -> dict[str, Any]:

    '''
    Convert one entry of the problem index to a problem dict.

    Parameters
    ----------
    pair : dict
        One item of the index's "stat_status_pairs".

    Returns
    -------
    dict
        {id, title, slug, difficulty, paid_only}.
    '''
    
    stat = pair["stat"]
    
    return {
                "id": int(stat["frontend_question_id"]),
                "title": stat["question__title"],
                "slug": stat["question__title_slug"],
                "difficulty": DIFFICULTY_BY_LEVEL[pair["difficulty"]["level"]],
                "paid_only": pair["paid_only"],
            }


def fetch_question(slug: str) -> dict[str, Any]:

    '''
    Download a problem's statement and metadata.

    Parameters
    ----------
    slug : str
        The problem's title slug, e.g. "trapping-rain-water".

    Returns
    -------
    dict
        {id, title, slug, url, difficulty, paid_only, topics, hints, content_html, python_snippet}.
    '''

    question = graphql(QUESTION_QUERY, {"titleSlug": slug})["question"]
    
    if question is None:
        raise SystemExit(f"LeetCode has no problem with slug '{slug}'")
    
    return _question_from_graphql(question)


def _question_from_graphql(question: dict[str, Any]) -> dict[str, Any]:

    '''
    Convert the GraphQL "question" object to the dict returned by fetch_question.

    Parameters
    ----------
    question : dict
        The "question" member of the GraphQL response.

    Returns
    -------
    dict
        {id, title, slug, url, difficulty, paid_only, topics, hints, content_html, python_snippet}.
    '''

    snippets = {s["langSlug"]: s["code"] for s in (question.get("codeSnippets") or [])}
    return {
                "id": int(question["questionFrontendId"]),
                "title": question["title"],
                "slug": question["titleSlug"],
                "url": f"https://leetcode.com/problems/{question['titleSlug']}/",
                "difficulty": question["difficulty"],
                "paid_only": question["isPaidOnly"],
                "topics": [t["name"] for t in question["topicTags"]],
                "hints": question.get("hints") or [],
                "content_html": question.get("content"),
                "python_snippet": snippets.get("python") or snippets.get("python3"),
            }