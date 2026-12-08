from __future__ import annotations

from utils import PROBLEMS_DIR, REPO, REQUIREMENTS_PATH, SCRIPTS_DIR, TRACKER_PATH, VENV, VENV_PYTHON
from pathlib import Path
import subprocess
import argparse
import shutil
import venv
import sys


def build_parser() -> argparse.ArgumentParser:

    '''
    Command-line parser of the setup.

    Returns
    -------
    argparse.ArgumentParser
        The parser.
    '''

    parser = argparse.ArgumentParser(description = "One-time setup: create .venv, install the requirements and build LeetCode_Tracker.xlsx if it is missing. "
                                                   "Safe to re-run: it reuses .venv and never overwrites an existing tracker unless --fresh is given. "
                                                   "Runs with any Python 3.9+, so it only uses the standard library (openpyxl is not installed yet).")
    parser.add_argument("--fresh", action = "store_true", help = "Start from a clean slate: rebuild LeetCode_Tracker.xlsx without progress, empty Solved Problems/ and regenerate README.md")
    parser.add_argument("-y", "--yes", action = "store_true", help = "Skip the confirmation prompt when using --fresh")

    return parser


def _confirm_fresh(yes: bool) -> None:

    '''
    Ask for confirmation before wiping 'Solved Problems/' and LeetCode_Tracker.xlsx.

    Parameters
    ----------
    yes : bool
        Skip the prompt when True.
    '''

    if yes:
        return

    try:
       
        answer = input(f"This will empty {PROBLEMS_DIR.name}/, reset {TRACKER_PATH.name} (progress is LOST) and regenerate README.md. Continue? [y/N] ").strip().lower()
    
    except (EOFError, KeyboardInterrupt):
        raise SystemExit("\nSetup cancelled.")

    if answer not in ("y", "yes"):
        raise SystemExit("Setup cancelled.")


def _check_python() -> None:

    '''
    Stop when the interpreter is older than Python 3.9.
    '''

    if sys.version_info < (3, 9):
        raise SystemExit("Python 3.9 or newer is required.")
    

def _ensure_venv() -> None:

    '''
    Create the virtual environment unless it already exists.
    '''
    
    if VENV_PYTHON.exists():
        print(f"Using the existing virtual environment in {VENV.name}/")
    
    else:
        print(f"Creating the virtual environment in {VENV.name}/ ...")
        venv.create(VENV, with_pip = True)


def _run(*cmd: str | Path) -> None:

    '''
    Run a command from the repository root, stopping the setup if it fails.

    Parameters
    ----------
     *cmd:str or Path
      The program and its arguments.
    '''

    if subprocess.run([str(c) for c in cmd], cwd = REPO).returncode:
        raise SystemExit(f"Setup stopped: '{' '.join(str(c) for c in cmd)}' failed.")


def _install_requirements() -> None:

    '''
    Install requirements.txt into the virtual environment.
    '''
    
    print("Installing the requirements ...")
    _run(VENV_PYTHON, "-m", "pip", "install", "--quiet", "--disable-pip-version-check", "-r", REQUIREMENTS_PATH)


def _ensure_tracker(fresh: bool = False) -> None:

    '''
    Build the tracker with the virtual environment's Python, unless it already exists (or fresh is True).

    Parameters
    ----------
    fresh : bool
        Rebuild the tracker from scratch even if it already exists (wipes progress).
    '''

    if fresh:
        print(f"Building a fresh {TRACKER_PATH.name} (downloads the LeetCode and company data - wait about a minute)...")
        _run(VENV_PYTHON, SCRIPTS_DIR / "build_tracker.py", "--force")

    elif TRACKER_PATH.exists():
        print(f"{TRACKER_PATH.name} already exists: kept as it is, progress included.")

    else:
        print(f"Building {TRACKER_PATH.name} (downloads the LeetCode and company data - wait about a minute)...")
        _run(VENV_PYTHON, SCRIPTS_DIR / "build_tracker.py")


def _reset_problems_dir() -> None:

    '''
    Empty Solved Problems/ and ensure the folder exists.
    '''

    if PROBLEMS_DIR.exists():
    
        for entry in PROBLEMS_DIR.iterdir():

            if entry.is_dir():
                shutil.rmtree(entry)
    
            else:
                entry.unlink()
    
    else:
        PROBLEMS_DIR.mkdir(parents = True, exist_ok = True)

    print(f"Reset {PROBLEMS_DIR.name}/ to an empty folder.")


def _regenerate_readme() -> None:

    '''
    Regenerate README.md from the current Solved Problems/ and tracker.
    '''

    _run(VENV_PYTHON, SCRIPTS_DIR / "tracker.py", "readme")


def main() -> None:

    '''
    Run every setup step.
    '''

    args = build_parser().parse_args()
    _check_python()

    if args.fresh:
        _confirm_fresh(args.yes)

    _ensure_venv()
    _install_requirements()
    _ensure_tracker(fresh = args.fresh)

    if args.fresh:
        _reset_problems_dir()
        _regenerate_readme()

    activate = r".venv\Scripts\activate" if sys.platform == "win32" else "source .venv/bin/activate"
    print(f"\nDone. Activate the environment before running the other commands:\n    {activate}")


if __name__ == "__main__":
    main()