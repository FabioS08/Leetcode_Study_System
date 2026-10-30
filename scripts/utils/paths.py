from pathlib import Path
import sys

REPO = Path(__file__).resolve().parent.parent.parent
SCRIPTS_DIR = REPO / "scripts"
TEMPLATES_DIR = SCRIPTS_DIR / "templates"
TRACKER_PATH = REPO / "LeetCode_Tracker.xlsx"
README_PATH = REPO / "README.md"
REQUIREMENTS_PATH = REPO / "requirements.txt"
PROBLEMS_DIR = REPO / "Solved Problems"                 # one "<id> - <Title>" folder per problem

VENV = REPO / ".venv"
VENV_PYTHON = VENV / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")