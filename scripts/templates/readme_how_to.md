## 🚀 How To Use
Problems can be started, logged and reviewed either through Claude Code or by running the scripts by hand. Both start with a one-time setup that creates a virtual environment in `.venv/`, installs the requirements and builds `LeetCode_Tracker.xlsx` if it does not exist yet. Keep the tracker closed in Excel while a command runs.

<details>
<summary><b>With Claude Code 🤖</b></summary>
<br>

Open the repository in Claude Code: [CLAUDE.md](./CLAUDE.md) and the skills in [.claude/skills](./.claude/skills/) tell Claude how to drive the scripts, so plain requests are enough.

| Goal | What to type |
| :--- | :--- |
| Set up the repository (keeps existing `Solved Problems/` and progress) | *"Set up the repo"* |
| Set up a clean repository (empties `Solved Problems/` and resets tracker) | *"Set up the repo fresh"* |
| Start a problem | `/new-problem 42` (an ID, URL, slug or title) |
| Get unstuck | `/hint 42 <your idea, or where you are stuck>` |
| Log a solve | *"I solved 42 on my own in 25 min, O(n) time, O(1) space, confidence 4, the trick was two pointers"* |
| Log a review | *"I reviewed 42, confidence 5"* (or *"I failed 42"* to mark it for a redo) |
| Plan the day | *"What should I review?"* · *"What should I do next for Google?"* |
| Refresh the company data | *"Refresh the company frequencies"* |

`/new-problem` creates the folder with the statement and an empty `solution.py`, adds the problem to the tracker and updates this README. `/hint` gives the smallest nudge that unblocks you, never the solution. Claude does not write a solution unless explicitly asked, and asks for the confidence and how a problem was solved instead of guessing them.

</details>

<br>

<details>
<summary><b>Manually 💻</b></summary>
<br>

Run the commands from the repository root, with Python 3.9 or newer.

0. **Set up the repository** (once)

    ```bash
    python scripts/setup.py            # keeps any existing Solved Problems/ and tracker progress
    python scripts/setup.py --fresh    # clean start: empties Solved Problems/, rebuilds a blank tracker and updates README.md
    ```

    Then activate the environment in every new terminal:

    ```bash
    .venv\Scripts\activate       # Windows
    source .venv/bin/activate    # macOS / Linux
    ```

1. **Start a problem**

    ```bash
    python scripts/fetch_problem.py 42    # prints the statement and the Python stub as JSON
    ```

    Create `Solved Problems/42 - Trapping Rain Water/` with `description.md` and `solution.py`, then:

    ```bash
    python scripts/tracker.py add 42 --folder "42 - Trapping Rain Water"
    python scripts/tracker.py readme
    ```

2. **Log a solve** (`--how` is one of `On my own`, `With hints`, `Saw solution`)

    ```bash
    python scripts/tracker.py solve 42 --how "On my own" --time 25 --tc "O(n)" --sc "O(1)" --confidence 4 --insight "two pointers, move the smaller wall"
    ```

3. **Log a review**

    ```bash
    python scripts/tracker.py review 42 --confidence 5    # add --redo if you could not solve it
    ```

4. **Plan**

    ```bash
    python scripts/tracker.py due                           # problems due for review today
    python scripts/tracker.py next -n 5 --company Google    # what to solve next (also --pattern, --difficulty)
    ```

5. **Refresh the company data** (e.g. once a month): updates the frequencies and adds the companies' new most asked problems, keeping every existing problem and your progress

    ```bash
    python scripts/build_tracker.py --refresh-companies
    ```

The tracker can also be filled in by hand in Excel: its **Guide** sheet explains every column.

</details>


## 🗼 Repository Structure
This repository is organized as follows:

<details>
<summary><b>Visualize Repository Structure</b></summary>
<br>

```text
Leetcode_Study_System/
│
├── Solved Problems/           # One "<id> - <Title>" folder per problem
│   │
│   └── 1 - Two Sum/
│   │   │
│   │   ├── description.md     # Problem statement
│   │   └── solution.py        # My solution
│   │
│   └── N - Problem X
│
├── scripts/
│   │
│   ├── setup.py               # Entry point: one-time setup (.venv, requirements, tracker)
│   ├── tracker.py             # Entry point: day-to-day CLI (add, solve, review, due, next, readme)
│   ├── fetch_problem.py       # Entry point: downloads a problem from LeetCode as JSON
│   ├── build_tracker.py       # Entry point: builds or refreshes LeetCode_Tracker.xlsx
│   │
│   ├── commands/              # What each entry point does (build, progress, planning, readme)
│   ├── sheets/                # Layout of the Guide and Dashboard sheets, styling of the data sheets
│   ├── catalog/               # Study lists, patterns and the seeding of a new tracker
│   ├── leetcode/              # LeetCode API, company-tag dataset and problem slugs
│   ├── workbook/              # Tracker layout, formulas, rows, review log and review schedule
│   ├── utils/                 # Standard-library helpers (paths, dates, HTTP, console)
│   └── templates/             # Intro and how-to used to generate this README
│
├── .claude/
│   │
│   └── skills/                # /new-problem and /hint for Claude Code
│
├── CLAUDE.md                  # Rules Claude Code follows in this repository
├── LeetCode_Tracker.xlsx      # Progress, reviews and study lists
├── LICENSE                    # GNU GPL v3.0 license
├── requirements.txt           # Python dependencies
└── README.md                  # [Generated by scripts/tracker.py] ReadMe
```

Note that the entry points in `scripts/` only parse arguments, the logic is placed within the submodules.

</details>