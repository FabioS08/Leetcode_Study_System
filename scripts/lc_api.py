"""Small helpers around LeetCode's public endpoints and the company-tag dataset."""

import csv
import io
import json
import re
import urllib.parse
import urllib.request

GRAPHQL_URL = "https://leetcode.com/graphql"
ALL_PROBLEMS_URL = "https://leetcode.com/api/problems/all/"

# Public dataset of LeetCode company tags (scraped from LeetCode Premium):
# https://github.com/liquidslr/leetcode-company-wise-problems
COMPANY_DATA_URL = "https://raw.githubusercontent.com/liquidslr/leetcode-company-wise-problems/main/{company}/{file}"
COMPANIES = ["Google", "Meta", "Amazon", "Apple", "Netflix", "Microsoft"]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (leetcode-tracker)",
    "Referer": "https://leetcode.com",
    "Content-Type": "application/json",
}

DIFFICULTY_BY_LEVEL = {1: "Easy", 2: "Medium", 3: "Hard"}


def _get(url, timeout=60):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8")


def graphql(query, variables):
    body = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(GRAPHQL_URL, data=body, headers=HEADERS, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))["data"]


def all_problems():
    """Return {frontend_id: {id, title, slug, difficulty, paid_only}} for every problem."""
    data = json.loads(_get(ALL_PROBLEMS_URL))
    out = {}
    for p in data["stat_status_pairs"]:
        s = p["stat"]
        pid = int(s["frontend_question_id"])
        out[pid] = {
            "id": pid,
            "title": s["question__title"],
            "slug": s["question__title_slug"],
            "difficulty": DIFFICULTY_BY_LEVEL[p["difficulty"]["level"]],
            "paid_only": p["paid_only"],
        }
    return out


def slugify(text):
    text = text.strip().lower()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    return re.sub(r"[\s-]+", "-", text).strip("-")


def resolve_slug(ref):
    """Turn an ID, URL, slug or title into a LeetCode title slug."""
    ref = str(ref).strip()
    m = re.search(r"leetcode\.com/problems/([a-z0-9-]+)", ref)
    if m:
        return m.group(1)
    if ref.isdigit():
        problem = all_problems().get(int(ref))
        if not problem:
            raise SystemExit(f"No LeetCode problem with ID {ref}")
        return problem["slug"]
    return slugify(ref)


QUESTION_QUERY = """
query q($titleSlug: String!) {
  question(titleSlug: $titleSlug) {
    questionFrontendId title titleSlug difficulty isPaidOnly content hints
    topicTags { name }
    codeSnippets { langSlug code }
  }
}
"""


def fetch_question(slug):
    q = graphql(QUESTION_QUERY, {"titleSlug": slug})["question"]
    if q is None:
        raise SystemExit(f"LeetCode has no problem with slug '{slug}'")
    snippets = {s["langSlug"]: s["code"] for s in (q.get("codeSnippets") or [])}
    return {
        "id": int(q["questionFrontendId"]),
        "title": q["title"],
        "slug": q["titleSlug"],
        "url": f"https://leetcode.com/problems/{q['titleSlug']}/",
        "difficulty": q["difficulty"],
        "paid_only": q["isPaidOnly"],
        "topics": [t["name"] for t in q["topicTags"]],
        "hints": q.get("hints") or [],
        "content_html": q.get("content"),
        "python_snippet": snippets.get("python") or snippets.get("python3"),
    }


def company_data(file="5. All.csv"):
    """Return ({slug: {company: frequency}}, {slug: [topics]}) from the company-tag dataset."""
    freq, topics = {}, {}
    for company in COMPANIES:
        url = COMPANY_DATA_URL.format(company=company, file=urllib.parse.quote(file))
        for row in csv.DictReader(io.StringIO(_get(url))):
            m = re.search(r"/problems/([a-z0-9-]+)", row["Link"])
            if not m:
                continue
            freq.setdefault(m.group(1), {})[company] = round(float(row["Frequency"]), 1)
            if row.get("Topics"):
                topics[m.group(1)] = [t.strip() for t in row["Topics"].split(",")]
    return freq, topics


def company_top(n, file="3. Six Months.csv"):
    """Return {company: [slug, ...]} with the n most frequent problems per company."""
    top = {}
    for company in COMPANIES:
        url = COMPANY_DATA_URL.format(company=company, file=urllib.parse.quote(file))
        rows = list(csv.DictReader(io.StringIO(_get(url))))
        rows.sort(key=lambda r: -float(r["Frequency"]))
        slugs = []
        for row in rows:
            m = re.search(r"/problems/([a-z0-9-]+)", row["Link"])
            if m:
                slugs.append(m.group(1))
        top[company] = slugs[:n]
    return top
