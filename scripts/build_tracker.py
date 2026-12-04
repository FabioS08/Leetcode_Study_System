from commands.build import build_tracker, rebuild_views, refresh_companies
from utils.paths import TRACKER_PATH
import argparse


def build_parser() -> argparse.ArgumentParser:

    '''
    Command-line parser of the build modes.

    Returns
    -------
    argparse.ArgumentParser
        The parser.
    '''
    
    parser = argparse.ArgumentParser(description = "Build LeetCode_Tracker.xlsx from the curated lists + company-tag data. "
                                                   "With no option it creates the tracker (and refuses to overwrite an existing one).")
    parser.add_argument("--out", default = str(TRACKER_PATH), help = "Write the new tracker somewhere else")
    parser.add_argument("--force", action = "store_true", help = "Recreate the tracker from scratch (your progress is LOST)")
    parser.add_argument("--refresh-companies", action = "store_true", help = "Update the company frequencies and add new top problems, keeping your progress")
    parser.add_argument("--rebuild-views", "--rebuild-guide", dest = "rebuild_views", action = "store_true", help = "redraw Guide + Dashboard and restyle the other sheets, keeping your progress")
    return parser


def main() -> None:

    '''
    Parse the command line and run the chosen build mode.

    Returns
    -------
    None
    '''

    args = build_parser().parse_args()

    if args.refresh_companies:
        refresh_companies()

    elif args.rebuild_views:
        rebuild_views()

    else:
        build_tracker(args.out, args.force)


if __name__ == "__main__":
    main()