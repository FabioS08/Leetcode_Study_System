# Fallback: infer a pattern from LeetCode topic tags (first match wins).
TOPIC_TO_PATTERN = [
                        ("Trie", "Tries"),
                        ("Shortest Path", "Advanced Graphs"),
                        ("Minimum Spanning Tree", "Advanced Graphs"),
                        ("Topological Sort", "Graphs"),
                        ("Union Find", "Graphs"),
                        ("Union-Find", "Graphs"),
                        ("Graph", "Graphs"),
                        ("Graph Theory", "Graphs"),
                        ("Backtracking", "Backtracking"),
                        ("Heap (Priority Queue)", "Heap / Priority Queue"),
                        ("Linked List", "Linked List"),
                        ("Binary Tree", "Trees"),
                        ("Tree", "Trees"),
                        ("Binary Search Tree", "Trees"),
                        ("Dynamic Programming", "1-D DP"),
                        ("Sliding Window", "Sliding Window"),
                        ("Monotonic Stack", "Stack"),
                        ("Stack", "Stack"),
                        ("Binary Search", "Binary Search"),
                        ("Two Pointers", "Two Pointers"),
                        ("Design", "Design"),
                        ("Greedy", "Greedy"),
                        ("Bit Manipulation", "Bit Manipulation"),
                        ("Breadth-First Search", "Graphs"),
                        ("Depth-First Search", "Graphs"),
                        ("Matrix", "Math & Geometry"),
                        ("Math", "Math & Geometry"),
                        ("Geometry", "Math & Geometry"),
                    ]


def pattern_from_topics(topics: list[str]) -> str:

    '''
    Infer a pattern from LeetCode topic tags.

    Parameters
    ----------
     topics:List[str]
      The problem's topic tags.

    Returns
    -------
     pattern:str
     The first pattern of TOPIC_TO_PATTERN whose topic is tagged ("2-D DP" instead of "1-D DP" for matrix problems) 
     or "Arrays & Hashing" when nothing matches.
    '''

    for topic, pattern in TOPIC_TO_PATTERN:
    
        if topic in topics:
    
            if pattern == "1-D DP" and "Matrix" in topics:
                return "2-D DP"
    
            return pattern
    
    return "Arrays & Hashing"