from __future__ import annotations

from utils.paths import REPO, REQUIREMENTS_PATH, SCRIPTS_DIR, TRACKER_PATH, VENV, VENV_PYTHON
from pathlib import Path
import subprocess
import argparse
import venv
import sys


def build_parser() -> argparse.ArgumentParser:

    '''
    Command-line parser of the setup (it takes no options).

    Returns
    -------
    argparse.ArgumentParser
        The parser.
    '''

    return argparse.ArgumentParser(description = "One-time setup: create .venv, install the requirements and build LeetCode_Tracker.xlsx if it is missing. "
                                                 "Safe to re-run: it reuses .venv and never overwrites an existing tracker. Runs with any Python 3.9+, so "
                                                 "it only uses the standard library (openpyxl is not installed yet).")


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


def _ensure_tracker() -> None:

    '''
    Build the tracker with the virtual environment's Python, unless it already exists.
    '''
    
    if TRACKER_PATH.exists():
        print(f"{TRACKER_PATH.name} already exists: kept as it is, progress included.")
    
    else:
        print(f"Building {TRACKER_PATH.name} (downloads the LeetCode and company data - wait about a minute)...")
        _run(VENV_PYTHON, SCRIPTS_DIR / "build_tracker.py")


def main() -> None:

    '''
    Run every setup step.
    '''
 
    build_parser().parse_args()
    _check_python()
    _ensure_venv()
    _install_requirements()
    _ensure_tracker()
 
    activate = r".venv\Scripts\activate" if sys.platform == "win32" else "source .venv/bin/activate"
    print(f"\nDone. Activate the environment before running the other commands:\n    {activate}")


if __name__ == "__main__":
    main()