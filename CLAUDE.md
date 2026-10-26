# LeetCode practice repo

Each problem lives in `<id> - <Title>/` with `description.md` and `solution.py` (`class Solution(object)` style).
`README.md` is generated - edit it with `python scripts/tracker.py readme`, not by hand.

Use the `/new-problem` skill to scaffold a new problem, and `/hint` when the user is stuck. The user solves the
problems themselves: never write or fix a solution unless they explicitly ask for it.

## Progress tracker

`LeetCode_Tracker.xlsx` holds every problem (NeetCode 150, Blind 75, Grind 75 and the most-asked problems at Google,
Meta, Amazon, Apple, Netflix and Microsoft) plus the user's progress and spaced-repetition reviews.
Update it with the CLI, not by editing the file with ad-hoc openpyxl code (the file must be closed in Excel):

| User says | Command |
| --- | --- |
| "I solved 42 in 25 min, confidence 4, trick was two pointers" | `python scripts/tracker.py solve 42 --time 25 --confidence 4 --insight "..."` (+ `--how`, `--tc`, `--sc`, `--notes`) |
| "I reviewed 42, confidence 5" | `python scripts/tracker.py review 42 --confidence 5` (`--redo` if they failed it) |
| "What should I review?" | `python scripts/tracker.py due` |
| "What should I do next?" | `python scripts/tracker.py next -n 5` (`--company Google`, `--pattern Trees`, `--difficulty Medium`) |

`--how` is one of `On my own`, `With hints`, `Saw solution`. Don't guess confidence or how a problem was solved;
ask the user if they didn't say. After `solve`, run `python scripts/tracker.py readme` if a new folder was added.

Rebuilding: `python scripts/build_tracker.py --refresh-companies` updates company frequencies and keeps progress;
`--rebuild-views` redraws the Guide and Dashboard sheets and restyles Problems / Review Log / Settings (layouts in
`scripts/guide_sheet.py`, `scripts/dashboard_sheet.py`, `scripts/data_sheets.py`) and keeps progress;
`--force` rebuilds from scratch and **wipes progress** (never run it without the user's explicit OK).
