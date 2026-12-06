from workbook import BLUE, GREEN, NAVY, ORANGE, PURPLE, TEAL

BANNER = ("LeetCode Tracker", "Pick  →  Solve  →  Log it  →  Review when due.   This page explains each step.")
LOOP_TITLE = "Your study loop"

LOOP_CARDS = [
                ("1 · PICK", "Choose what to solve next.\n\n• Problems sheet: filter by Priority (P1 first), Pattern or a "
                             "company column\n• or ask Claude: \"what should I do next?\"", NAVY, False),
                
                ("2 · START", "In Claude Code:\n\n/new-problem 42\n\nCreates the folder, description and solution.py stub, "
                              "and marks the row In Progress.", BLUE, False),
                
                ("3 · SOLVE", "Write your solution in solution.py.\n\n• Time yourself, you'll log the minutes\n• Aim for "
                              "the optimal time complexity", TEAL, False),
                
                ("4 · STUCK?", "In Claude Code:\n\n/hint 42 <your idea>\n\nYou get a small nudge, never the solution. Say "
                               "\"more\" for a stronger one.", PURPLE, False),
                
                ("5 · LOG IT", "Record the solve: see \"Once you've solved a problem\" below.\n\nThis fills the Dashboard "
                               "and schedules your first review.", GREEN, False),
               
                ("6 · REVIEW", "When the row shows DUE, re-solve it from scratch and log the review: see \"When a problem "
                               "is due\" below.", ORANGE, False)
            ]

SOLVED_TITLE = "✅  Once you've solved a problem"
SOLVED_INTRO = "Logging takes 30 seconds. Pick ONE of these three ways; they all do the same thing."
SOLVED_CARDS = [
                    ("A · Tell Claude  (easiest)",
                    "In Claude Code, just write what happened, e.g.:\n\n\"I solved 42 on my own in 25 min, O(n) time, O(1) "
                    "space, confidence 4. Key insight: always move the pointer on the shorter wall.\"\n\nClaude fills in the "
                    "row and the Review Log. If you leave something out, it asks.", GREEN, False),
                    
                    ("B · Command line",
                    "Close this Excel file first, then from the repo folder:\n\n"
                    "python scripts/tracker.py solve 42\n  --how \"On my own\" --time 25\n  --tc \"O(n)\" --sc \"O(1)\"\n"
                    "  --confidence 4\n  --insight \"move the shorter wall\"\n\n(all on one line)", GREEN, True),
                    
                    ("C · By hand, here in Excel",
                    "On the problem's row in the Problems sheet, fill in:\n\n• Status → Solved\n• Date Solved → today "
                    "(Ctrl + ;)\n• How Solved, Time (min), Time Cx, Space Cx\n• Confidence (1-5): see the scale below\n"
                    "• Key Insight: the trick, in your own words\n• Notes / Mistakes: what tripped you up\n\nLeave Reviews at "
                    "0 and Last Reviewed empty.", GREEN, False),
                ]
SOLVED_NOTE = ("What happens next:  Next Review is calculated for you (Date Solved + the interval for your "
               "confidence). On that day, Review Due turns red (DUE) and the Dashboard's \"Due for Review\" "
               "counter goes up. Then commit your solution to git as usual.")

REVIEW_TITLE = "🔁  When a problem is due for review"
REVIEW_STEPS = ("1.  Find what's due: the Dashboard's \"Due for Review\" counter, filter the Problems sheet on "
                "Review Due = DUE, or ask Claude \"what should I review?\".\n2.  Re-solve it from scratch in a "
                "blank file. Don't look at your old solution or your Key Insight first.\n3.  Log the review, "
                "again in one of three ways:")
REVIEW_CARDS = [
                    ("A · Tell Claude",
                    "\"I reviewed 42, confidence 5.\"\n\nIf you couldn't do it:\n\"I failed 42.\"  → it is marked Needs Redo "
                    "and stays DUE until you solve it again.", ORANGE, False),
                    
                    ("B · Command line",
                    "python scripts/tracker.py review 42\n  --confidence 5\n\nAdd --redo if you failed it.\nAdd --notes "
                    "\"...\" to record what you forgot.", ORANGE, True),
                    
                    ("C · By hand, here in Excel",
                    "• Reviews → add 1\n• Last Reviewed → today (Ctrl + ;)\n• Confidence → your new rating\n• Status → Needs "
                    "Redo if you failed it\n• Optional: add a row to the Review Log sheet", ORANGE, False),
                ]
REVIEW_NOTE = ("Each review pushes the next one further out:  interval × (1 + Reviews).  For example, a "
               "confidence-5 problem reviewed twice comes back after 30 × 3 = 90 days.")

SCALES_TITLE = "How to rate yourself"
CONFIDENCE_HEADERS = ["Confidence", "What it means", "First review after (days)"]
CONFIDENCE_MEANINGS = [
                            "Couldn't solve it / no idea where to start",
                            "Solved only with heavy hints or after reading the solution",
                            "Solved it, but slowly or with bugs",
                            "Solved it cleanly, with a little hesitation",
                            "Instant: could explain it in an interview",
                        ]
HOW_SOLVED_HEADERS = ["How Solved", "Use it when…"]
HOW_SOLVED_ROWS = [
                        ["On my own", "No hints, no peeking. Using /hint with only a level-1 question still counts."],
                        ["With hints", "/hint or the LeetCode hints got you unstuck."],
                        ["Saw solution", "You read or watched the solution. Also set Confidence to 2 or lower so it comes back soon."],
                    ]
SCALES_NOTE = "The intervals can be changed in the Settings sheet (blue numbers)."

LEGEND_TITLE = "Reading the Problems sheet"
LEGEND = [  # (column kind, label, explanation)
                ("ref", "Dark blue header", "Filled in for you: ID, Problem (click it to open LeetCode), Difficulty, Pattern, Topics, Lists, company "
                                            "columns, Folder. You may change Pattern if you classify a problem differently."),
                ("input", "Blue header", "Your progress. These are the columns you fill in."),
                ("formula", "Grey header", "Formulas: Priority, Companies, Next Review, Review Due. Never type over them."),
            ]
LEGEND_NOTE = ("Priority:  P1 = Blind 75 or Grind 75 (start here)  ·  P2 = NeetCode 150  ·  P3 = extra "
               "problems the companies ask a lot.\nCompany columns:  how often that company asks the problem "
               "(0-100, all time). Blank = not tagged. 50 or more = asked a lot.\nColours:  a green row = solved  "
               "·  red DUE = review today  ·  Flag Review = Yes forces a problem into the due list.")

COMMANDS_TITLE = "Command cheat sheet  (run from the repo folder, with this file closed)"
COMMANDS_HEADERS = ["Command", "What it does"]
COMMANDS = [
                ["python scripts/tracker.py next -n 5", "Suggests what to solve next (add --company Meta, "
                                                        "--pattern Trees or --difficulty Medium)"],
                ["python scripts/tracker.py due", "Lists the problems to review today"],
                ["python scripts/tracker.py solve 42 ...", "Logs a solve (see \"Once you've solved a problem\")"],
                ["python scripts/tracker.py review 42 --confidence 4", "Logs a review (--redo if you failed it)"],
                ["python scripts/tracker.py readme", "Rebuilds README.md from your problem folders"],
                ["python scripts/build_tracker.py --refresh-companies", "Updates the company frequencies, adds new top company problems, keeps your progress"]
            ]

SOURCES = ("Sources:  Blind 75 (original list) · Grind 75 (techinterviewhandbook.org/grind75) · NeetCode 150 "
           "(neetcode.io) · company tags from github.com/liquidslr/leetcode-company-wise-problems (scraped "
           "from LeetCode Premium, so treat the frequencies as a guide, not exact numbers). Problems marked "
           "(Premium) need LeetCode Premium.")