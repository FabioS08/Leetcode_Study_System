from leetcode.api import fetch_question
from leetcode.slugs import resolve_slug
from utils.console import write_utf8
import argparse
import json


def build_parser() -> argparse.ArgumentParser:

    '''
    Command-line parser of the problem fetcher.

    Returns
    -------
    argparse.ArgumentParser
        The parser.
    '''
    
    parser = argparse.ArgumentParser(description = "Fetch a LeetCode problem and print it as JSON (statement, metadata and Python stub).")
    parser.add_argument("problem", nargs = "+", help = 'ID, slug, URL or title (e.g. 42, trapping-rain-water, https://leetcode.com/problems/trapping-rain-water/ or "Trapping Rain Water")')
    
    return parser


def main() -> None:

    '''
    Print the problem named on the command line as JSON.

    Returns
    -------
    None
    '''
    
    args = build_parser().parse_args()
    question = fetch_question(resolve_slug(" ".join(args.problem)))
    write_utf8(json.dumps(question, indent = 2, ensure_ascii = False))


if __name__ == "__main__":
    main()