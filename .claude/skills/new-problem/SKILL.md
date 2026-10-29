---
name: new-problem
description: Scaffold a new LeetCode problem in this repo - creates the "<id> - <Title>" folder with description.md and a solution.py stub, adds/updates the row in LeetCode_Tracker.xlsx and regenerates README.md. Use when the user wants to start, add or set up a LeetCode problem (by number, URL, slug or title).
argument-hint: "<problem id | leetcode url | slug | title>"
---

# New LeetCode problem

Target: `$ARGUMENTS`

If no problem was given, run `python scripts/tracker.py next -n 5` and ask the user which one to start.
All commands run from the repo root. If a tracker command fails with "close it in Excel", ask the user to close
`LeetCode_Tracker.xlsx` and re-run it.

## 1. Fetch the problem

```
python scripts/fetch_problem.py $ARGUMENTS
```

Prints JSON: `id`, `title`, `slug`, `url`, `difficulty`, `paid_only`, `topics`, `content_html`,
`python_snippet`. If `content_html` is null (Premium problem), ask the user to paste the statement instead of
inventing one.

## 2. Create the folder

Folder name: `<id> - <title>` inside `Solved Problems/` (e.g. `Solved Problems/6 - Zigzag Conversion`). Remove
characters Windows forbids in paths (`\ / : * ? " < > |`). If the folder already exists, do not overwrite
anything - tell the user and stop after step 4.

## 3. Write `description.md`

Convert `content_html` to Markdown in exactly this house style (see `Solved Problems/3 - Longest Substring Without
Repeating Characters/description.md`):

```markdown
# <id>. <title>

## 📝 Problem Statement
<statement: <code> -> `backticks`, <strong> -> **bold**, <em> -> *italic*, decode HTML entities,
<pre> diagrams -> fenced code blocks, <img> -> ![](src)>

---

## 💡 Examples

### Example 1
> **Input:** `s = "abcabcbb"`  
> **Output:** `3`  
> **Explanation:** The answer is `"abc"`, with the length of 3.

---

## ⚙️ Constraints
* $0 \le \text{s.length} \le 5 \times 10^4$
* `s` consists of English letters, digits, symbols and spaces.

---
```

Rules:
- Every example line inside the `>` quote ends with two spaces (Markdown line break), except the last.
- Numeric constraints become LaTeX: `<=` -> `\le`, `10<sup>4</sup>` -> `10^4`, `*` between numbers ->
  `\times`, identifiers like `s.length` / `nums[i]` -> `\text{...}`. Non-numeric constraints stay as text.
- If there is a **Follow-up** paragraph, add a `## 🚀 Follow-up` section before the final `---`.
- Use only the fetched content. Don't add hints, approaches or solutions.

## 4. Write `solution.py`

Start from `python_snippet` (LeetCode's `class Solution(object)` Python 2 style, matching the existing
solutions). Keep any commented `ListNode` / `TreeNode` definitions at the top. Format it like the existing
files: blank line after the `class` line, blank line after the `def` line, then the docstring, then `pass` as
the body:

```python
class Solution(object):

    def convert(self, s, numRows):

        """
        :type s: str
        :type numRows: int
        :rtype: str
        """

        pass
```

Do **not** write the solution unless the user explicitly asks - solving it is their practice.

## 5. Update the tracker and README

Choose the pattern from: Arrays & Hashing, Two Pointers, Sliding Window, Stack, Binary Search, Linked List,
Trees, Tries, Heap / Priority Queue, Backtracking, Graphs, Advanced Graphs, 1-D DP, 2-D DP, Greedy, Intervals,
Math & Geometry, Bit Manipulation, Design. Base it on the main technique the problem is about, not on the
first topic tag. If the problem is already in the tracker, its pattern is kept unless you pass `--pattern`.

```
python scripts/tracker.py add <id> --folder "<folder name>" --pattern "<pattern>"
python scripts/tracker.py readme
```

`--folder` is the folder name only, without `Solved Problems/`. `add` marks the problem **In Progress** (creating the row from LeetCode data if it is not one of the seeded
problems); `readme` rebuilds README.md stats and table from the problem folders.

## 6. Report

Reply in a few lines: folder created, difficulty, pattern, which study lists / companies it belongs to (from
the `add` output or the tracker row), and how to log the result once solved, e.g.

```
python scripts/tracker.py solve <id> --how "On my own" --time 25 --tc "O(n)" --sc "O(1)" --confidence 4 --insight "..."
```

(or just tell Claude "I solved <id> in 25 minutes, confidence 4"). Mention `/hint <id> <your idea>` if they get
stuck. Don't commit unless asked; if asked, follow the
repo's message style: `<Title> (Description and Solution) Upload`.