"""Fetch a LeetCode problem and print it as JSON.

Usage:
    python scripts/fetch_problem.py 42
    python scripts/fetch_problem.py trapping-rain-water
    python scripts/fetch_problem.py https://leetcode.com/problems/trapping-rain-water/
    python scripts/fetch_problem.py "Trapping Rain Water"
"""

import json
import sys

from lc_api import fetch_question, resolve_slug


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    question = fetch_question(resolve_slug(" ".join(sys.argv[1:])))
    sys.stdout.buffer.write(json.dumps(question, indent=2, ensure_ascii=False).encode("utf-8") + b"\n")


if __name__ == "__main__":
    main()
