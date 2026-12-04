# Pattern order follows the NeetCode roadmap, so the tracker reads like a study plan.
PATTERNS = [
                "Arrays & Hashing",
                "Two Pointers",
                "Sliding Window",
                "Stack",
                "Binary Search",
                "Linked List",
                "Trees",
                "Tries",
                "Heap / Priority Queue",
                "Backtracking",
                "Graphs",
                "Advanced Graphs",
                "1-D DP",
                "2-D DP",
                "Greedy",
                "Intervals",
                "Math & Geometry",
                "Bit Manipulation",
                "Design"
            ]


NEETCODE_150 = {
                    "Arrays & Hashing": [
                                            "contains-duplicate", "valid-anagram", "two-sum", "group-anagrams", "top-k-frequent-elements",
                                            "encode-and-decode-strings", "product-of-array-except-self", "valid-sudoku",
                                            "longest-consecutive-sequence",
                                        ],

                    "Two Pointers": [
                                        "valid-palindrome", "two-sum-ii-input-array-is-sorted", "3sum", "container-with-most-water",
                                        "trapping-rain-water",
                                    ],

                    "Sliding Window": [
                                        "best-time-to-buy-and-sell-stock", "longest-substring-without-repeating-characters",
                                        "longest-repeating-character-replacement", "permutation-in-string", "minimum-window-substring",
                                        "sliding-window-maximum",
                                    ],

                    "Stack": [
                                "valid-parentheses", "min-stack", "evaluate-reverse-polish-notation", "generate-parentheses",
                                "daily-temperatures", "car-fleet", "largest-rectangle-in-histogram",
                            ],

                    "Binary Search": [
                                        "binary-search", "search-a-2d-matrix", "koko-eating-bananas", "find-minimum-in-rotated-sorted-array",
                                        "search-in-rotated-sorted-array", "time-based-key-value-store", "median-of-two-sorted-arrays",
                                    ],

                    "Linked List": [
                                        "reverse-linked-list", "merge-two-sorted-lists", "linked-list-cycle", "reorder-list",
                                        "remove-nth-node-from-end-of-list", "copy-list-with-random-pointer", "add-two-numbers",
                                        "find-the-duplicate-number", "lru-cache", "merge-k-sorted-lists", "reverse-nodes-in-k-group",
                                    ],

                    "Trees": [
                                "invert-binary-tree", "maximum-depth-of-binary-tree", "diameter-of-binary-tree", "balanced-binary-tree",
                                "same-tree", "subtree-of-another-tree", "lowest-common-ancestor-of-a-binary-search-tree",
                                "binary-tree-level-order-traversal", "binary-tree-right-side-view", "count-good-nodes-in-binary-tree",
                                "validate-binary-search-tree", "kth-smallest-element-in-a-bst",
                                "construct-binary-tree-from-preorder-and-inorder-traversal", "binary-tree-maximum-path-sum",
                                "serialize-and-deserialize-binary-tree",
                            ],

                    "Tries": [
                                "implement-trie-prefix-tree", "design-add-and-search-words-data-structure", "word-search-ii",
                            ],

                    "Heap / Priority Queue": [
                                                "kth-largest-element-in-a-stream", "last-stone-weight", "k-closest-points-to-origin",
                                                "kth-largest-element-in-an-array", "task-scheduler", "design-twitter", "find-median-from-data-stream",
                                            ],

                    "Backtracking": [
                                        "subsets", "combination-sum", "combination-sum-ii", "permutations", "subsets-ii", "word-search",
                                        "palindrome-partitioning", "letter-combinations-of-a-phone-number", "n-queens",
                                    ],

                    "Graphs": [
                                    "number-of-islands", "max-area-of-island", "clone-graph", "walls-and-gates", "rotting-oranges",
                                    "pacific-atlantic-water-flow", "surrounded-regions", "course-schedule", "course-schedule-ii",
                                    "graph-valid-tree", "number-of-connected-components-in-an-undirected-graph", "redundant-connection",
                                    "word-ladder",
                                ],

                    "Advanced Graphs": [
                                            "reconstruct-itinerary", "min-cost-to-connect-all-points", "network-delay-time", "swim-in-rising-water",
                                            "alien-dictionary", "cheapest-flights-within-k-stops",
                                        ],

                    "1-D DP": [
                                    "climbing-stairs", "min-cost-climbing-stairs", "house-robber", "house-robber-ii",
                                    "longest-palindromic-substring", "palindromic-substrings", "decode-ways", "coin-change",
                                    "maximum-product-subarray", "word-break", "longest-increasing-subsequence",
                                    "partition-equal-subset-sum",
                                ],

                    "2-D DP": [
                                    "unique-paths", "longest-common-subsequence", "best-time-to-buy-and-sell-stock-with-cooldown",
                                    "coin-change-ii", "target-sum", "interleaving-string", "longest-increasing-path-in-a-matrix",
                                    "distinct-subsequences", "edit-distance", "burst-balloons", "regular-expression-matching",
                                ],

                    "Greedy": [
                                    "maximum-subarray", "jump-game", "jump-game-ii", "gas-station", "hand-of-straights",
                                    "merge-triplets-to-form-target-triplet", "partition-labels", "valid-parenthesis-string",
                                ],

                    "Intervals": [
                                        "insert-interval", "merge-intervals", "non-overlapping-intervals", "meeting-rooms", "meeting-rooms-ii",
                                        "minimum-interval-to-include-each-query",
                                    ],

                    "Math & Geometry": [
                                            "rotate-image", "spiral-matrix", "set-matrix-zeroes", "happy-number", "plus-one", "powx-n",
                                            "multiply-strings", "detect-squares",
                                        ],

                    "Bit Manipulation": [
                                            "single-number", "number-of-1-bits", "counting-bits", "reverse-bits", "missing-number",
                                            "sum-of-two-integers", "reverse-integer",
                                        ]
                }


# Original Blind 75 (uses Combination Sum IV, unlike NeetCode's variant).
BLIND_75 = {
                "two-sum", "best-time-to-buy-and-sell-stock", "contains-duplicate", "product-of-array-except-self",
                "maximum-subarray", "maximum-product-subarray", "find-minimum-in-rotated-sorted-array",
                "search-in-rotated-sorted-array", "3sum", "container-with-most-water", "sum-of-two-integers",
                "number-of-1-bits", "counting-bits", "missing-number", "reverse-bits", "climbing-stairs", "coin-change",
                "longest-increasing-subsequence", "longest-common-subsequence", "word-break", "combination-sum-iv",
                "house-robber", "house-robber-ii", "decode-ways", "unique-paths", "jump-game", "clone-graph",
                "course-schedule", "pacific-atlantic-water-flow", "number-of-islands", "longest-consecutive-sequence",
                "alien-dictionary", "graph-valid-tree", "number-of-connected-components-in-an-undirected-graph",
                "insert-interval", "merge-intervals", "non-overlapping-intervals", "meeting-rooms", "meeting-rooms-ii",
                "reverse-linked-list", "linked-list-cycle", "merge-two-sorted-lists", "merge-k-sorted-lists",
                "remove-nth-node-from-end-of-list", "reorder-list", "set-matrix-zeroes", "spiral-matrix", "rotate-image",
                "word-search", "longest-substring-without-repeating-characters", "longest-repeating-character-replacement",
                "minimum-window-substring", "valid-anagram", "group-anagrams", "valid-parentheses", "valid-palindrome",
                "longest-palindromic-substring", "palindromic-substrings", "encode-and-decode-strings",
                "maximum-depth-of-binary-tree", "same-tree", "invert-binary-tree", "binary-tree-maximum-path-sum",
                "binary-tree-level-order-traversal", "serialize-and-deserialize-binary-tree", "subtree-of-another-tree",
                "construct-binary-tree-from-preorder-and-inorder-traversal", "validate-binary-search-tree",
                "kth-smallest-element-in-a-bst", "lowest-common-ancestor-of-a-binary-search-tree",
                "implement-trie-prefix-tree", "design-add-and-search-words-data-structure", "word-search-ii",
                "top-k-frequent-elements", "find-median-from-data-stream"
            }


# Grind 75 (default 8-week plan, techinterviewhandbook.org/grind75).
GRIND_75 = {
                "two-sum", "valid-parentheses", "merge-two-sorted-lists", "best-time-to-buy-and-sell-stock",
                "valid-palindrome", "invert-binary-tree", "valid-anagram", "binary-search", "flood-fill",
                "lowest-common-ancestor-of-a-binary-search-tree", "balanced-binary-tree", "linked-list-cycle",
                "implement-queue-using-stacks", "first-bad-version", "ransom-note", "climbing-stairs", "longest-palindrome",
                "reverse-linked-list", "majority-element", "add-binary", "diameter-of-binary-tree",
                "middle-of-the-linked-list", "maximum-depth-of-binary-tree", "contains-duplicate", "maximum-subarray",
                "insert-interval", "01-matrix", "k-closest-points-to-origin", "longest-substring-without-repeating-characters",
                "3sum", "binary-tree-level-order-traversal", "clone-graph", "evaluate-reverse-polish-notation",
                "course-schedule", "implement-trie-prefix-tree", "coin-change", "product-of-array-except-self", "min-stack",
                "validate-binary-search-tree", "number-of-islands", "rotting-oranges", "search-in-rotated-sorted-array",
                "combination-sum", "permutations", "merge-intervals", "lowest-common-ancestor-of-a-binary-tree",
                "time-based-key-value-store", "accounts-merge", "sort-colors", "word-break", "partition-equal-subset-sum",
                "string-to-integer-atoi", "spiral-matrix", "subsets", "binary-tree-right-side-view",
                "longest-palindromic-substring", "unique-paths", "construct-binary-tree-from-preorder-and-inorder-traversal",
                "container-with-most-water", "letter-combinations-of-a-phone-number", "word-search",
                "find-all-anagrams-in-a-string", "minimum-height-trees", "task-scheduler", "lru-cache",
                "kth-smallest-element-in-a-bst", "minimum-window-substring", "serialize-and-deserialize-binary-tree",
                "trapping-rain-water", "find-median-from-data-stream", "word-ladder", "basic-calculator",
                "maximum-profit-in-job-scheduling", "merge-k-sorted-lists", "largest-rectangle-in-histogram",
            }

# Patterns for list problems that are not part of NeetCode 150.
EXTRA_PATTERNS = {
                    "combination-sum-iv": "1-D DP",
                    "flood-fill": "Graphs",
                    "implement-queue-using-stacks": "Stack",
                    "first-bad-version": "Binary Search",
                    "ransom-note": "Arrays & Hashing",
                    "longest-palindrome": "Arrays & Hashing",
                    "majority-element": "Arrays & Hashing",
                    "add-binary": "Bit Manipulation",
                    "middle-of-the-linked-list": "Linked List",
                    "01-matrix": "Graphs",
                    "lowest-common-ancestor-of-a-binary-tree": "Trees",
                    "accounts-merge": "Graphs",
                    "sort-colors": "Two Pointers",
                    "string-to-integer-atoi": "Math & Geometry",
                    "find-all-anagrams-in-a-string": "Sliding Window",
                    "minimum-height-trees": "Graphs",
                    "basic-calculator": "Stack",
                    "maximum-profit-in-job-scheduling": "1-D DP",
                }