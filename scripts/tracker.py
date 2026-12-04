from workbook.layout import COMPANY_KEYS, DIFFICULTIES, HOW_SOLVED, IN_PROGRESS
from commands.progress import add_problem, review_problem, solve_problem
from commands.planning import list_due, suggest_next
from commands.readme import generate_readme
from utils.console import configure_stdout
from typing import Any
import argparse


def main() -> None:

    '''
    Parse the command line and run the chosen command.
    '''

    configure_stdout()
    args = vars(build_parser().parse_args())
    command = args.pop("func")
    args.pop("command")
    command(**args)


def _add_add_parser(sub: Any) -> None:

    '''
    The add subcommand.

    Parameters
    ----------
     sub:argparse._SubParsersAction
      The subcommand registry.
    '''

    p = sub.add_parser("add", help = "Add a problem (or mark it In Progress)", description = "Add a problem to the tracker or mark it In Progress if it is already there. "
                                                                                             'Example: add 42 --folder "42 - Trapping Rain Water"')
    p.add_argument("problem", help = "ID, slug, URL or title")
    p.add_argument("--pattern", help = "Roadmap pattern (default: the current one or inferred from the topics)")
    p.add_argument("--folder", help = "Solution folder name, linked from the row")
    p.add_argument("--status", default = IN_PROGRESS, help = "status given to a problem that was not started (default: %(default)s)")
    p.set_defaults(func = add_problem)


def _add_progress_arguments(p: argparse.ArgumentParser) -> None:

    '''
    Arguments shared by solve and review.

    Parameters
    ----------
     p:argparse.ArgumentParser
      The subcommand parser.
    '''

    p.add_argument("problem", help = "ID, slug, URL or title")
    p.add_argument("--confidence", type = int, choices = range(1, 6), help = "1 (no idea) to 5 (could explain it in an interview)")
    p.add_argument("--time", type = int, help = "Minutes spent")
    p.add_argument("--notes", help = "Sppended to Notes / Mistakes with today's date")
    p.add_argument("--insight", help = "Replaces Key Insight")
    p.add_argument("--date", help = "yyyy-mm-dd (default: today)")
    p.add_argument("--redo", action = "store_true", help = "Mark as Needs Redo")


def _add_solve_parser(sub: Any) -> None:

    '''
    The solve subcommand.

    Parameters
    ----------
     sub:argparse._SubParsersAction
      The subcommand registry.
    '''

    p = sub.add_parser("solve", help = "record a solve", description = "Record a solve. Example: solve 42 --how \"On my own\" --time 25 --tc \"O(n)\" "
                                                                       "--sc \"O(1)\" --confidence 4 --insight \"two pointers, move the smaller wall\"")
    _add_progress_arguments(p)
    p.add_argument("--how", choices = HOW_SOLVED, help = "How the problem was solved")
    p.add_argument("--tc", help = "Time complexity, e.g. O(n)")
    p.add_argument("--sc", help = "Space complexity, e.g. O(1)")
    p.add_argument("--folder", help = "Solution folder name, linked from the row")
    p.set_defaults(func = solve_problem)


def _add_review_parser(sub: Any) -> None:

    '''
    The review subcommand.

    Parameters
    ----------
     sub:argparse._SubParsersAction
      The subcommand registry.
    '''

    p = sub.add_parser("review", help = "Record a spaced-repetition review", description = "Record a spaced-repetition review. "
                                                                                           'Example: review 42 --confidence 5 --notes "forgot the empty input case"')
    _add_progress_arguments(p)
    p.set_defaults(func = review_problem)


def _add_due_parser(sub: Any) -> None:

    '''
    The due subcommand.

    Parameters
    ----------
     sub:argparse._SubParsersAction
      The subcommand registry.
    '''

    p = sub.add_parser("due", help = "List problems due for review", description = "List the problems to review today.")
    p.add_argument("--limit", type = int, default = 50, help = "Maximum number of problems listed (default: %(default)s)")
    p.set_defaults(func = list_due)


def _add_next_parser(sub: Any) -> None:

    '''
    The next subcommand.

    Parameters
    ----------
     sub:argparse._SubParsersAction
      The subcommand registry.
    '''

    p = sub.add_parser("next", help = "Suggest unsolved problems", description = "Suggest the next unsolved problems. Example: next -n 5 --company Google")
    p.add_argument("-n", type = int, default = 5, help = "How many problems to suggest (default: %(default)s)")
    p.add_argument("--company", choices = COMPANY_KEYS, help = "Only problems this company asks")
    p.add_argument("--pattern", help = "Only problems of this roadmap pattern")
    p.add_argument("--difficulty", choices = DIFFICULTIES, help = "Only problems of this difficulty")
    p.set_defaults(func=suggest_next)


def build_parser() -> argparse.ArgumentParser:

    '''
    Command-line parser with one subcommand per tracker command; each sets func to the function to call.

    Returns
    -------
     argparse.ArgumentParser
      The parser.
    '''

    parser = argparse.ArgumentParser(description = "Day-to-day commands for LeetCode_Tracker.xlsx (close the file in Excel first).")
    sub = parser.add_subparsers(dest = "command", required = True)
    _add_add_parser(sub)
    _add_solve_parser(sub)
    _add_review_parser(sub)
    _add_due_parser(sub)
    _add_next_parser(sub)
    sub.add_parser("readme", help = "regenerate README.md", description = "Regenerate README.md from the problem folders, the templates and the tracker.").set_defaults(func = generate_readme)
    
    return parser


if __name__ == "__main__":
    main()