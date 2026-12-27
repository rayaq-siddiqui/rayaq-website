import bisect
import heapq
import itertools
import math
import re
from html import unescape

LISTS = [
    {"slug": "blind-75", "title": "Blind 75", "size": 75},
    {"slug": "grind-169", "title": "Grind 169", "size": 169},
    {"slug": "neetcode-150", "title": "NeetCode 150", "size": 150},
    {"slug": "neetcode-250", "title": "NeetCode 250", "size": 250},
]

AREAS = [
    {
        "slug": "foundations",
        "title": "Foundations",
        "summary": "Big-O and amortized cost, the Python data structures and what each operation costs, recursion, and how to work an interview problem.",
    },
    {
        "slug": "arrays-hashing",
        "title": "Arrays and hashing",
        "summary": "Hash maps and sets for constant-time lookup, counting and bucketing, prefix sums, and in-place array tricks.",
    },
    {
        "slug": "two-pointers",
        "title": "Two pointers",
        "summary": "Two indices walking toward each other or in the same direction over a sorted or partitioned array.",
    },
    {
        "slug": "sliding-window",
        "title": "Sliding window",
        "summary": "A contiguous range that grows and shrinks while an invariant about its contents holds.",
    },
    {
        "slug": "stack",
        "title": "Stack",
        "summary": "Last-in, first-out matching and evaluation, and the monotonic stack for next-greater questions.",
    },
    {
        "slug": "binary-search",
        "title": "Binary search",
        "summary": "Halving a sorted range, and binary search over the answer when feasibility is monotonic.",
    },
    {
        "slug": "linked-list",
        "title": "Linked list",
        "summary": "Pointer rewiring, dummy heads, fast and slow pointers, and lists combined with hash maps.",
    },
    {
        "slug": "trees",
        "title": "Trees",
        "summary": "Depth-first and breadth-first traversal, binary search trees, and building and serializing trees.",
    },
    {
        "slug": "tries",
        "title": "Tries",
        "summary": "Prefix trees for word lookup, prefix search and pruning a search over a board.",
    },
    {
        "slug": "heap",
        "title": "Heap / priority queue",
        "summary": "Binary heaps, top-k selection, two heaps for a running median, k-way merging and quickselect.",
    },
    {
        "slug": "backtracking",
        "title": "Backtracking",
        "summary": "Choose, explore, unchoose: generating subsets, permutations and combinations, and pruning constrained searches.",
    },
    {
        "slug": "graphs",
        "title": "Graphs",
        "summary": "Representations, DFS and BFS, grids as graphs, topological sort and union-find.",
    },
    {
        "slug": "advanced-graphs",
        "title": "Advanced graphs",
        "summary": "Weighted shortest paths, minimum spanning trees and Eulerian paths.",
    },
    {
        "slug": "dp-1d",
        "title": "1-D dynamic programming",
        "summary": "Subproblems indexed by one position: memoization versus tabulation, knapsack and subsequence problems.",
    },
    {
        "slug": "dp-2d",
        "title": "2-D dynamic programming",
        "summary": "Subproblems indexed by two positions: grids, two strings, intervals and state machines.",
    },
    {
        "slug": "greedy",
        "title": "Greedy",
        "summary": "When a locally best choice is provably globally best, and Kadane's algorithm for maximum subarrays.",
    },
    {
        "slug": "intervals",
        "title": "Intervals",
        "summary": "Sorting by start, merging and inserting intervals, and sweeping events to count overlaps.",
    },
    {
        "slug": "math-geometry",
        "title": "Math and geometry",
        "summary": "Matrix rotation and spiral order, digit and modular arithmetic, fast exponentiation.",
    },
    {
        "slug": "bit-manipulation",
        "title": "Bit manipulation",
        "summary": "XOR tricks, masks, counting bits and arithmetic without arithmetic operators.",
    },
    {
        "slug": "beyond",
        "title": "Beyond the interview",
        "summary": "Tools that rarely come up in interviews but solve the hard problems: segment and Fenwick trees, string matching, bitmask DP.",
    },
]

LEVELS = ["intro", "core", "advanced"]


def _page(slug, title, area, level, summary, prerequisites=()):
    return {
        "slug": slug,
        "title": title,
        "area": area,
        "level": level,
        "summary": summary,
        "prerequisites": list(prerequisites),
        "ready": False,
    }


PAGES = [
    _page("complexity-analysis", "Complexity analysis", "foundations", "intro",
          "Big-O, best and worst case, amortized cost, and reading a problem's constraints to guess the target complexity."),
    _page("python-toolkit", "The Python toolkit", "foundations", "intro",
          "list, dict, set, deque, heapq and bisect: what each operation costs and which interview idioms they enable.",
          ["complexity-analysis"]),
    _page("recursion", "Recursion and the call stack", "foundations", "intro",
          "Base cases, the call stack, recursion trees and how to turn recursion into iteration.",
          ["complexity-analysis"]),
    _page("hash-maps-and-sets", "Hash maps and sets", "arrays-hashing", "intro",
          "Trading memory for constant-time lookup: seen-sets, complement maps and grouping by key.",
          ["python-toolkit"]),
    _page("counting-and-bucketing", "Counting and bucket sort", "arrays-hashing", "core",
          "Frequency maps, bucketing by count and canonical keys for grouping.",
          ["hash-maps-and-sets"]),
    _page("prefix-sums", "Prefix sums and products", "arrays-hashing", "core",
          "Precomputed running totals that answer range queries in constant time, and prefix sums with hash maps.",
          ["hash-maps-and-sets"]),
    _page("in-place-array-tricks", "In-place array tricks", "arrays-hashing", "core",
          "Index marking, cyclic placement and encoding strings so arrays do double duty without extra memory.",
          ["hash-maps-and-sets"]),
    _page("two-pointers", "Two pointers", "two-pointers", "intro",
          "Converging and same-direction pointers over sorted or partitioned arrays, including 3Sum.",
          ["complexity-analysis"]),
    _page("fixed-size-window", "Fixed-size sliding window", "sliding-window", "intro",
          "Sliding a window of width k and updating its summary in constant time per step.",
          ["two-pointers"]),
    _page("variable-size-window", "Variable-size sliding window", "sliding-window", "core",
          "Growing the right edge, shrinking the left until the invariant holds, and tracking the best window.",
          ["fixed-size-window", "hash-maps-and-sets"]),
    _page("stack", "Stacks", "stack", "intro",
          "Matching brackets, evaluating expressions and simulating with a last-in, first-out stack.",
          ["python-toolkit"]),
    _page("monotonic-stack", "Monotonic stack and deque", "stack", "core",
          "Keeping a stack sorted to answer next-greater and largest-rectangle questions, and the monotonic deque for window maxima.",
          ["stack", "fixed-size-window"]),
    _page("binary-search", "Binary search", "binary-search", "intro",
          "Halving a sorted range with a clear loop invariant, and searching rotated arrays.",
          ["complexity-analysis"]),
    _page("binary-search-on-answer", "Binary search on the answer", "binary-search", "core",
          "Searching the space of possible answers when a feasibility check is monotonic, and the median of two arrays.",
          ["binary-search"]),
    _page("linked-list-basics", "Linked list basics", "linked-list", "intro",
          "Reversing, merging and removing nodes with dummy heads and careful pointer rewiring.",
          ["recursion"]),
    _page("fast-slow-pointers", "Fast and slow pointers", "linked-list", "core",
          "Floyd's cycle detection, finding the middle, and treating an array as a linked list.",
          ["linked-list-basics", "two-pointers"]),
    _page("linked-list-design", "Linked lists with hash maps", "linked-list", "core",
          "The LRU cache and copying a list with random pointers: lists for order, maps for lookup.",
          ["linked-list-basics", "hash-maps-and-sets"]),
    _page("tree-dfs", "Tree depth-first search", "trees", "intro",
          "Preorder, inorder and postorder traversal, and returning values up the tree to answer height and path questions.",
          ["recursion"]),
    _page("tree-bfs", "Tree breadth-first search", "trees", "intro",
          "Level-order traversal with a queue, and questions about levels and views of a tree.",
          ["tree-dfs", "python-toolkit"]),
    _page("binary-search-trees", "Binary search trees", "trees", "core",
          "The ordering invariant, validating it, kth smallest, and lowest common ancestor in a BST.",
          ["tree-dfs", "binary-search"]),
    _page("tree-construction", "Building and serializing trees", "trees", "advanced",
          "Rebuilding a tree from traversals, serializing and deserializing, and maximum path sums.",
          ["tree-dfs", "tree-bfs"]),
    _page("tries", "Tries", "tries", "core",
          "Prefix trees for insert, search and prefix queries, wildcard search and pruning a board search.",
          ["tree-dfs", "hash-maps-and-sets"]),
    _page("heaps", "Heaps", "heap", "intro",
          "How a binary heap works, heapq idioms, and simulating schedules with a priority queue.",
          ["python-toolkit"]),
    _page("top-k-elements", "Top-k elements", "heap", "core",
          "Keeping a heap of size k to find the largest, smallest, closest or most frequent elements.",
          ["heaps", "counting-and-bucketing"]),
    _page("two-heaps", "Two heaps", "heap", "advanced",
          "A max-heap and a min-heap balanced around the middle for a running median.",
          ["heaps"]),
    _page("k-way-merge", "K-way merge", "heap", "core",
          "Merging k sorted sequences with a heap of their current heads.",
          ["heaps", "linked-list-basics"]),
    _page("quickselect", "Quickselect", "heap", "advanced",
          "Partitioning to find the kth element in expected linear time, and when it beats a heap.",
          ["top-k-elements", "two-pointers"]),
    _page("subsets-and-permutations", "Subsets, permutations and combinations", "backtracking", "core",
          "The choose-explore-unchoose template that generates every subset, permutation and combination, with and without duplicates.",
          ["recursion"]),
    _page("constraint-backtracking", "Constrained backtracking", "backtracking", "advanced",
          "Pruning searches with constraints: combination sum, word search, palindrome partitioning and N-queens.",
          ["subsets-and-permutations"]),
    _page("graph-traversal", "Graph DFS and BFS", "graphs", "intro",
          "Adjacency lists, visited sets, connected components, cloning a graph and detecting cycles.",
          ["tree-dfs", "tree-bfs"]),
    _page("grid-graphs", "Grids as graphs", "graphs", "core",
          "Flood fill, counting islands and multi-source BFS on a matrix.",
          ["graph-traversal"]),
    _page("topological-sort", "Topological sort", "graphs", "core",
          "Ordering a DAG with Kahn's algorithm or DFS finishing times, and detecting cycles in prerequisites.",
          ["graph-traversal"]),
    _page("union-find", "Union-find", "graphs", "core",
          "Disjoint sets with path compression and union by rank for connectivity and redundant edges.",
          ["graph-traversal"]),
    _page("dijkstra", "Dijkstra's algorithm", "advanced-graphs", "core",
          "Shortest paths with non-negative weights using a heap, and its variants on grids.",
          ["graph-traversal", "heaps"]),
    _page("bellman-ford", "Bellman-Ford and bounded paths", "advanced-graphs", "advanced",
          "Relaxing edges round by round for negative weights and paths limited to k edges.",
          ["dijkstra"]),
    _page("minimum-spanning-trees", "Minimum spanning trees", "advanced-graphs", "advanced",
          "Prim's and Kruskal's algorithms for connecting every node at minimum cost.",
          ["union-find", "heaps"]),
    _page("eulerian-paths", "Eulerian paths", "advanced-graphs", "advanced",
          "Hierholzer's algorithm for using every edge exactly once, as in reconstructing an itinerary.",
          ["graph-traversal"]),
    _page("dp-fundamentals", "Dynamic programming fundamentals", "dp-1d", "intro",
          "Overlapping subproblems, memoization versus tabulation, and the steps from brute force to DP.",
          ["recursion"]),
    _page("linear-dp", "Linear DP", "dp-1d", "core",
          "One-dimensional recurrences: climbing stairs, house robber, decode ways and maximum product subarray.",
          ["dp-fundamentals"]),
    _page("knapsack-dp", "Knapsack DP", "dp-1d", "core",
          "0/1 and unbounded knapsack: coin change, partition equal subset sum and word break.",
          ["dp-fundamentals"]),
    _page("longest-increasing-subsequence", "Longest increasing subsequence", "dp-1d", "advanced",
          "The quadratic DP and the patience-sorting binary search that makes it n log n.",
          ["linear-dp", "binary-search"]),
    _page("palindrome-dp", "Palindromes", "dp-1d", "core",
          "Expanding around centers and DP over substrings for palindromic substring questions.",
          ["dp-fundamentals", "two-pointers"]),
    _page("grid-dp", "Grid DP", "dp-2d", "core",
          "Counting and optimizing paths through a grid, and longest increasing path with memoized DFS.",
          ["dp-fundamentals", "grid-graphs"]),
    _page("string-dp", "Two-string DP", "dp-2d", "advanced",
          "Longest common subsequence, edit distance, interleaving and distinct subsequences.",
          ["dp-fundamentals"]),
    _page("interval-dp", "Interval DP", "dp-2d", "advanced",
          "DP over ranges of an array, as in burst balloons.",
          ["string-dp"]),
    _page("state-machine-dp", "State machine DP", "dp-2d", "advanced",
          "Modelling holding, selling and cooldown as states: the stock problems and target sum.",
          ["linear-dp"]),
    _page("greedy", "Greedy algorithms", "greedy", "core",
          "Exchange arguments and when a local choice is safe: jump game, gas station and hand of straights.",
          ["complexity-analysis"]),
    _page("kadanes-algorithm", "Kadane's algorithm", "greedy", "core",
          "Maximum subarray in one pass, and its circular variant.",
          ["greedy", "prefix-sums"]),
    _page("interval-merging", "Merging intervals", "intervals", "core",
          "Sorting by start to merge, insert and remove overlapping intervals.",
          ["python-toolkit"]),
    _page("sweep-line", "Sweep line", "intervals", "advanced",
          "Turning intervals into start and end events to count overlaps, as in meeting rooms.",
          ["interval-merging", "heaps"]),
    _page("matrix-manipulation", "Matrix manipulation", "math-geometry", "core",
          "Rotating, transposing and spiraling a matrix in place, and setting zeroes with markers.",
          ["in-place-array-tricks"]),
    _page("number-math", "Number math", "math-geometry", "core",
          "Digit manipulation, overflow, fast exponentiation and multiplying big numbers as strings.",
          ["complexity-analysis"]),
    _page("bit-manipulation", "Bit manipulation", "bit-manipulation", "core",
          "XOR to cancel pairs, masks to test and clear bits, counting bits and adding without plus.",
          ["number-math"]),
    _page("interview-approach", "Working an interview problem", "foundations", "core",
          "Clarify, find the brute force, spot the pattern from the signals, optimize, code, test: the loop every page feeds into.",
          ["complexity-analysis"]),
    _page("segment-trees", "Segment trees", "beyond", "advanced",
          "Range queries with point updates in logarithmic time.",
          ["recursion", "prefix-sums"]),
    _page("fenwick-trees", "Fenwick trees", "beyond", "advanced",
          "Binary indexed trees for prefix sums under updates.",
          ["prefix-sums", "bit-manipulation"]),
    _page("string-matching", "String matching", "beyond", "advanced",
          "KMP's failure function and Rabin-Karp rolling hashes for finding a pattern in linear time.",
          ["hash-maps-and-sets"]),
    _page("bitmask-dp", "Bitmask DP", "beyond", "advanced",
          "DP over subsets encoded as bits, for assignment and travelling-salesman-style problems.",
          ["dp-fundamentals", "bit-manipulation"]),
]

READY = {"complexity-analysis", "python-toolkit", "recursion", "hash-maps-and-sets", "counting-and-bucketing", "prefix-sums", "in-place-array-tricks", "two-pointers", "fixed-size-window", "variable-size-window", "stack", "monotonic-stack", "binary-search", "binary-search-on-answer", "linked-list-basics", "fast-slow-pointers", "linked-list-design", "tree-dfs", "tree-bfs", "binary-search-trees", "tree-construction", "tries", "heaps", "top-k-elements", "k-way-merge", "two-heaps", "quickselect", "subsets-and-permutations", "constraint-backtracking", "graph-traversal", "grid-graphs", "topological-sort", "union-find", "dijkstra", "bellman-ford", "minimum-spanning-trees", "eulerian-paths", "dp-fundamentals", "linear-dp", "knapsack-dp", "palindrome-dp", "longest-increasing-subsequence", "grid-dp", "string-dp", "interval-dp", "state-machine-dp", "greedy", "kadanes-algorithm", "interval-merging", "sweep-line", "matrix-manipulation", "number-math", "bit-manipulation", "interview-approach", "segment-trees", "fenwick-trees", "string-matching", "bitmask-dp"}

for _entry in PAGES:
    _entry["ready"] = _entry["slug"] in READY

LEARNING_PATH = [
    {"title": "Foundations", "slugs": ["complexity-analysis", "python-toolkit", "recursion"]},
    {"title": "Arrays and pointers", "slugs": ["hash-maps-and-sets", "prefix-sums", "two-pointers", "variable-size-window"]},
    {"title": "Linear structures", "slugs": ["stack", "binary-search", "linked-list-basics"]},
    {"title": "Trees and heaps", "slugs": ["tree-dfs", "tree-bfs", "binary-search-trees", "heaps"]},
    {"title": "Search", "slugs": ["subsets-and-permutations", "graph-traversal", "topological-sort"]},
    {"title": "Dynamic programming", "slugs": ["dp-fundamentals", "linear-dp", "knapsack-dp", "string-dp"]},
    {"title": "Interview ready", "slugs": ["greedy", "interval-merging", "interview-approach"]},
]

PROBLEMS = [
    {
        "number": 1,
        "title": "Two Sum",
        "slug": "two-sum",
        "difficulty": "Easy",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "hash-maps-and-sets",
        "patterns": [],
        "insight": "Store each value's index as you go, so every new number only has to ask whether its complement has already been seen.",
    },
    {
        "number": 2,
        "title": "Add Two Numbers",
        "slug": "add-two-numbers",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "linked-list-basics",
        "patterns": ["number-math"],
        "insight": "Walk both lists together like grade-school addition, carrying into the next node and appending a final node if a carry is left.",
    },
    {
        "number": 3,
        "title": "Longest Substring Without Repeating Characters",
        "slug": "longest-substring-without-repeating-characters",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "variable-size-window",
        "patterns": ["hash-maps-and-sets"],
        "insight": "Keep a window with no repeated characters, jumping its left edge past the previous copy of whatever character just arrived.",
    },
    {
        "number": 4,
        "title": "Median of Two Sorted Arrays",
        "slug": "median-of-two-sorted-arrays",
        "difficulty": "Hard",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "binary-search-on-answer",
        "patterns": ["binary-search"],
        "insight": "Binary search on how many elements to take from the shorter array so the two left halves together hold exactly the smaller half of all values.",
    },
    {
        "number": 5,
        "title": "Longest Palindromic Substring",
        "slug": "longest-palindromic-substring",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "palindrome-dp",
        "patterns": ["two-pointers"],
        "insight": "Every palindrome has a center, so expanding outward from each of the 2n-1 centers finds the longest one in quadratic time with constant space.",
    },
    {
        "number": 7,
        "title": "Reverse Integer",
        "slug": "reverse-integer",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "number-math",
        "patterns": [],
        "insight": "Peel digits off with modulo and division, and check against the 32-bit bounds before each multiply-by-ten rather than after.",
    },
    {
        "number": 8,
        "title": "String to Integer (atoi)",
        "slug": "string-to-integer-atoi",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "number-math",
        "patterns": [],
        "insight": "Treat parsing as a tiny state machine: skip spaces, read one sign, consume digits, and clamp the moment the value would leave the 32-bit range.",
    },
    {
        "number": 9,
        "title": "Palindrome Number",
        "slug": "palindrome-number",
        "difficulty": "Easy",
        "lists": ["grind-169"],
        "home": "number-math",
        "patterns": [],
        "insight": "Reverse only the lower half of the digits and compare it with the upper half, which avoids overflow and string conversion.",
    },
    {
        "number": 10,
        "title": "Regular Expression Matching",
        "slug": "regular-expression-matching",
        "difficulty": "Hard",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "string-dp",
        "patterns": ["dp-fundamentals"],
        "insight": "Let a cell mean whether a prefix of the text matches a prefix of the pattern, and treat a star as either zero copies or one more copy of the previous token.",
    },
    {
        "number": 11,
        "title": "Container With Most Water",
        "slug": "container-with-most-water",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "two-pointers",
        "patterns": ["greedy"],
        "insight": "Start with the widest container and always move the shorter wall inward, since keeping it can never produce a larger area.",
    },
    {
        "number": 13,
        "title": "Roman to Integer",
        "slug": "roman-to-integer",
        "difficulty": "Easy",
        "lists": ["grind-169", "neetcode-250"],
        "home": "number-math",
        "patterns": ["hash-maps-and-sets"],
        "insight": "Scan symbol values left to right and subtract any value that is smaller than the one after it.",
    },
    {
        "number": 14,
        "title": "Longest Common Prefix",
        "slug": "longest-common-prefix",
        "difficulty": "Easy",
        "lists": ["grind-169", "neetcode-250"],
        "home": "python-toolkit",
        "patterns": [],
        "insight": "Compare the strings column by column and stop at the first position where any string ends or disagrees.",
    },
    {
        "number": 15,
        "title": "3Sum",
        "slug": "3sum",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "two-pointers",
        "patterns": [],
        "insight": "Sort, fix the smallest element, and run a converging pair search on the rest, skipping equal neighbours to avoid duplicate triples.",
    },
    {
        "number": 16,
        "title": "3Sum Closest",
        "slug": "3sum-closest",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "two-pointers",
        "patterns": [],
        "insight": "After sorting, fix one element and converge a pair on the rest, keeping whichever sum has landed closest to the target.",
    },
    {
        "number": 17,
        "title": "Letter Combinations of a Phone Number",
        "slug": "letter-combinations-of-a-phone-number",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "subsets-and-permutations",
        "patterns": [],
        "insight": "Each digit offers a few letters, so a depth-first choice of one letter per digit enumerates exactly the cartesian product.",
    },
    {
        "number": 18,
        "title": "4Sum",
        "slug": "4sum",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "two-pointers",
        "patterns": [],
        "insight": "Fix two outer elements in nested loops over the sorted array, then let a converging pair finish the sum, skipping duplicates at every level.",
    },
    {
        "number": 19,
        "title": "Remove Nth Node From End of List",
        "slug": "remove-nth-node-from-end-of-list",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "linked-list-basics",
        "patterns": ["fast-slow-pointers"],
        "insight": "Advance a lead pointer n steps first, then move both until the lead falls off, leaving the trailer just before the node to cut; a dummy head covers removing the first node.",
    },
    {
        "number": 20,
        "title": "Valid Parentheses",
        "slug": "valid-parentheses",
        "difficulty": "Easy",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "stack",
        "patterns": [],
        "insight": "Push every opener and require each closer to match the top of the stack, so the string is valid exactly when the stack ends empty.",
    },
    {
        "number": 21,
        "title": "Merge Two Sorted Lists",
        "slug": "merge-two-sorted-lists",
        "difficulty": "Easy",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "linked-list-basics",
        "patterns": [],
        "insight": "Splice from whichever head is smaller onto a dummy tail, then attach the leftover list in one step.",
    },
    {
        "number": 22,
        "title": "Generate Parentheses",
        "slug": "generate-parentheses",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "subsets-and-permutations",
        "patterns": ["stack"],
        "insight": "Build strings one character at a time, adding an opener while any remain and a closer only while it would still be balanced.",
    },
    {
        "number": 23,
        "title": "Merge k Sorted Lists",
        "slug": "merge-k-sorted-lists",
        "difficulty": "Hard",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "k-way-merge",
        "patterns": ["linked-list-basics", "heaps"],
        "insight": "Keep the current head of every list in a min-heap and repeatedly pop the smallest, pushing that node's successor.",
    },
    {
        "number": 24,
        "title": "Swap Nodes in Pairs",
        "slug": "swap-nodes-in-pairs",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "linked-list-basics",
        "patterns": ["recursion"],
        "insight": "Rewire nodes two at a time behind a dummy head, saving the next pair before you break the links.",
    },
    {
        "number": 25,
        "title": "Reverse Nodes in k-Group",
        "slug": "reverse-nodes-in-k-group",
        "difficulty": "Hard",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "linked-list-basics",
        "patterns": [],
        "insight": "Check that k nodes remain, reverse exactly that block, and stitch its new head and tail back between the previous and next groups.",
    },
    {
        "number": 26,
        "title": "Remove Duplicates from Sorted Array",
        "slug": "remove-duplicates-from-sorted-array",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "two-pointers",
        "patterns": ["in-place-array-tricks"],
        "insight": "A slow writer pointer keeps the unique prefix while a fast reader skips anything equal to the last value written.",
    },
    {
        "number": 27,
        "title": "Remove Element",
        "slug": "remove-element",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "in-place-array-tricks",
        "patterns": ["two-pointers"],
        "insight": "Copy every element that is not the target forward over a write index; the index at the end is the new length.",
    },
    {
        "number": 31,
        "title": "Next Permutation",
        "slug": "next-permutation",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "in-place-array-tricks",
        "patterns": ["two-pointers"],
        "insight": "Find the rightmost ascent, swap its left value with the smallest larger value to its right, then reverse the descending suffix.",
    },
    {
        "number": 32,
        "title": "Longest Valid Parentheses",
        "slug": "longest-valid-parentheses",
        "difficulty": "Hard",
        "lists": ["grind-169"],
        "home": "stack",
        "patterns": ["string-dp"],
        "insight": "Keep a stack of indices with the index just before the current valid run at the bottom, so each match measures its length from there.",
    },
    {
        "number": 33,
        "title": "Search in Rotated Sorted Array",
        "slug": "search-in-rotated-sorted-array",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "binary-search",
        "patterns": [],
        "insight": "At every midpoint one half is sorted, so check whether the target lies inside that sorted half and discard the other.",
    },
    {
        "number": 35,
        "title": "Search Insert Position",
        "slug": "search-insert-position",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "binary-search",
        "patterns": [],
        "insight": "The answer is the first index whose value is at least the target, which is exactly where a lower-bound search stops.",
    },
    {
        "number": 36,
        "title": "Valid Sudoku",
        "slug": "valid-sudoku",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "hash-maps-and-sets",
        "patterns": [],
        "insight": "One pass records each digit in a set for its row, its column and its box, whose index is row//3 and col//3.",
    },
    {
        "number": 37,
        "title": "Sudoku Solver",
        "slug": "sudoku-solver",
        "difficulty": "Hard",
        "lists": ["grind-169"],
        "home": "constraint-backtracking",
        "patterns": ["hash-maps-and-sets"],
        "insight": "Fill empty cells one at a time with digits allowed by the row, column and box sets, and undo the moment a cell has no legal digit.",
    },
    {
        "number": 39,
        "title": "Combination Sum",
        "slug": "combination-sum",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "constraint-backtracking",
        "patterns": ["subsets-and-permutations"],
        "insight": "Let each branch reuse the current candidate or move past it, and prune once the running sum passes the target.",
    },
    {
        "number": 40,
        "title": "Combination Sum II",
        "slug": "combination-sum-ii",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "constraint-backtracking",
        "patterns": ["subsets-and-permutations"],
        "insight": "Sort first, use each number at most once, and skip equal values at the same depth so identical combinations never repeat.",
    },
    {
        "number": 41,
        "title": "First Missing Positive",
        "slug": "first-missing-positive",
        "difficulty": "Hard",
        "lists": ["grind-169", "neetcode-250"],
        "home": "in-place-array-tricks",
        "patterns": [],
        "insight": "The answer lies in 1..n+1, so place each value v at index v-1 by swapping and then find the first index holding the wrong value.",
    },
    {
        "number": 42,
        "title": "Trapping Rain Water",
        "slug": "trapping-rain-water",
        "difficulty": "Hard",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "two-pointers",
        "patterns": ["monotonic-stack", "prefix-sums"],
        "insight": "Water above a bar is set by the smaller of the tallest walls on its left and right, so move inward from whichever side's tallest wall is lower.",
    },
    {
        "number": 43,
        "title": "Multiply Strings",
        "slug": "multiply-strings",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "number-math",
        "patterns": [],
        "insight": "Digit i of one number times digit j of the other contributes to position i+j+1 of the product, so accumulate and carry in an array.",
    },
    {
        "number": 45,
        "title": "Jump Game II",
        "slug": "jump-game-ii",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "greedy",
        "patterns": ["tree-bfs"],
        "insight": "Treat the indices reachable with each number of jumps as a BFS level, and each level's farthest reach becomes the next boundary.",
    },
    {
        "number": 46,
        "title": "Permutations",
        "slug": "permutations",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "subsets-and-permutations",
        "patterns": [],
        "insight": "Grow a permutation one position at a time, choosing only from values not yet used on the current path.",
    },
    {
        "number": 47,
        "title": "Permutations II",
        "slug": "permutations-ii",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "subsets-and-permutations",
        "patterns": [],
        "insight": "Sort, then at each position skip a value equal to its unused left neighbour, so duplicate permutations are never started.",
    },
    {
        "number": 48,
        "title": "Rotate Image",
        "slug": "rotate-image",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "matrix-manipulation",
        "patterns": [],
        "insight": "A clockwise turn is a transpose followed by reversing each row, and both steps can be done in place.",
    },
    {
        "number": 49,
        "title": "Group Anagrams",
        "slug": "group-anagrams",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "counting-and-bucketing",
        "patterns": ["hash-maps-and-sets"],
        "insight": "Give every word a canonical key, either its sorted letters or its 26 letter counts, and group words by that key.",
    },
    {
        "number": 50,
        "title": "Pow(x, n)",
        "slug": "powx-n",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "number-math",
        "patterns": ["recursion"],
        "insight": "Square the base and halve the exponent at each step, handling a negative exponent by inverting the base first.",
    },
    {
        "number": 51,
        "title": "N-Queens",
        "slug": "n-queens",
        "difficulty": "Hard",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "constraint-backtracking",
        "patterns": [],
        "insight": "Place one queen per row and track occupied columns and both diagonals in sets, so every placement check is constant time.",
    },
    {
        "number": 52,
        "title": "N-Queens II",
        "slug": "n-queens-ii",
        "difficulty": "Hard",
        "lists": ["neetcode-250"],
        "home": "constraint-backtracking",
        "patterns": [],
        "insight": "Run the row-by-row queen placement but only count complete boards, using column and diagonal sets to prune.",
    },
    {
        "number": 53,
        "title": "Maximum Subarray",
        "slug": "maximum-subarray",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "kadanes-algorithm",
        "patterns": ["linear-dp"],
        "insight": "The best subarray ending here either extends the best one ending at the previous index or starts fresh, whichever is larger.",
    },
    {
        "number": 54,
        "title": "Spiral Matrix",
        "slug": "spiral-matrix",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "matrix-manipulation",
        "patterns": [],
        "insight": "Keep four boundaries and peel the matrix one ring at a time, shrinking a boundary after each side is walked.",
    },
    {
        "number": 55,
        "title": "Jump Game",
        "slug": "jump-game",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "greedy",
        "patterns": ["linear-dp"],
        "insight": "Track the farthest index reachable so far; you get stuck only if you arrive at an index beyond that reach.",
    },
    {
        "number": 56,
        "title": "Merge Intervals",
        "slug": "merge-intervals",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "interval-merging",
        "patterns": [],
        "insight": "Sort by start, then each interval either overlaps the last merged one and extends it or begins a new block.",
    },
    {
        "number": 57,
        "title": "Insert Interval",
        "slug": "insert-interval",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "interval-merging",
        "patterns": [],
        "insight": "Copy intervals that end before the new one, absorb every interval that overlaps it, then copy the rest.",
    },
    {
        "number": 61,
        "title": "Rotate List",
        "slug": "rotate-list",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "linked-list-basics",
        "patterns": ["fast-slow-pointers"],
        "insight": "Find the length, connect the tail to the head to make a ring, and cut it at length minus k mod length.",
    },
    {
        "number": 62,
        "title": "Unique Paths",
        "slug": "unique-paths",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "grid-dp",
        "patterns": ["number-math"],
        "insight": "The paths into a cell are the paths into the cell above plus the cell to its left, and one row of memory is enough.",
    },
    {
        "number": 63,
        "title": "Unique Paths II",
        "slug": "unique-paths-ii",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "grid-dp",
        "patterns": [],
        "insight": "Use the same path-count recurrence, but any obstacle cell contributes zero paths.",
    },
    {
        "number": 64,
        "title": "Minimum Path Sum",
        "slug": "minimum-path-sum",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "grid-dp",
        "patterns": [],
        "insight": "Each cell's cheapest cost is its own value plus the cheaper of the cell above and the cell to the left.",
    },
    {
        "number": 66,
        "title": "Plus One",
        "slug": "plus-one",
        "difficulty": "Easy",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "number-math",
        "patterns": [],
        "insight": "Add one from the last digit and carry left; only an all-nines number grows by a new leading digit.",
    },
    {
        "number": 67,
        "title": "Add Binary",
        "slug": "add-binary",
        "difficulty": "Easy",
        "lists": ["grind-169", "neetcode-250"],
        "home": "bit-manipulation",
        "patterns": ["number-math"],
        "insight": "Add the strings from right to left with a carry, the same column-by-column addition as with decimal digits but in base two.",
    },
    {
        "number": 69,
        "title": "Sqrt(x)",
        "slug": "sqrtx",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "binary-search-on-answer",
        "patterns": ["binary-search"],
        "insight": "Search for the largest integer whose square does not exceed x, a monotone yes-then-no predicate.",
    },
    {
        "number": 70,
        "title": "Climbing Stairs",
        "slug": "climbing-stairs",
        "difficulty": "Easy",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "linear-dp",
        "patterns": ["dp-fundamentals"],
        "insight": "The ways to reach step n are the ways to reach n-1 plus n-2, the Fibonacci recurrence with two variables.",
    },
    {
        "number": 71,
        "title": "Simplify Path",
        "slug": "simplify-path",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "stack",
        "patterns": [],
        "insight": "Split on slashes and treat directory names as pushes and '..' as a pop, ignoring empty pieces and '.'.",
    },
    {
        "number": 72,
        "title": "Edit Distance",
        "slug": "edit-distance",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "string-dp",
        "patterns": ["dp-fundamentals"],
        "insight": "A cell holds the cost to turn one prefix into another, and its three neighbours correspond to an insert, a delete and a replace.",
    },
    {
        "number": 73,
        "title": "Set Matrix Zeroes",
        "slug": "set-matrix-zeroes",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "matrix-manipulation",
        "patterns": [],
        "insight": "Use the first row and column as marker storage, remembering separately whether they themselves must be zeroed.",
    },
    {
        "number": 74,
        "title": "Search a 2D Matrix",
        "slug": "search-a-2d-matrix",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "binary-search",
        "patterns": [],
        "insight": "Treat the matrix as one sorted array of rows times columns and map each midpoint back to a row and column.",
    },
    {
        "number": 75,
        "title": "Sort Colors",
        "slug": "sort-colors",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-250"],
        "home": "two-pointers",
        "patterns": ["counting-and-bucketing"],
        "insight": "Partition into three zones with low, mid and high pointers, swapping 0s down and 2s up while mid scans.",
    },
    {
        "number": 76,
        "title": "Minimum Window Substring",
        "slug": "minimum-window-substring",
        "difficulty": "Hard",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "variable-size-window",
        "patterns": ["counting-and-bucketing"],
        "insight": "Grow the right edge until the window covers every needed count, then shrink from the left while it still does, recording the smallest.",
    },
    {
        "number": 77,
        "title": "Combinations",
        "slug": "combinations",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "subsets-and-permutations",
        "patterns": [],
        "insight": "Choose numbers in increasing order and stop a branch early when too few numbers remain to reach size k.",
    },
    {
        "number": 78,
        "title": "Subsets",
        "slug": "subsets",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "subsets-and-permutations",
        "patterns": ["bit-manipulation"],
        "insight": "Each element is either in or out, so a binary decision tree of depth n, or the bitmasks 0..2^n-1, lists every subset.",
    },
    {
        "number": 79,
        "title": "Word Search",
        "slug": "word-search",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "constraint-backtracking",
        "patterns": ["grid-graphs"],
        "insight": "Depth-first search from each cell, marking cells on the current path so the word never reuses one, and unmark on return.",
    },
    {
        "number": 81,
        "title": "Search in Rotated Sorted Array II",
        "slug": "search-in-rotated-sorted-array-ii",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "binary-search",
        "patterns": [],
        "insight": "Search like the rotated case, but when the low, middle and high values are equal you cannot tell which half is sorted, so shrink both ends by one.",
    },
    {
        "number": 84,
        "title": "Largest Rectangle in Histogram",
        "slug": "largest-rectangle-in-histogram",
        "difficulty": "Hard",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "monotonic-stack",
        "patterns": [],
        "insight": "Keep bar indices with increasing heights; when a shorter bar arrives, each popped bar's widest rectangle ends right there.",
    },
    {
        "number": 88,
        "title": "Merge Sorted Array",
        "slug": "merge-sorted-array",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "two-pointers",
        "patterns": [],
        "insight": "Fill the first array from the back, taking the larger tail each time, so nothing is overwritten before it is read.",
    },
    {
        "number": 90,
        "title": "Subsets II",
        "slug": "subsets-ii",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "subsets-and-permutations",
        "patterns": [],
        "insight": "Sort, then skip an element equal to the one before it at the same depth, so each distinct subset is built once.",
    },
    {
        "number": 91,
        "title": "Decode Ways",
        "slug": "decode-ways",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "linear-dp",
        "patterns": ["dp-fundamentals"],
        "insight": "The decodings of a prefix come from the prefix one shorter if the last digit is valid and two shorter if the last two digits are.",
    },
    {
        "number": 92,
        "title": "Reverse Linked List II",
        "slug": "reverse-linked-list-ii",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "linked-list-basics",
        "patterns": [],
        "insight": "Stop just before position left, then move each following node to the front of the sublist until position right is reached.",
    },
    {
        "number": 94,
        "title": "Binary Tree Inorder Traversal",
        "slug": "binary-tree-inorder-traversal",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "tree-dfs",
        "patterns": ["stack"],
        "insight": "Go left as far as possible pushing nodes, then pop, visit and turn right; this explicit stack mirrors the recursion.",
    },
    {
        "number": 97,
        "title": "Interleaving String",
        "slug": "interleaving-string",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "string-dp",
        "patterns": [],
        "insight": "A cell says whether the first i and j characters can form the first i+j of the target, coming from above or from the left.",
    },
    {
        "number": 98,
        "title": "Validate Binary Search Tree",
        "slug": "validate-binary-search-tree",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "binary-search-trees",
        "patterns": ["tree-dfs"],
        "insight": "Pass down the open interval each node must fall inside, tightening the upper bound going left and the lower bound going right.",
    },
    {
        "number": 100,
        "title": "Same Tree",
        "slug": "same-tree",
        "difficulty": "Easy",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "tree-dfs",
        "patterns": [],
        "insight": "Two trees match when their roots match and both pairs of subtrees match recursively, with two empty nodes counting as equal.",
    },
    {
        "number": 101,
        "title": "Symmetric Tree",
        "slug": "symmetric-tree",
        "difficulty": "Easy",
        "lists": ["grind-169"],
        "home": "tree-dfs",
        "patterns": ["tree-bfs"],
        "insight": "Compare the tree with its own mirror image: left's left against right's right, and left's right against right's left.",
    },
    {
        "number": 102,
        "title": "Binary Tree Level Order Traversal",
        "slug": "binary-tree-level-order-traversal",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "tree-bfs",
        "patterns": [],
        "insight": "Process the queue one level at a time by first reading its current length, which is exactly the width of that level.",
    },
    {
        "number": 103,
        "title": "Binary Tree Zigzag Level Order Traversal",
        "slug": "binary-tree-zigzag-level-order-traversal",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "tree-bfs",
        "patterns": [],
        "insight": "Do an ordinary level-order traversal and reverse every other level before recording it.",
    },
    {
        "number": 104,
        "title": "Maximum Depth of Binary Tree",
        "slug": "maximum-depth-of-binary-tree",
        "difficulty": "Easy",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "tree-dfs",
        "patterns": ["recursion"],
        "insight": "A tree's depth is one more than the deeper of its two subtrees, with an empty tree having depth zero.",
    },
    {
        "number": 105,
        "title": "Construct Binary Tree from Preorder and Inorder Traversal",
        "slug": "construct-binary-tree-from-preorder-and-inorder-traversal",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "tree-construction",
        "patterns": ["hash-maps-and-sets"],
        "insight": "The first preorder value is the root, and its position in the inorder list splits everything else into the left and right subtrees.",
    },
    {
        "number": 108,
        "title": "Convert Sorted Array to Binary Search Tree",
        "slug": "convert-sorted-array-to-binary-search-tree",
        "difficulty": "Easy",
        "lists": ["grind-169"],
        "home": "tree-construction",
        "patterns": ["binary-search-trees"],
        "insight": "Make the middle element the root and build each half recursively, so the two sides never differ in height by more than one.",
    },
    {
        "number": 110,
        "title": "Balanced Binary Tree",
        "slug": "balanced-binary-tree",
        "difficulty": "Easy",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "tree-dfs",
        "patterns": [],
        "insight": "Return each subtree's height upward, with a sentinel for unbalanced, so the whole check is one postorder pass.",
    },
    {
        "number": 113,
        "title": "Path Sum II",
        "slug": "path-sum-ii",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "tree-dfs",
        "patterns": ["subsets-and-permutations"],
        "insight": "Carry the remaining sum and the current path downward, record the path at a leaf that hits zero, and pop on the way back.",
    },
    {
        "number": 115,
        "title": "Distinct Subsequences",
        "slug": "distinct-subsequences",
        "difficulty": "Hard",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "string-dp",
        "patterns": [],
        "insight": "Count the ways a prefix of the target appears in a prefix of the source: a match may be used or skipped, a mismatch can only be skipped.",
    },
    {
        "number": 121,
        "title": "Best Time to Buy and Sell Stock",
        "slug": "best-time-to-buy-and-sell-stock",
        "difficulty": "Easy",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "kadanes-algorithm",
        "patterns": ["greedy"],
        "insight": "Track the lowest price seen so far, and each day's best profit is today's price minus that minimum.",
    },
    {
        "number": 122,
        "title": "Best Time to Buy and Sell Stock II",
        "slug": "best-time-to-buy-and-sell-stock-ii",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "greedy",
        "patterns": ["state-machine-dp"],
        "insight": "With unlimited transactions, collecting every day-over-day increase is exactly the maximum profit.",
    },
    {
        "number": 124,
        "title": "Binary Tree Maximum Path Sum",
        "slug": "binary-tree-maximum-path-sum",
        "difficulty": "Hard",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "tree-dfs",
        "patterns": ["kadanes-algorithm"],
        "insight": "Each node returns the best downward path it can extend upward, while the answer also considers bending through the node with both children.",
    },
    {
        "number": 125,
        "title": "Valid Palindrome",
        "slug": "valid-palindrome",
        "difficulty": "Easy",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "two-pointers",
        "patterns": [],
        "insight": "Move two pointers inward, skipping non-alphanumeric characters, and compare lowercase letters until they meet.",
    },
    {
        "number": 127,
        "title": "Word Ladder",
        "slug": "word-ladder",
        "difficulty": "Hard",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "graph-traversal",
        "patterns": ["hash-maps-and-sets"],
        "insight": "Words are nodes joined when they differ by one letter, so the shortest transformation is a BFS, with wildcard patterns finding neighbours quickly.",
    },
    {
        "number": 128,
        "title": "Longest Consecutive Sequence",
        "slug": "longest-consecutive-sequence",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "hash-maps-and-sets",
        "patterns": [],
        "insight": "Put every number in a set and only start counting at numbers with no predecessor, so each run is walked once.",
    },
    {
        "number": 130,
        "title": "Surrounded Regions",
        "slug": "surrounded-regions",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "grid-graphs",
        "patterns": [],
        "insight": "Any region touching the border survives, so flood from the border first and then capture every O that flood never reached.",
    },
    {
        "number": 131,
        "title": "Palindrome Partitioning",
        "slug": "palindrome-partitioning",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "constraint-backtracking",
        "patterns": ["palindrome-dp"],
        "insight": "Cut off a palindromic prefix and recurse on the rest; precomputing which substrings are palindromes makes each check constant time.",
    },
    {
        "number": 133,
        "title": "Clone Graph",
        "slug": "clone-graph",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "graph-traversal",
        "patterns": ["hash-maps-and-sets"],
        "insight": "Map each original node to its copy during the traversal, so cycles reuse copies instead of looping forever.",
    },
    {
        "number": 134,
        "title": "Gas Station",
        "slug": "gas-station",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "greedy",
        "patterns": [],
        "insight": "If the total gas covers the total cost an answer exists, and it is the station just after the point where the running tank last went negative.",
    },
    {
        "number": 135,
        "title": "Candy",
        "slug": "candy",
        "difficulty": "Hard",
        "lists": ["neetcode-250"],
        "home": "greedy",
        "patterns": [],
        "insight": "One left-to-right pass satisfies left neighbours and one right-to-left pass satisfies right neighbours, so take the larger requirement at each child.",
    },
    {
        "number": 136,
        "title": "Single Number",
        "slug": "single-number",
        "difficulty": "Easy",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "bit-manipulation",
        "patterns": [],
        "insight": "XOR every number together: equal pairs cancel to zero, leaving the one that appears once.",
    },
    {
        "number": 138,
        "title": "Copy List with Random Pointer",
        "slug": "copy-list-with-random-pointer",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "linked-list-design",
        "patterns": ["hash-maps-and-sets"],
        "insight": "Map each original node to its copy in one pass, then wire the copies' next and random pointers through the map in a second.",
    },
    {
        "number": 139,
        "title": "Word Break",
        "slug": "word-break",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "knapsack-dp",
        "patterns": ["tries"],
        "insight": "A prefix is breakable if some dictionary word ends it and the part before that word is itself breakable.",
    },
    {
        "number": 140,
        "title": "Word Break II",
        "slug": "word-break-ii",
        "difficulty": "Hard",
        "lists": ["neetcode-250"],
        "home": "constraint-backtracking",
        "patterns": ["knapsack-dp", "tries"],
        "insight": "Recurse on every dictionary word that starts the remaining string and memoize the sentence lists for each suffix.",
    },
    {
        "number": 141,
        "title": "Linked List Cycle",
        "slug": "linked-list-cycle",
        "difficulty": "Easy",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "fast-slow-pointers",
        "patterns": [],
        "insight": "A pointer moving two steps per turn eventually laps a pointer moving one if and only if the list has a cycle.",
    },
    {
        "number": 143,
        "title": "Reorder List",
        "slug": "reorder-list",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "fast-slow-pointers",
        "patterns": ["linked-list-basics"],
        "insight": "Find the middle, reverse the second half, then weave the two halves together one node at a time.",
    },
    {
        "number": 144,
        "title": "Binary Tree Preorder Traversal",
        "slug": "binary-tree-preorder-traversal",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "tree-dfs",
        "patterns": ["stack"],
        "insight": "Visit a node, then push its right child before its left, so the left subtree comes off the stack first.",
    },
    {
        "number": 145,
        "title": "Binary Tree Postorder Traversal",
        "slug": "binary-tree-postorder-traversal",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "tree-dfs",
        "patterns": ["stack"],
        "insight": "Children must be finished before their parent, which an iterative version handles with a last-visited pointer or a reversed root-right-left order.",
    },
    {
        "number": 146,
        "title": "LRU Cache",
        "slug": "lru-cache",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "linked-list-design",
        "patterns": ["hash-maps-and-sets"],
        "insight": "A hash map finds a node in constant time and a doubly linked list keeps recency order, so both get and put stay O(1).",
    },
    {
        "number": 148,
        "title": "Sort List",
        "slug": "sort-list",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "linked-list-basics",
        "patterns": ["fast-slow-pointers", "recursion"],
        "insight": "Merge sort suits lists: split at the middle with fast and slow pointers, sort each half, and merge them.",
    },
    {
        "number": 150,
        "title": "Evaluate Reverse Polish Notation",
        "slug": "evaluate-reverse-polish-notation",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "stack",
        "patterns": [],
        "insight": "Push numbers, and on an operator pop two operands, apply it in the right order and push the result.",
    },
    {
        "number": 152,
        "title": "Maximum Product Subarray",
        "slug": "maximum-product-subarray",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "linear-dp",
        "patterns": ["kadanes-algorithm"],
        "insight": "Track both the largest and the smallest product ending at each index, since a negative number swaps their roles.",
    },
    {
        "number": 153,
        "title": "Find Minimum in Rotated Sorted Array",
        "slug": "find-minimum-in-rotated-sorted-array",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "binary-search",
        "patterns": [],
        "insight": "Compare the midpoint with the right end: if it is larger the minimum lies to its right, otherwise at or to its left.",
    },
    {
        "number": 155,
        "title": "Min Stack",
        "slug": "min-stack",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "stack",
        "patterns": [],
        "insight": "Store alongside each element the minimum at the moment it was pushed, so popping restores the earlier minimum for free.",
    },
    {
        "number": 167,
        "title": "Two Sum II - Input Array Is Sorted",
        "slug": "two-sum-ii-input-array-is-sorted",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "two-pointers",
        "patterns": [],
        "insight": "With the array sorted, a sum that is too small moves the left pointer right and a sum that is too large moves the right pointer left.",
    },
    {
        "number": 168,
        "title": "Excel Sheet Column Title",
        "slug": "excel-sheet-column-title",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "number-math",
        "patterns": [],
        "insight": "This is base 26 with no zero digit, so subtract one before each modulo and division.",
    },
    {
        "number": 169,
        "title": "Majority Element",
        "slug": "majority-element",
        "difficulty": "Easy",
        "lists": ["grind-169", "neetcode-250"],
        "home": "counting-and-bucketing",
        "patterns": ["hash-maps-and-sets"],
        "insight": "Boyer-Moore voting pairs off different values; a majority element cannot be fully cancelled, so it survives as the candidate.",
    },
    {
        "number": 179,
        "title": "Largest Number",
        "slug": "largest-number",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "greedy",
        "patterns": ["python-toolkit"],
        "insight": "Order the numbers by which concatenation is larger, a then b against b then a, and handle an all-zero result.",
    },
    {
        "number": 189,
        "title": "Rotate Array",
        "slug": "rotate-array",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-250"],
        "home": "in-place-array-tricks",
        "patterns": ["two-pointers"],
        "insight": "Reverse the whole array, then reverse the first k and the remaining n-k elements, which rotates in place.",
    },
    {
        "number": 190,
        "title": "Reverse Bits",
        "slug": "reverse-bits",
        "difficulty": "Easy",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "bit-manipulation",
        "patterns": [],
        "insight": "Shift bits out of the input from the right and into the result from the left, 32 times.",
    },
    {
        "number": 191,
        "title": "Number of 1 Bits",
        "slug": "number-of-1-bits",
        "difficulty": "Easy",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "bit-manipulation",
        "patterns": [],
        "insight": "n & (n-1) clears the lowest set bit, so count how many times that runs before n reaches zero.",
    },
    {
        "number": 198,
        "title": "House Robber",
        "slug": "house-robber",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "linear-dp",
        "patterns": ["dp-fundamentals"],
        "insight": "At each house take the better of skipping it or robbing it plus the best total from two houses back.",
    },
    {
        "number": 199,
        "title": "Binary Tree Right Side View",
        "slug": "binary-tree-right-side-view",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "tree-bfs",
        "patterns": ["tree-dfs"],
        "insight": "The last node of each BFS level is the one visible from the right.",
    },
    {
        "number": 200,
        "title": "Number of Islands",
        "slug": "number-of-islands",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "grid-graphs",
        "patterns": ["union-find"],
        "insight": "Each unvisited land cell starts a new island, and a flood fill from it marks the whole island visited.",
    },
    {
        "number": 201,
        "title": "Bitwise AND of Numbers Range",
        "slug": "bitwise-and-of-numbers-range",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "bit-manipulation",
        "patterns": [],
        "insight": "The AND over a range keeps only the common binary prefix of its two ends, so shift both right until they are equal.",
    },
    {
        "number": 202,
        "title": "Happy Number",
        "slug": "happy-number",
        "difficulty": "Easy",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "fast-slow-pointers",
        "patterns": ["number-math", "hash-maps-and-sets"],
        "insight": "Repeatedly summing squared digits either reaches 1 or enters a cycle, which Floyd's two pointers or a seen-set will detect.",
    },
    {
        "number": 206,
        "title": "Reverse Linked List",
        "slug": "reverse-linked-list",
        "difficulty": "Easy",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "linked-list-basics",
        "patterns": ["recursion"],
        "insight": "Walk the list keeping a previous pointer and point each node back at it, saving the next node before you overwrite the link.",
    },
    {
        "number": 207,
        "title": "Course Schedule",
        "slug": "course-schedule",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "topological-sort",
        "patterns": ["graph-traversal"],
        "insight": "All courses can be taken exactly when the prerequisite graph has no cycle, which Kahn's algorithm checks by trying to remove every node.",
    },
    {
        "number": 208,
        "title": "Implement Trie (Prefix Tree)",
        "slug": "implement-trie-prefix-tree",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "tries",
        "patterns": [],
        "insight": "Each node maps a character to a child and flags whether a word ends there, so lookups cost the length of the word.",
    },
    {
        "number": 209,
        "title": "Minimum Size Subarray Sum",
        "slug": "minimum-size-subarray-sum",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "variable-size-window",
        "patterns": ["prefix-sums"],
        "insight": "With positive numbers, grow the window until its sum reaches the target, then shrink it from the left while it still does.",
    },
    {
        "number": 210,
        "title": "Course Schedule II",
        "slug": "course-schedule-ii",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "topological-sort",
        "patterns": ["graph-traversal"],
        "insight": "Kahn's algorithm's removal order is a valid course order, and returning fewer than n courses means there is a cycle.",
    },
    {
        "number": 211,
        "title": "Design Add and Search Words Data Structure",
        "slug": "design-add-and-search-words-data-structure",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "tries",
        "patterns": ["tree-dfs"],
        "insight": "Store the words in a trie and branch into every child at a dot, so each wildcard search is a depth-first walk.",
    },
    {
        "number": 212,
        "title": "Word Search II",
        "slug": "word-search-ii",
        "difficulty": "Hard",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "tries",
        "patterns": ["constraint-backtracking", "grid-graphs"],
        "insight": "Put every word into one trie and run a single board DFS guided by it, pruning trie branches whose words have all been found.",
    },
    {
        "number": 213,
        "title": "House Robber II",
        "slug": "house-robber-ii",
        "difficulty": "Medium",
        "lists": ["blind-75", "neetcode-150", "neetcode-250"],
        "home": "linear-dp",
        "patterns": [],
        "insight": "The houses form a circle, so run the straight-line robber twice, once without the first house and once without the last.",
    },
    {
        "number": 215,
        "title": "Kth Largest Element in an Array",
        "slug": "kth-largest-element-in-an-array",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "quickselect",
        "patterns": ["top-k-elements", "heaps"],
        "insight": "Either keep a min-heap of the k largest values seen, or partition around a pivot until the pivot lands at index n-k.",
    },
    {
        "number": 217,
        "title": "Contains Duplicate",
        "slug": "contains-duplicate",
        "difficulty": "Easy",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "hash-maps-and-sets",
        "patterns": [],
        "insight": "Add values to a set and stop at the first one already in it.",
    },
    {
        "number": 219,
        "title": "Contains Duplicate II",
        "slug": "contains-duplicate-ii",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "fixed-size-window",
        "patterns": ["hash-maps-and-sets"],
        "insight": "Keep a set of the last k values; a new value already in that set is a near duplicate.",
    },
    {
        "number": 221,
        "title": "Maximal Square",
        "slug": "maximal-square",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "grid-dp",
        "patterns": [],
        "insight": "The largest square ending at a cell is one more than the smallest of the squares ending above, to the left and diagonally.",
    },
    {
        "number": 224,
        "title": "Basic Calculator",
        "slug": "basic-calculator",
        "difficulty": "Hard",
        "lists": ["grind-169"],
        "home": "stack",
        "patterns": ["number-math"],
        "insight": "Track a running result and sign, and on an opening parenthesis push both so the inner expression starts fresh.",
    },
    {
        "number": 225,
        "title": "Implement Stack using Queues",
        "slug": "implement-stack-using-queues",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "stack",
        "patterns": [],
        "insight": "After each push rotate the queue so the newest element sits at the front, making pop and top single dequeues.",
    },
    {
        "number": 226,
        "title": "Invert Binary Tree",
        "slug": "invert-binary-tree",
        "difficulty": "Easy",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "tree-dfs",
        "patterns": ["tree-bfs"],
        "insight": "Swap every node's left and right children, in any traversal order.",
    },
    {
        "number": 227,
        "title": "Basic Calculator II",
        "slug": "basic-calculator-ii",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "stack",
        "patterns": ["number-math"],
        "insight": "Push signed terms, multiplying or dividing straight into the top of the stack, then sum it, so precedence needs no parentheses.",
    },
    {
        "number": 229,
        "title": "Majority Element II",
        "slug": "majority-element-ii",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "counting-and-bucketing",
        "patterns": [],
        "insight": "At most two values can occur more than n/3 times, so run Boyer-Moore voting with two candidates and then verify both.",
    },
    {
        "number": 230,
        "title": "Kth Smallest Element in a BST",
        "slug": "kth-smallest-element-in-a-bst",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "binary-search-trees",
        "patterns": ["tree-dfs"],
        "insight": "An inorder traversal visits a BST in sorted order, so stop at the kth node visited.",
    },
    {
        "number": 232,
        "title": "Implement Queue using Stacks",
        "slug": "implement-queue-using-stacks",
        "difficulty": "Easy",
        "lists": ["grind-169", "neetcode-250"],
        "home": "stack",
        "patterns": [],
        "insight": "Push onto an inbox stack and pop from an outbox stack, refilling it only when empty, which makes every operation amortized O(1).",
    },
    {
        "number": 234,
        "title": "Palindrome Linked List",
        "slug": "palindrome-linked-list",
        "difficulty": "Easy",
        "lists": ["grind-169"],
        "home": "fast-slow-pointers",
        "patterns": ["linked-list-basics"],
        "insight": "Find the middle, reverse the second half and compare it against the first half node by node.",
    },
    {
        "number": 235,
        "title": "Lowest Common Ancestor of a Binary Search Tree",
        "slug": "lowest-common-ancestor-of-a-binary-search-tree",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "binary-search-trees",
        "patterns": [],
        "insight": "Walk down from the root: if both values are smaller go left, if both are larger go right, otherwise this node is where they split.",
    },
    {
        "number": 236,
        "title": "Lowest Common Ancestor of a Binary Tree",
        "slug": "lowest-common-ancestor-of-a-binary-tree",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "tree-dfs",
        "patterns": [],
        "insight": "Each subtree returns p or q if it holds one, and the answer is the first node that gets a hit from both sides, or p or q itself when the other lies below it.",
    },
    {
        "number": 238,
        "title": "Product of Array Except Self",
        "slug": "product-of-array-except-self",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "prefix-sums",
        "patterns": [],
        "insight": "The answer at i is the product of everything to its left times everything to its right, computed in two passes without division.",
    },
    {
        "number": 239,
        "title": "Sliding Window Maximum",
        "slug": "sliding-window-maximum",
        "difficulty": "Hard",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "monotonic-stack",
        "patterns": ["fixed-size-window"],
        "insight": "Keep a deque of indices with decreasing values, dropping indices that leave the window, so the front is always the window maximum.",
    },
    {
        "number": 242,
        "title": "Valid Anagram",
        "slug": "valid-anagram",
        "difficulty": "Easy",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "counting-and-bucketing",
        "patterns": [],
        "insight": "Two strings are anagrams exactly when every letter count matches.",
    },
    {
        "number": 252,
        "title": "Meeting Rooms",
        "slug": "meeting-rooms",
        "difficulty": "Easy",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "interval-merging",
        "patterns": ["sweep-line"],
        "insight": "Sort the meetings by start time; someone is double-booked only if a meeting starts before the previous one ends.",
    },
    {
        "number": 253,
        "title": "Meeting Rooms II",
        "slug": "meeting-rooms-ii",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "sweep-line",
        "patterns": ["heaps"],
        "insight": "Sort the start times and end times separately and sweep them, so the rooms in use rise at each start and fall at each end.",
    },
    {
        "number": 261,
        "title": "Graph Valid Tree",
        "slug": "graph-valid-tree",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "union-find",
        "patterns": ["graph-traversal"],
        "insight": "A graph is a tree when it has exactly n-1 edges and no edge ever joins two nodes that are already connected.",
    },
    {
        "number": 268,
        "title": "Missing Number",
        "slug": "missing-number",
        "difficulty": "Easy",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "bit-manipulation",
        "patterns": ["number-math"],
        "insight": "XOR all indices 0..n with all values, or subtract the array's sum from n(n+1)/2; either way the missing number is what is left.",
    },
    {
        "number": 269,
        "title": "Alien Dictionary",
        "slug": "alien-dictionary",
        "difficulty": "Hard",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "topological-sort",
        "patterns": ["graph-traversal"],
        "insight": "The first differing letter of each adjacent word pair gives an ordering edge, then a topological sort finds the alphabet or a cycle.",
    },
    {
        "number": 271,
        "title": "Encode and Decode Strings",
        "slug": "encode-and-decode-strings",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "in-place-array-tricks",
        "patterns": [],
        "insight": "Prefix each string with its length and a delimiter, so decoding reads lengths and never has to guess where a string ends.",
    },
    {
        "number": 278,
        "title": "First Bad Version",
        "slug": "first-bad-version",
        "difficulty": "Easy",
        "lists": ["grind-169"],
        "home": "binary-search",
        "patterns": [],
        "insight": "Versions are good then bad, so search for the first true of a monotone predicate.",
    },
    {
        "number": 279,
        "title": "Perfect Squares",
        "slug": "perfect-squares",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "knapsack-dp",
        "patterns": ["graph-traversal"],
        "insight": "Treat every perfect square as a coin with unlimited supply and find the fewest coins that reach n.",
    },
    {
        "number": 283,
        "title": "Move Zeroes",
        "slug": "move-zeroes",
        "difficulty": "Easy",
        "lists": ["grind-169"],
        "home": "two-pointers",
        "patterns": ["in-place-array-tricks"],
        "insight": "Move each non-zero element forward to a write pointer, then the slots after it are all zeros.",
    },
    {
        "number": 285,
        "title": "Inorder Successor in BST",
        "slug": "inorder-successor-in-bst",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "binary-search-trees",
        "patterns": [],
        "insight": "Walk down from the root, and every time you go left remember that node, since it is the smallest value seen so far that is larger than the target.",
    },
    {
        "number": 286,
        "title": "Walls And Gates",
        "slug": "walls-and-gates",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "grid-graphs",
        "patterns": [],
        "insight": "Start one BFS from all gates at once, so each room is first reached by its nearest gate.",
    },
    {
        "number": 287,
        "title": "Find the Duplicate Number",
        "slug": "find-the-duplicate-number",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "fast-slow-pointers",
        "patterns": ["binary-search-on-answer"],
        "insight": "Read each value as a pointer to an index; the duplicate is the entrance of the cycle that Floyd's algorithm finds.",
    },
    {
        "number": 295,
        "title": "Find Median from Data Stream",
        "slug": "find-median-from-data-stream",
        "difficulty": "Hard",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "two-heaps",
        "patterns": ["heaps"],
        "insight": "Keep a max-heap of the lower half and a min-heap of the upper half balanced in size, so the median sits on top of them.",
    },
    {
        "number": 297,
        "title": "Serialize and Deserialize Binary Tree",
        "slug": "serialize-and-deserialize-binary-tree",
        "difficulty": "Hard",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "tree-construction",
        "patterns": ["tree-dfs", "tree-bfs"],
        "insight": "Write a preorder traversal with markers for empty children, and read it back in the same order with a shared cursor.",
    },
    {
        "number": 300,
        "title": "Longest Increasing Subsequence",
        "slug": "longest-increasing-subsequence",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "longest-increasing-subsequence",
        "patterns": ["binary-search"],
        "insight": "Keep, for every length, the smallest tail value an increasing subsequence of that length can end with, and binary-search each new value into place.",
    },
    {
        "number": 304,
        "title": "Range Sum Query 2D - Immutable",
        "slug": "range-sum-query-2d-immutable",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "prefix-sums",
        "patterns": ["matrix-manipulation"],
        "insight": "Precompute 2D prefix sums once, then every rectangle's sum is four lookups combined by inclusion and exclusion.",
    },
    {
        "number": 309,
        "title": "Best Time to Buy and Sell Stock with Cooldown",
        "slug": "best-time-to-buy-and-sell-stock-with-cooldown",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "state-machine-dp",
        "patterns": [],
        "insight": "Track three states, holding, just sold and resting, and allow a buy only from the resting state.",
    },
    {
        "number": 310,
        "title": "Minimum Height Trees",
        "slug": "minimum-height-trees",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-250"],
        "home": "topological-sort",
        "patterns": ["graph-traversal"],
        "insight": "Repeatedly trim the current leaves; the one or two nodes left at the end are the centres of the tree.",
    },
    {
        "number": 312,
        "title": "Burst Balloons",
        "slug": "burst-balloons",
        "difficulty": "Hard",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "interval-dp",
        "patterns": [],
        "insight": "Choose which balloon bursts last within a range, since its neighbours are then the fixed range boundaries.",
    },
    {
        "number": 322,
        "title": "Coin Change",
        "slug": "coin-change",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "knapsack-dp",
        "patterns": ["dp-fundamentals"],
        "insight": "The fewest coins for amount a is one plus the fewest coins for a minus some coin, solved for every amount up to the target.",
    },
    {
        "number": 323,
        "title": "Number of Connected Components in an Undirected Graph",
        "slug": "number-of-connected-components-in-an-undirected-graph",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "union-find",
        "patterns": ["graph-traversal"],
        "insight": "Start with n components and subtract one every time a union joins two different sets.",
    },
    {
        "number": 328,
        "title": "Odd Even Linked List",
        "slug": "odd-even-linked-list",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "linked-list-basics",
        "patterns": [],
        "insight": "Build the odd-position chain and the even-position chain by rewiring in place, then attach the even chain after the odd one.",
    },
    {
        "number": 329,
        "title": "Longest Increasing Path in a Matrix",
        "slug": "longest-increasing-path-in-a-matrix",
        "difficulty": "Hard",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "grid-dp",
        "patterns": ["grid-graphs", "topological-sort"],
        "insight": "Memoize the longest increasing path starting at each cell; the strictly increasing rule rules out cycles, so DFS with a cache is safe.",
    },
    {
        "number": 332,
        "title": "Reconstruct Itinerary",
        "slug": "reconstruct-itinerary",
        "difficulty": "Hard",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "eulerian-paths",
        "patterns": ["graph-traversal"],
        "insight": "Visit destinations in lexical order with Hierholzer's algorithm, adding an airport to the route only when it has no tickets left, then reverse the route.",
    },
    {
        "number": 336,
        "title": "Palindrome Pairs",
        "slug": "palindrome-pairs",
        "difficulty": "Hard",
        "lists": ["grind-169"],
        "home": "tries",
        "patterns": ["palindrome-dp", "hash-maps-and-sets"],
        "insight": "For each word, split it every possible way; when one part is a palindrome, look up the reverse of the other part in a map of words.",
    },
    {
        "number": 337,
        "title": "House Robber III",
        "slug": "house-robber-iii",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "tree-dfs",
        "patterns": ["linear-dp"],
        "insight": "Each node returns two values, its best total if robbed and if skipped, and its parent combines them.",
    },
    {
        "number": 338,
        "title": "Counting Bits",
        "slug": "counting-bits",
        "difficulty": "Easy",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "bit-manipulation",
        "patterns": ["linear-dp"],
        "insight": "The bit count of i is the count of i shifted right by one, plus the lowest bit of i.",
    },
    {
        "number": 343,
        "title": "Integer Break",
        "slug": "integer-break",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "linear-dp",
        "patterns": ["number-math"],
        "insight": "The best product for n is the best over first-piece lengths of that piece times the better of the remainder kept whole or broken further.",
    },
    {
        "number": 344,
        "title": "Reverse String",
        "slug": "reverse-string",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "two-pointers",
        "patterns": [],
        "insight": "Swap the two ends and move both pointers inward until they meet.",
    },
    {
        "number": 347,
        "title": "Top K Frequent Elements",
        "slug": "top-k-frequent-elements",
        "difficulty": "Medium",
        "lists": ["blind-75", "neetcode-150", "neetcode-250"],
        "home": "counting-and-bucketing",
        "patterns": ["top-k-elements"],
        "insight": "Count frequencies, then put values into buckets indexed by count and read buckets from highest to lowest until k values are collected.",
    },
    {
        "number": 355,
        "title": "Design Twitter",
        "slug": "design-twitter",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "k-way-merge",
        "patterns": ["linked-list-design", "heaps"],
        "insight": "Each user's tweets are already time-ordered, so a news feed is a k-way merge of the followed users' recent tweets.",
    },
    {
        "number": 362,
        "title": "Design Hit Counter",
        "slug": "design-hit-counter",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "fixed-size-window",
        "patterns": ["linked-list-design"],
        "insight": "Keep timestamps in a queue and pop everything older than 300 seconds before answering.",
    },
    {
        "number": 371,
        "title": "Sum of Two Integers",
        "slug": "sum-of-two-integers",
        "difficulty": "Medium",
        "lists": ["blind-75", "neetcode-150", "neetcode-250"],
        "home": "bit-manipulation",
        "patterns": [],
        "insight": "XOR adds without carrying and AND shifted left gives the carries, so repeat until there are no carries, masking to 32 bits in Python.",
    },
    {
        "number": 374,
        "title": "Guess Number Higher or Lower",
        "slug": "guess-number-higher-or-lower",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "binary-search",
        "patterns": [],
        "insight": "The feedback says which half holds the hidden number, so the range halves after every guess.",
    },
    {
        "number": 377,
        "title": "Combination Sum IV",
        "slug": "combination-sum-iv",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-250"],
        "home": "knapsack-dp",
        "patterns": ["linear-dp"],
        "insight": "Count ordered sequences by looping over the target amount outside and the numbers inside, the reverse of counting unordered combinations.",
    },
    {
        "number": 380,
        "title": "Insert Delete GetRandom O(1)",
        "slug": "insert-delete-getrandom-o1",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "hash-maps-and-sets",
        "patterns": ["python-toolkit"],
        "insight": "Keep values in an array for random picks and a map from value to index, and delete by swapping the value with the last element.",
    },
    {
        "number": 383,
        "title": "Ransom Note",
        "slug": "ransom-note",
        "difficulty": "Easy",
        "lists": ["grind-169"],
        "home": "counting-and-bucketing",
        "patterns": [],
        "insight": "Count the magazine's letters and spend one per note letter, failing as soon as any count would go negative.",
    },
    {
        "number": 394,
        "title": "Decode String",
        "slug": "decode-string",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-250"],
        "home": "stack",
        "patterns": ["recursion"],
        "insight": "On an opening bracket push the current string and repeat count, and on a closing bracket pop them and append the repeated inner string.",
    },
    {
        "number": 399,
        "title": "Evaluate Division",
        "slug": "evaluate-division",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "graph-traversal",
        "patterns": ["union-find"],
        "insight": "Each equation is a weighted edge in both directions, so a query is the product of weights along any path between its two variables.",
    },
    {
        "number": 409,
        "title": "Longest Palindrome",
        "slug": "longest-palindrome",
        "difficulty": "Easy",
        "lists": ["grind-169"],
        "home": "counting-and-bucketing",
        "patterns": [],
        "insight": "Use every even count in full and the largest even part of each odd count, then add one centre character if any count was odd.",
    },
    {
        "number": 410,
        "title": "Split Array Largest Sum",
        "slug": "split-array-largest-sum",
        "difficulty": "Hard",
        "lists": ["neetcode-250"],
        "home": "binary-search-on-answer",
        "patterns": ["greedy"],
        "insight": "Binary search on the largest allowed subarray sum, greedily counting how many pieces each candidate forces.",
    },
    {
        "number": 416,
        "title": "Partition Equal Subset Sum",
        "slug": "partition-equal-subset-sum",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "knapsack-dp",
        "patterns": [],
        "insight": "Ask whether some subset reaches half the total, a 0/1 knapsack where the set of reachable sums grows one number at a time.",
    },
    {
        "number": 417,
        "title": "Pacific Atlantic Water Flow",
        "slug": "pacific-atlantic-water-flow",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "grid-graphs",
        "patterns": [],
        "insight": "Search uphill from each ocean's border cells and return the cells both searches reach.",
    },
    {
        "number": 424,
        "title": "Longest Repeating Character Replacement",
        "slug": "longest-repeating-character-replacement",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "variable-size-window",
        "patterns": ["counting-and-bucketing"],
        "insight": "A window is valid while its length minus its most frequent character's count is at most k, so slide while tracking that count.",
    },
    {
        "number": 427,
        "title": "Construct Quad Tree",
        "slug": "construct-quad-tree",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "recursion",
        "patterns": ["tree-construction"],
        "insight": "If a square is uniform it becomes a leaf; otherwise split it into four quadrants and build each one recursively.",
    },
    {
        "number": 435,
        "title": "Non-overlapping Intervals",
        "slug": "non-overlapping-intervals",
        "difficulty": "Medium",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "greedy",
        "patterns": ["interval-merging"],
        "insight": "Sort by end time and keep each interval that starts at or after the last kept end; the answer is how many intervals were dropped.",
    },
    {
        "number": 437,
        "title": "Path Sum III",
        "slug": "path-sum-iii",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "prefix-sums",
        "patterns": ["tree-dfs", "hash-maps-and-sets"],
        "insight": "Count running sums along the current root-to-node path in a map, and look up how many earlier sums differ from the current one by the target.",
    },
    {
        "number": 438,
        "title": "Find All Anagrams in a String",
        "slug": "find-all-anagrams-in-a-string",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "fixed-size-window",
        "patterns": ["counting-and-bucketing"],
        "insight": "Slide a window as long as the pattern and compare the letter counts inside it with the pattern's counts.",
    },
    {
        "number": 450,
        "title": "Delete Node in a BST",
        "slug": "delete-node-in-a-bst",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "binary-search-trees",
        "patterns": [],
        "insight": "To delete a node with two children, replace its value with its inorder successor's and delete that successor from the right subtree.",
    },
    {
        "number": 460,
        "title": "LFU Cache",
        "slug": "lfu-cache",
        "difficulty": "Hard",
        "lists": ["neetcode-250"],
        "home": "linked-list-design",
        "patterns": ["hash-maps-and-sets"],
        "insight": "Keep one recency-ordered list per frequency plus the current minimum frequency, so the least frequently used key can be evicted in O(1).",
    },
    {
        "number": 463,
        "title": "Island Perimeter",
        "slug": "island-perimeter",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "grid-graphs",
        "patterns": [],
        "insight": "Every land cell adds four edges, minus two for each neighbouring pair of land cells.",
    },
    {
        "number": 473,
        "title": "Matchsticks to Square",
        "slug": "matchsticks-to-square",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "constraint-backtracking",
        "patterns": ["bitmask-dp"],
        "insight": "Sort the sticks longest first and place each into one of four sides, pruning sides that overflow and sides of equal length that were already tried.",
    },
    {
        "number": 494,
        "title": "Target Sum",
        "slug": "target-sum",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "knapsack-dp",
        "patterns": ["state-machine-dp"],
        "insight": "Assigning signs splits the numbers into a plus set and a minus set, so the task becomes counting subsets with a fixed sum.",
    },
    {
        "number": 502,
        "title": "IPO",
        "slug": "ipo",
        "difficulty": "Hard",
        "lists": ["neetcode-250"],
        "home": "two-heaps",
        "patterns": ["greedy", "heaps"],
        "insight": "Sort projects by required capital, move each newly affordable one into a profit max-heap, and always start the most profitable.",
    },
    {
        "number": 518,
        "title": "Coin Change II",
        "slug": "coin-change-ii",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "knapsack-dp",
        "patterns": [],
        "insight": "Loop over coins outside and amounts inside, so each combination is counted once regardless of order.",
    },
    {
        "number": 525,
        "title": "Contiguous Array",
        "slug": "contiguous-array",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "prefix-sums",
        "patterns": ["hash-maps-and-sets"],
        "insight": "Count 0 as -1, and then any two equal running sums mark a subarray with equal 0s and 1s.",
    },
    {
        "number": 528,
        "title": "Random Pick with Weight",
        "slug": "random-pick-with-weight",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "prefix-sums",
        "patterns": ["binary-search"],
        "insight": "Build prefix sums of the weights and binary-search a random point in the total to find which index's slice it lands in.",
    },
    {
        "number": 542,
        "title": "01 Matrix",
        "slug": "01-matrix",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "grid-graphs",
        "patterns": [],
        "insight": "Start one BFS from every zero at once, and the first time a cell is reached gives its distance.",
    },
    {
        "number": 543,
        "title": "Diameter of Binary Tree",
        "slug": "diameter-of-binary-tree",
        "difficulty": "Easy",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "tree-dfs",
        "patterns": [],
        "insight": "The longest path through a node is its left height plus its right height, so track the best of those while returning heights.",
    },
    {
        "number": 560,
        "title": "Subarray Sum Equals K",
        "slug": "subarray-sum-equals-k",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-250"],
        "home": "prefix-sums",
        "patterns": ["hash-maps-and-sets"],
        "insight": "Count earlier running sums in a map, because a subarray sums to k exactly when two running sums differ by k.",
    },
    {
        "number": 567,
        "title": "Permutation in String",
        "slug": "permutation-in-string",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "fixed-size-window",
        "patterns": ["counting-and-bucketing"],
        "insight": "Slide a window the length of the pattern and check whether its letter counts match.",
    },
    {
        "number": 572,
        "title": "Subtree of Another Tree",
        "slug": "subtree-of-another-tree",
        "difficulty": "Easy",
        "lists": ["blind-75", "grind-169", "neetcode-150", "neetcode-250"],
        "home": "tree-dfs",
        "patterns": [],
        "insight": "At every node of the larger tree, check whether the subtree rooted there is the same tree as the smaller one.",
    },
    {
        "number": 588,
        "title": "Design In-Memory File System",
        "slug": "design-in-memory-file-system",
        "difficulty": "Hard",
        "lists": ["grind-169"],
        "home": "tries",
        "patterns": ["hash-maps-and-sets"],
        "insight": "A trie of path components, where each node is a directory or a file with content, makes ls, mkdir and file access path walks.",
    },
    {
        "number": 621,
        "title": "Task Scheduler",
        "slug": "task-scheduler",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "greedy",
        "patterns": ["heaps"],
        "insight": "The most frequent task fixes the frame length, (maximum count - 1) times (n + 1) plus ties, unless the tasks alone take longer.",
    },
    {
        "number": 622,
        "title": "Design Circular Queue",
        "slug": "design-circular-queue",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "linked-list-design",
        "patterns": [],
        "insight": "Use a fixed array with a head index and a count, and wrap indices with modulo so the space is reused.",
    },
    {
        "number": 632,
        "title": "Smallest Range Covering Elements from K Lists",
        "slug": "smallest-range-covering-elements-from-k-lists",
        "difficulty": "Hard",
        "lists": ["grind-169"],
        "home": "k-way-merge",
        "patterns": ["sweep-line"],
        "insight": "Keep one pointer per list in a min-heap with the current maximum, and advance the list holding the minimum while recording the tightest range.",
    },
    {
        "number": 647,
        "title": "Palindromic Substrings",
        "slug": "palindromic-substrings",
        "difficulty": "Medium",
        "lists": ["blind-75", "neetcode-150", "neetcode-250"],
        "home": "palindrome-dp",
        "patterns": [],
        "insight": "Expand around each of the 2n-1 centres and count every expansion that is still a palindrome.",
    },
    {
        "number": 649,
        "title": "Dota2 Senate",
        "slug": "dota2-senate",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "greedy",
        "patterns": ["stack"],
        "insight": "Queue each party's senators by index; the earlier senator bans the other and goes back in the queue with index plus n.",
    },
    {
        "number": 658,
        "title": "Find K Closest Elements",
        "slug": "find-k-closest-elements",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-250"],
        "home": "binary-search",
        "patterns": ["two-pointers"],
        "insight": "Binary search for the left edge of the length-k window, comparing the distances of x to the window's two possible ends.",
    },
    {
        "number": 662,
        "title": "Maximum Width of Binary Tree",
        "slug": "maximum-width-of-binary-tree",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "tree-bfs",
        "patterns": [],
        "insight": "Number nodes like an array heap, 2i and 2i+1, and a level's width is its last index minus its first plus one.",
    },
    {
        "number": 678,
        "title": "Valid Parenthesis String",
        "slug": "valid-parenthesis-string",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "greedy",
        "patterns": [],
        "insight": "Track the lowest and highest number of open brackets possible, with a star widening the range; fail if the high count drops below zero, and accept only if the low count can end at zero.",
    },
    {
        "number": 680,
        "title": "Valid Palindrome II",
        "slug": "valid-palindrome-ii",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "two-pointers",
        "patterns": [],
        "insight": "Move inward until the first mismatch, then check whether skipping either of the two characters leaves a palindrome.",
    },
    {
        "number": 682,
        "title": "Baseball Game",
        "slug": "baseball-game",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "stack",
        "patterns": [],
        "insight": "Keep the valid scores on a stack, so undo and the previous-score operations only touch its top.",
    },
    {
        "number": 684,
        "title": "Redundant Connection",
        "slug": "redundant-connection",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "union-find",
        "patterns": [],
        "insight": "Union the endpoints of each edge in order; the first edge whose endpoints are already connected closes the cycle.",
    },
    {
        "number": 692,
        "title": "Top K Frequent Words",
        "slug": "top-k-frequent-words",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "top-k-elements",
        "patterns": ["counting-and-bucketing", "heaps"],
        "insight": "Count words, then select by frequency descending with alphabetical order breaking ties, using a heap or a sort on that composite key.",
    },
    {
        "number": 695,
        "title": "Max Area of Island",
        "slug": "max-area-of-island",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "grid-graphs",
        "patterns": [],
        "insight": "Flood fill from each unvisited land cell, counting cells as you go, and keep the largest count.",
    },
    {
        "number": 698,
        "title": "Partition to K Equal Sum Subsets",
        "slug": "partition-to-k-equal-sum-subsets",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "constraint-backtracking",
        "patterns": ["bitmask-dp"],
        "insight": "Fill k buckets of the target sum with numbers sorted descending, skipping buckets with the same current load to cut symmetric branches.",
    },
    {
        "number": 701,
        "title": "Insert into a Binary Search Tree",
        "slug": "insert-into-a-binary-search-tree",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "binary-search-trees",
        "patterns": [],
        "insight": "Walk down the BST comparing values until you reach an empty child, and attach the new node there.",
    },
    {
        "number": 703,
        "title": "Kth Largest Element in a Stream",
        "slug": "kth-largest-element-in-a-stream",
        "difficulty": "Easy",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "top-k-elements",
        "patterns": ["heaps"],
        "insight": "A min-heap holding the k largest values has the kth largest on top, and each add only touches the top.",
    },
    {
        "number": 704,
        "title": "Binary Search",
        "slug": "binary-search",
        "difficulty": "Easy",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "binary-search",
        "patterns": [],
        "insight": "Keep a closed range that must contain the target and halve it by comparing the midpoint.",
    },
    {
        "number": 705,
        "title": "Design HashSet",
        "slug": "design-hashset",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "hash-maps-and-sets",
        "patterns": [],
        "insight": "Hash keys into a fixed number of buckets, each a small list, and resolve collisions inside the bucket.",
    },
    {
        "number": 706,
        "title": "Design HashMap",
        "slug": "design-hashmap",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "hash-maps-and-sets",
        "patterns": [],
        "insight": "Use the same bucket array as a hash set but store key-value pairs and update a key's pair in place.",
    },
    {
        "number": 721,
        "title": "Accounts Merge",
        "slug": "accounts-merge",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-250"],
        "home": "union-find",
        "patterns": ["graph-traversal", "hash-maps-and-sets"],
        "insight": "Union every email in an account with the account's first email, then group emails by root and sort each group.",
    },
    {
        "number": 733,
        "title": "Flood Fill",
        "slug": "flood-fill",
        "difficulty": "Easy",
        "lists": ["grind-169"],
        "home": "grid-graphs",
        "patterns": [],
        "insight": "DFS or BFS from the start cell, recolouring connected cells with the original colour, and return early if the new colour is the same.",
    },
    {
        "number": 735,
        "title": "Asteroid Collision",
        "slug": "asteroid-collision",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-250"],
        "home": "stack",
        "patterns": [],
        "insight": "Keep surviving asteroids on a stack and let each left-moving one collide with right-moving ones on top until one side is destroyed.",
    },
    {
        "number": 739,
        "title": "Daily Temperatures",
        "slug": "daily-temperatures",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "monotonic-stack",
        "patterns": [],
        "insight": "Keep indices of days still waiting for a warmer day on a decreasing stack, and resolve them when a warmer day arrives.",
    },
    {
        "number": 743,
        "title": "Network Delay Time",
        "slug": "network-delay-time",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "dijkstra",
        "patterns": ["heaps"],
        "insight": "Run Dijkstra from the source; the answer is the largest final distance, or -1 if some node is never reached.",
    },
    {
        "number": 746,
        "title": "Min Cost Climbing Stairs",
        "slug": "min-cost-climbing-stairs",
        "difficulty": "Easy",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "linear-dp",
        "patterns": [],
        "insight": "The cheapest way to stand on a step is its cost plus the cheaper of the two steps below, ending past the top.",
    },
    {
        "number": 752,
        "title": "Open the Lock",
        "slug": "open-the-lock",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "graph-traversal",
        "patterns": ["hash-maps-and-sets"],
        "insight": "Each lock state is a node with eight neighbours, so BFS from 0000 while skipping dead ends finds the fewest turns.",
    },
    {
        "number": 759,
        "title": "Employee Free Time",
        "slug": "employee-free-time",
        "difficulty": "Hard",
        "lists": ["grind-169"],
        "home": "sweep-line",
        "patterns": ["interval-merging", "k-way-merge"],
        "insight": "Merge all employees' busy intervals in start order, and the gaps between merged blocks are the common free time.",
    },
    {
        "number": 763,
        "title": "Partition Labels",
        "slug": "partition-labels",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "greedy",
        "patterns": ["hash-maps-and-sets"],
        "insight": "Record each letter's last index, extend the current part to the farthest last index seen, and cut when the scan reaches it.",
    },
    {
        "number": 767,
        "title": "Reorganize String",
        "slug": "reorganize-string",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "greedy",
        "patterns": ["heaps", "counting-and-bucketing"],
        "insight": "Always place the most frequent remaining letter that differs from the last one placed, or fill even indices first by frequency.",
    },
    {
        "number": 778,
        "title": "Swim in Rising Water",
        "slug": "swim-in-rising-water",
        "difficulty": "Hard",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "dijkstra",
        "patterns": ["binary-search-on-answer", "union-find"],
        "insight": "Treat a path's cost as its highest cell, and Dijkstra with that max rule finds the lowest possible maximum.",
    },
    {
        "number": 787,
        "title": "Cheapest Flights Within K Stops",
        "slug": "cheapest-flights-within-k-stops",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "bellman-ford",
        "patterns": ["dijkstra"],
        "insight": "Run k+1 rounds of Bellman-Ford relaxation from a copy of the previous round, so no path uses more edges than allowed.",
    },
    {
        "number": 815,
        "title": "Bus Routes",
        "slug": "bus-routes",
        "difficulty": "Hard",
        "lists": ["grind-169"],
        "home": "graph-traversal",
        "patterns": ["hash-maps-and-sets"],
        "insight": "Run BFS over bus routes rather than stops, mapping each stop to the routes through it and counting buses taken.",
    },
    {
        "number": 844,
        "title": "Backspace String Compare",
        "slug": "backspace-string-compare",
        "difficulty": "Easy",
        "lists": ["grind-169"],
        "home": "two-pointers",
        "patterns": ["stack"],
        "insight": "Scan both strings from the end, skipping characters erased by backspaces, and compare the next surviving characters.",
    },
    {
        "number": 846,
        "title": "Hand of Straights",
        "slug": "hand-of-straights",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "greedy",
        "patterns": ["hash-maps-and-sets"],
        "insight": "Always start a group at the smallest remaining card and consume the next consecutive values, failing if any is missing.",
    },
    {
        "number": 853,
        "title": "Car Fleet",
        "slug": "car-fleet",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "monotonic-stack",
        "patterns": ["greedy"],
        "insight": "Sort cars by position from the front, compute each one's arrival time, and a car joins the fleet ahead whenever it would arrive no later.",
    },
    {
        "number": 860,
        "title": "Lemonade Change",
        "slug": "lemonade-change",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "greedy",
        "patterns": [],
        "insight": "Give change using a ten before fives whenever you can, because fives are more flexible for later customers.",
    },
    {
        "number": 863,
        "title": "All Nodes Distance K in Binary Tree",
        "slug": "all-nodes-distance-k-in-binary-tree",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "tree-bfs",
        "patterns": ["graph-traversal", "tree-dfs"],
        "insight": "Record each node's parent so the tree becomes an undirected graph, then BFS k steps from the target.",
    },
    {
        "number": 867,
        "title": "Transpose Matrix",
        "slug": "transpose-matrix",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "matrix-manipulation",
        "patterns": [],
        "insight": "The transposed matrix's cell (i, j) is the original's (j, i), and its shape is the original's flipped.",
    },
    {
        "number": 875,
        "title": "Koko Eating Bananas",
        "slug": "koko-eating-bananas",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "binary-search-on-answer",
        "patterns": [],
        "insight": "Faster speeds never take more hours, so binary search the smallest speed whose total hours fit within h.",
    },
    {
        "number": 876,
        "title": "Middle of the Linked List",
        "slug": "middle-of-the-linked-list",
        "difficulty": "Easy",
        "lists": ["grind-169"],
        "home": "fast-slow-pointers",
        "patterns": [],
        "insight": "When the fast pointer reaches the end, the slow pointer is in the middle.",
    },
    {
        "number": 877,
        "title": "Stone Game",
        "slug": "stone-game",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "interval-dp",
        "patterns": ["number-math"],
        "insight": "A range DP of the score difference the current player can force, choosing either end, solves it; parity also shows the first player always wins.",
    },
    {
        "number": 881,
        "title": "Boats to Save People",
        "slug": "boats-to-save-people",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "two-pointers",
        "patterns": ["greedy"],
        "insight": "Sort, then pair the heaviest remaining person with the lightest whenever they fit together, otherwise send the heaviest alone.",
    },
    {
        "number": 895,
        "title": "Maximum Frequency Stack",
        "slug": "maximum-frequency-stack",
        "difficulty": "Hard",
        "lists": ["grind-169", "neetcode-250"],
        "home": "linked-list-design",
        "patterns": ["stack", "hash-maps-and-sets"],
        "insight": "Keep one stack per frequency level plus each value's count, so pop takes from the highest level's stack.",
    },
    {
        "number": 901,
        "title": "Online Stock Span",
        "slug": "online-stock-span",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "monotonic-stack",
        "patterns": [],
        "insight": "Keep price and span pairs on a decreasing stack, folding smaller prices' spans into the new price's span.",
    },
    {
        "number": 912,
        "title": "Sort an Array",
        "slug": "sort-an-array",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "recursion",
        "patterns": ["heaps", "quickselect"],
        "insight": "Implement merge sort, heap sort or randomized quicksort, which guarantee or expect O(n log n) where simple sorts are quadratic.",
    },
    {
        "number": 918,
        "title": "Maximum Sum Circular Subarray",
        "slug": "maximum-sum-circular-subarray",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "kadanes-algorithm",
        "patterns": [],
        "insight": "The best wrapping subarray is the total minus the minimum subarray, unless every number is negative.",
    },
    {
        "number": 953,
        "title": "Verifying an Alien Dictionary",
        "slug": "verifying-an-alien-dictionary",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "hash-maps-and-sets",
        "patterns": [],
        "insight": "Map each letter to its rank and check that every adjacent pair of words is in order under that ranking.",
    },
    {
        "number": 973,
        "title": "K Closest Points to Origin",
        "slug": "k-closest-points-to-origin",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "top-k-elements",
        "patterns": ["quickselect", "heaps"],
        "insight": "Keep a max-heap of the k closest points by squared distance, or quickselect on distance.",
    },
    {
        "number": 977,
        "title": "Squares of a Sorted Array",
        "slug": "squares-of-a-sorted-array",
        "difficulty": "Easy",
        "lists": ["grind-169"],
        "home": "two-pointers",
        "patterns": [],
        "insight": "The largest square is at one of the two ends, so fill the result from the back with the larger end's square.",
    },
    {
        "number": 978,
        "title": "Longest Turbulent Subarray",
        "slug": "longest-turbulent-subarray",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "variable-size-window",
        "patterns": ["linear-dp"],
        "insight": "Extend the window while the comparisons keep alternating and restart it at the point where they stop.",
    },
    {
        "number": 981,
        "title": "Time Based Key-Value Store",
        "slug": "time-based-key-value-store",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "binary-search",
        "patterns": ["hash-maps-and-sets"],
        "insight": "Timestamps arrive in increasing order per key, so binary search for the last one at or before the query time.",
    },
    {
        "number": 994,
        "title": "Rotting Oranges",
        "slug": "rotting-oranges",
        "difficulty": "Medium",
        "lists": ["grind-169", "neetcode-150", "neetcode-250"],
        "home": "grid-graphs",
        "patterns": [],
        "insight": "Start a BFS from every rotten orange at once; the number of levels is the minutes, and any fresh orange left means -1.",
    },
    {
        "number": 997,
        "title": "Find the Town Judge",
        "slug": "find-the-town-judge",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "graph-traversal",
        "patterns": ["counting-and-bucketing"],
        "insight": "The judge's in-degree minus out-degree is n-1, a property no other person can have.",
    },
    {
        "number": 1011,
        "title": "Capacity To Ship Packages Within D Days",
        "slug": "capacity-to-ship-packages-within-d-days",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "binary-search-on-answer",
        "patterns": ["greedy"],
        "insight": "Binary search the ship capacity, greedily loading packages in order to count the days each capacity needs.",
    },
    {
        "number": 1046,
        "title": "Last Stone Weight",
        "slug": "last-stone-weight",
        "difficulty": "Easy",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "heaps",
        "patterns": [],
        "insight": "A max-heap always gives the two heaviest stones; push back their difference until at most one stone remains.",
    },
    {
        "number": 1049,
        "title": "Last Stone Weight II",
        "slug": "last-stone-weight-ii",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "knapsack-dp",
        "patterns": [],
        "insight": "Smashing splits the stones into two groups, so find the subset sum closest to half the total.",
    },
    {
        "number": 1071,
        "title": "Greatest Common Divisor of Strings",
        "slug": "greatest-common-divisor-of-strings",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "number-math",
        "patterns": [],
        "insight": "A common divisor string exists only if s+t equals t+s, and then its length is the gcd of the two lengths.",
    },
    {
        "number": 1094,
        "title": "Car Pooling",
        "slug": "car-pooling",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "sweep-line",
        "patterns": ["prefix-sums"],
        "insight": "Add passengers at each pickup and subtract them at each drop-off, then sweep the locations to check the capacity is never exceeded.",
    },
    {
        "number": 1095,
        "title": "Find in Mountain Array",
        "slug": "find-in-mountain-array",
        "difficulty": "Hard",
        "lists": ["neetcode-250"],
        "home": "binary-search",
        "patterns": [],
        "insight": "Binary search for the peak, then search the ascending side first and the descending side second, each with its own comparison.",
    },
    {
        "number": 1137,
        "title": "N-th Tribonacci Number",
        "slug": "n-th-tribonacci-number",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "linear-dp",
        "patterns": [],
        "insight": "Keep the last three values and slide them forward, the same idea as Fibonacci with one more term.",
    },
    {
        "number": 1140,
        "title": "Stone Game II",
        "slug": "stone-game-ii",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "interval-dp",
        "patterns": ["dp-fundamentals"],
        "insight": "Memoize on the start index and the current M, with suffix sums giving the stones still available.",
    },
    {
        "number": 1143,
        "title": "Longest Common Subsequence",
        "slug": "longest-common-subsequence",
        "difficulty": "Medium",
        "lists": ["blind-75", "neetcode-150", "neetcode-250"],
        "home": "string-dp",
        "patterns": ["dp-fundamentals"],
        "insight": "Matching last characters extend the common subsequence of both shorter prefixes, and otherwise drop a character from either string.",
    },
    {
        "number": 1197,
        "title": "Minimum Knight Moves",
        "slug": "minimum-knight-moves",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "graph-traversal",
        "patterns": [],
        "insight": "BFS outward from the origin over knight moves; symmetry lets you search one quadrant with a small margin around it.",
    },
    {
        "number": 1235,
        "title": "Maximum Profit in Job Scheduling",
        "slug": "maximum-profit-in-job-scheduling",
        "difficulty": "Hard",
        "lists": ["grind-169"],
        "home": "knapsack-dp",
        "patterns": ["binary-search", "interval-merging"],
        "insight": "Sort jobs by end time, and the best profit by job i is the better of skipping it or taking it plus the best before its start, found by binary search.",
    },
    {
        "number": 1325,
        "title": "Delete Leaves With a Given Value",
        "slug": "delete-leaves-with-a-given-value",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "tree-dfs",
        "patterns": [],
        "insight": "Process children before their parent, so a parent whose children were removed can itself be removed as a leaf.",
    },
    {
        "number": 1405,
        "title": "Longest Happy String",
        "slug": "longest-happy-string",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "greedy",
        "patterns": ["heaps"],
        "insight": "Use the most plentiful letter unless it would make three in a row, in which case use the next most plentiful once.",
    },
    {
        "number": 1406,
        "title": "Stone Game III",
        "slug": "stone-game-iii",
        "difficulty": "Hard",
        "lists": ["neetcode-250"],
        "home": "linear-dp",
        "patterns": ["interval-dp"],
        "insight": "Let a value be the best score difference the current player can force from index i, trying one, two or three stones.",
    },
    {
        "number": 1448,
        "title": "Count Good Nodes in Binary Tree",
        "slug": "count-good-nodes-in-binary-tree",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "tree-dfs",
        "patterns": [],
        "insight": "Carry the largest value on the path from the root down; a node is good when it is at least that value.",
    },
    {
        "number": 1462,
        "title": "Course Schedule IV",
        "slug": "course-schedule-iv",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "topological-sort",
        "patterns": ["graph-traversal"],
        "insight": "Propagate each course's set of prerequisites along a topological order, so every query becomes a set lookup.",
    },
    {
        "number": 1489,
        "title": "Find Critical and Pseudo-Critical Edges in Minimum Spanning Tree",
        "slug": "find-critical-and-pseudo-critical-edges-in-minimum-spanning-tree",
        "difficulty": "Hard",
        "lists": ["neetcode-250"],
        "home": "minimum-spanning-trees",
        "patterns": ["union-find"],
        "insight": "An edge is critical if removing it raises the MST weight, and pseudo-critical if forcing it in keeps the weight unchanged.",
    },
    {
        "number": 1584,
        "title": "Min Cost to Connect All Points",
        "slug": "min-cost-to-connect-all-points",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "minimum-spanning-trees",
        "patterns": ["heaps"],
        "insight": "With every pair of points connected, Prim's algorithm with an array of best distances runs in O(n^2) without building edges.",
    },
    {
        "number": 1631,
        "title": "Path With Minimum Effort",
        "slug": "path-with-minimum-effort",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "dijkstra",
        "patterns": ["binary-search-on-answer", "union-find"],
        "insight": "A path's effort is its largest single step, so run Dijkstra where a path's cost is its maximum step instead of a sum.",
    },
    {
        "number": 1730,
        "title": "Shortest Path to Get Food",
        "slug": "shortest-path-to-get-food",
        "difficulty": "Medium",
        "lists": ["grind-169"],
        "home": "grid-graphs",
        "patterns": [],
        "insight": "BFS from your position over open cells and stop at the first food cell reached.",
    },
    {
        "number": 1768,
        "title": "Merge Strings Alternately",
        "slug": "merge-strings-alternately",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "two-pointers",
        "patterns": [],
        "insight": "Take one character from each string in turn, then append whatever is left of the longer string.",
    },
    {
        "number": 1834,
        "title": "Single-Threaded CPU",
        "slug": "single-threaded-cpu",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "heaps",
        "patterns": ["sweep-line"],
        "insight": "Sort tasks by arrival time and, whenever the CPU is free, pick the shortest available task from a heap.",
    },
    {
        "number": 1851,
        "title": "Minimum Interval to Include Each Query",
        "slug": "minimum-interval-to-include-each-query",
        "difficulty": "Hard",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "sweep-line",
        "patterns": ["heaps", "interval-merging"],
        "insight": "Process queries in sorted order, adding intervals that have started to a heap by size and discarding ones that already ended.",
    },
    {
        "number": 1863,
        "title": "Sum of All Subset XOR Totals",
        "slug": "sum-of-all-subset-xor-totals",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "subsets-and-permutations",
        "patterns": ["bit-manipulation"],
        "insight": "Each bit set anywhere in the array appears in half of all subsets, so the total is the OR of all numbers times 2^(n-1).",
    },
    {
        "number": 1871,
        "title": "Jump Game VII",
        "slug": "jump-game-vii",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "prefix-sums",
        "patterns": ["variable-size-window"],
        "insight": "Count how many reachable indices lie in the window [i - maxJump, i - minJump], with a sliding count or a running prefix sum.",
    },
    {
        "number": 1899,
        "title": "Merge Triplets to Form Target Triplet",
        "slug": "merge-triplets-to-form-target-triplet",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "greedy",
        "patterns": [],
        "insight": "Discard every triplet that exceeds the target in any position; the target is reachable exactly when the rest can match each position.",
    },
    {
        "number": 1929,
        "title": "Concatenation of Array",
        "slug": "concatenation-of-array",
        "difficulty": "Easy",
        "lists": ["neetcode-250"],
        "home": "python-toolkit",
        "patterns": [],
        "insight": "The output is the array followed by itself, so index i and i + n hold the same value.",
    },
    {
        "number": 2013,
        "title": "Detect Squares",
        "slug": "detect-squares",
        "difficulty": "Medium",
        "lists": ["neetcode-150", "neetcode-250"],
        "home": "hash-maps-and-sets",
        "patterns": ["counting-and-bucketing"],
        "insight": "Count points, and for a query pick each stored point as the diagonal corner, then multiply the counts of the two other corners.",
    },
    {
        "number": 2392,
        "title": "Build a Matrix With Conditions",
        "slug": "build-a-matrix-with-conditions",
        "difficulty": "Hard",
        "lists": ["neetcode-250"],
        "home": "topological-sort",
        "patterns": ["matrix-manipulation"],
        "insight": "The row and column conditions are independent, so two topological sorts give each number's row and column.",
    },
    {
        "number": 2402,
        "title": "Meeting Rooms III",
        "slug": "meeting-rooms-iii",
        "difficulty": "Hard",
        "lists": ["neetcode-250"],
        "home": "heaps",
        "patterns": ["sweep-line"],
        "insight": "Use two heaps, free rooms by number and busy rooms by end time, and delay a meeting to the earliest end when no room is free.",
    },
    {
        "number": 2707,
        "title": "Extra Characters in a String",
        "slug": "extra-characters-in-a-string",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "knapsack-dp",
        "patterns": ["tries", "linear-dp"],
        "insight": "The best result for a suffix is to skip its first character as an extra or to match any dictionary word starting there, with a trie finding words.",
    },
    {
        "number": 2709,
        "title": "Greatest Common Divisor Traversal",
        "slug": "greatest-common-divisor-traversal",
        "difficulty": "Hard",
        "lists": ["neetcode-250"],
        "home": "union-find",
        "patterns": ["number-math"],
        "insight": "Union each index with the prime factors of its value, then check that all indices end up in one set.",
    },
    {
        "number": 2807,
        "title": "Insert Greatest Common Divisors in Linked List",
        "slug": "insert-greatest-common-divisors-in-linked-list",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "linked-list-basics",
        "patterns": ["number-math"],
        "insight": "Walk adjacent pairs and splice in a node holding their gcd, then step past the inserted node.",
    },
    {
        "number": 3133,
        "title": "Minimum Array End",
        "slug": "minimum-array-end",
        "difficulty": "Medium",
        "lists": ["neetcode-250"],
        "home": "bit-manipulation",
        "patterns": [],
        "insight": "Every element must contain x's set bits, so write n-1 in binary into the zero bit positions of x.",
    },
]


def growth_rows(sizes):
    rows = []
    for n in sizes:
        rows.append({
            "n": n,
            "log": math.log2(n),
            "linear": n,
            "nlogn": n * math.log2(n),
            "quadratic": n * n,
            "exponential": 2 ** n,
        })
    return rows


def max_input_size(growth, budget=10 ** 8):
    """Largest n whose operation count stays within the budget."""
    n = 1
    while growth(n * 2) <= budget:
        n *= 2
    low, high = n, n * 2
    while low + 1 < high:
        middle = (low + high) // 2
        if growth(middle) <= budget:
            low = middle
        else:
            high = middle
    return low


def budget_table(budget=10 ** 8):
    classes = [
        ("O(n)", lambda n: n),
        ("O(n log n)", lambda n: n * math.log2(n) if n > 1 else 1),
        ("O(n²)", lambda n: n * n),
        ("O(n³)", lambda n: n ** 3),
        ("O(2ⁿ)", lambda n: 2.0 ** n if n < 1000 else float("inf")),
    ]
    return [{"name": name, "max_n": max_input_size(growth, budget)} for name, growth in classes]


def doubling_append_costs(appends, initial_capacity=1):
    """Cost of each append to a growable array that doubles when full.

    Each append costs 1 to write the element, plus one per element copied when the
    array first has to grow.
    """
    capacity, size, rows, total = initial_capacity, 0, [], 0
    for index in range(1, appends + 1):
        copies = 0
        if size == capacity:
            copies = size
            capacity *= 2
        size += 1
        cost = 1 + copies
        total += cost
        rows.append({
            "append": index,
            "capacity": capacity,
            "copies": copies,
            "cost": cost,
            "total": total,
            "average": total / index,
        })
    return rows


def nested_pair_count(n):
    """Number of (i, j) pairs a double loop with j > i visits."""
    count = 0
    for i in range(n):
        for j in range(i + 1, n):
            count += 1
    return count


def halving_steps(n):
    """How many times n can be halved before reaching 1."""
    steps = 0
    while n > 1:
        n //= 2
        steps += 1
    return steps


def heap_push_trace(values):
    """The heap array after each heappush, plus the final pop order."""
    heap, rows = [], []
    for value in values:
        heapq.heappush(heap, value)
        rows.append({"pushed": value, "heap": list(heap), "smallest": heap[0]})
    final = list(heap)
    order = []
    while heap:
        order.append(heapq.heappop(heap))
    return {"rows": rows, "final": final, "pop_order": order}


def bisect_left_steps(items, target):
    """Each probe of a hand-written bisect_left, ending at the insertion point."""
    low, high, steps = 0, len(items), []
    while low < high:
        middle = (low + high) // 2
        steps.append({"low": low, "high": high, "middle": middle, "value": items[middle]})
        if items[middle] < target:
            low = middle + 1
        else:
            high = middle
    return {"steps": steps, "index": low, "matches_bisect": low == bisect.bisect_left(items, target)}


def front_removal_moves(n):
    """Element moves to empty a list of n items by repeated pop(0) versus a deque's popleft."""
    list_moves = sum(n - 1 - removed for removed in range(n))
    return {"list": list_moves, "deque": 0}


def fib_call_tree(n):
    """Call tree of naive fib(n) laid out for drawing: nodes in preorder with depth and x slot."""
    nodes = []
    next_leaf = [0]

    def visit(k, depth):
        node = {"n": k, "depth": depth, "value": None, "x": None, "parent": None}
        index = len(nodes)
        nodes.append(node)
        if k < 2:
            node["value"] = k
            node["x"] = float(next_leaf[0])
            next_leaf[0] += 1
            return index
        left = visit(k - 1, depth + 1)
        right = visit(k - 2, depth + 1)
        nodes[left]["parent"] = index
        nodes[right]["parent"] = index
        node["value"] = nodes[left]["value"] + nodes[right]["value"]
        node["x"] = (nodes[left]["x"] + nodes[right]["x"]) / 2
        return index

    visit(n, 0)
    return nodes


def fib_call_counts(n):
    """Calls made by naive fib(n) versus fib(n) with a memo table."""
    naive = len(fib_call_tree(n))
    calls = [0]
    memo = {}

    def fib(k):
        calls[0] += 1
        if k < 2:
            return k
        if k not in memo:
            memo[k] = fib(k - 1) + fib(k - 2)
        return memo[k]

    value = fib(n)
    return {"n": n, "value": value, "naive": naive, "memo": calls[0]}


def fast_power_trace(base, exponent):
    """Events of recursive square-and-multiply: each call and return with the stack depth."""
    events = []

    def power(e, depth):
        events.append({"event": "call", "exponent": e, "depth": depth, "value": None})
        if e == 0:
            result = 1
        else:
            half = power(e // 2, depth + 1)
            result = half * half * (base if e % 2 else 1)
        events.append({"event": "return", "exponent": e, "depth": depth, "value": result})
        return result

    value = power(exponent, 0)
    return {"events": events, "value": value, "max_depth": max(e["depth"] for e in events) + 1}


def two_sum_trace(nums, target):
    """One pass of the complement-map Two Sum: the map as it was when each number was examined."""
    seen = {}
    steps = []
    for index, value in enumerate(nums):
        need = target - value
        steps.append({"index": index, "value": value, "need": need,
                      "hit": need in seen, "seen": dict(seen)})
        if need in seen:
            return {"steps": steps, "pair": (seen[need], index)}
        seen[value] = index
    return {"steps": steps, "pair": None}


def bucket_layout(keys, bucket_count):
    """Separate chaining: which keys land in which bucket of a fixed-size table (key mod count)."""
    buckets = [[] for _ in range(bucket_count)]
    for key in keys:
        if key not in buckets[key % bucket_count]:
            buckets[key % bucket_count].append(key)
    return buckets


def consecutive_runs(nums):
    """Longest Consecutive Sequence via a set: the runs walked, the best length and set lookups made."""
    members = set(nums)
    runs = []
    lookups = 0
    for number in sorted(members):
        lookups += 1
        if number - 1 in members:
            continue
        length = 1
        while True:
            lookups += 1
            if number + length not in members:
                break
            length += 1
        runs.append({"start": number, "length": length})
    return {"runs": runs, "best": max((run["length"] for run in runs), default=0),
            "lookups": lookups, "unique": len(members)}


def letter_count_rows(first, second):
    """Per-letter counts of two words and whether each letter matches (the anagram test)."""
    first_counts, second_counts = {}, {}
    for letter in first:
        first_counts[letter] = first_counts.get(letter, 0) + 1
    for letter in second:
        second_counts[letter] = second_counts.get(letter, 0) + 1
    rows = [{"letter": letter, "first": first_counts.get(letter, 0), "second": second_counts.get(letter, 0)}
            for letter in sorted(set(first) | set(second))]
    for row in rows:
        row["equal"] = row["first"] == row["second"]
    return {"rows": rows, "anagram": all(row["equal"] for row in rows)}


def majority_vote_trace(nums):
    """Boyer-Moore voting: the candidate and counter after each element, then a verifying count."""
    candidate, count = None, 0
    steps = []
    for value in nums:
        if count == 0:
            candidate = value
        count += 1 if value == candidate else -1
        steps.append({"value": value, "candidate": candidate, "count": count})
    occurrences = sum(1 for value in nums if value == candidate)
    return {"steps": steps, "candidate": candidate, "occurrences": occurrences,
            "is_majority": occurrences * 2 > len(nums)}


def frequency_buckets(nums, k):
    """Bucket sort by frequency: counts, the bucket of values for each count, and the top k."""
    counts = {}
    for value in nums:
        counts[value] = counts.get(value, 0) + 1
    buckets = [[] for _ in range(len(nums) + 1)]
    for value, count in counts.items():
        buckets[count].append(value)
    top = []
    for count in range(len(nums), 0, -1):
        for value in buckets[count]:
            if len(top) < k:
                top.append(value)
    return {"counts": counts, "buckets": buckets, "top": top}


def anagram_groups(words):
    """Group words by their sorted letters, in first-seen order of the key."""
    groups = {}
    for word in words:
        groups.setdefault("".join(sorted(word)), []).append(word)
    return groups


def prefix_table(nums):
    """prefix[i] is the sum of nums[:i], so prefix has one more entry than nums."""
    prefix = [0]
    for value in nums:
        prefix.append(prefix[-1] + value)
    return prefix


def range_sum(prefix, left, right):
    """Sum of nums[left..right] inclusive from a prefix table, in two lookups."""
    return prefix[right + 1] - prefix[left]


def subarray_sum_trace(nums, target):
    """Count subarrays summing to target: running sum, the earlier sum needed, and how often it was seen."""
    seen = {0: 1}
    running = 0
    total = 0
    steps = []
    for value in nums:
        running += value
        need = running - target
        found = seen.get(need, 0)
        total += found
        steps.append({"value": value, "running": running, "need": need, "found": found})
        seen[running] = seen.get(running, 0) + 1
    return {"steps": steps, "total": total}


def product_except_self(nums):
    """Left products, right products and their elementwise product (no division)."""
    left, right = [1] * len(nums), [1] * len(nums)
    for i in range(1, len(nums)):
        left[i] = left[i - 1] * nums[i - 1]
    for i in range(len(nums) - 2, -1, -1):
        right[i] = right[i + 1] * nums[i + 1]
    return {"left": left, "right": right, "result": [a * b for a, b in zip(left, right)]}


def prefix_table_2d(grid):
    """table[r][c] is the sum of grid[:r][:c]; one extra row and column of zeros."""
    rows, cols = len(grid), len(grid[0]) if grid else 0
    table = [[0] * (cols + 1) for _ in range(rows + 1)]
    for r in range(rows):
        for c in range(cols):
            table[r + 1][c + 1] = grid[r][c] + table[r][c + 1] + table[r + 1][c] - table[r][c]
    return table


def rectangle_sum(table, row1, col1, row2, col2):
    """Sum of grid rows row1..row2 and columns col1..col2 inclusive, by inclusion and exclusion."""
    return (table[row2 + 1][col2 + 1] - table[row1][col2 + 1]
            - table[row2 + 1][col1] + table[row1][col1])


def compact_trace(nums, drop):
    """Keep every value that is not `drop` by copying it to a write index; one step per read."""
    items = list(nums)
    write = 0
    steps = []
    for read, value in enumerate(items):
        kept = value != drop
        if kept:
            items[write] = value
            write += 1
        steps.append({"read": read, "value": value, "kept": kept, "write": write, "array": list(items)})
    return {"steps": steps, "length": write, "result": items[:write]}


def rotate_stages(nums, k):
    """Rotate right by k with three in-place reversals, returning the array after each stage."""
    items = list(nums)
    n = len(items)
    k %= n or 1
    stages = [("start", list(items))]
    items.reverse()
    stages.append(("reverse all", list(items)))
    items[:k] = reversed(items[:k])
    stages.append((f"reverse first {k}", list(items)))
    items[k:] = reversed(items[k:])
    stages.append((f"reverse last {n - k}", list(items)))
    return stages


def next_permutation_steps(nums):
    """The pivot (rightmost ascent), the swap partner, and the array after swapping and after reversing."""
    items = list(nums)
    pivot = len(items) - 2
    while pivot >= 0 and items[pivot] >= items[pivot + 1]:
        pivot -= 1
    if pivot < 0:
        return {"pivot": None, "partner": None, "swapped": items, "result": items[::-1]}
    partner = len(items) - 1
    while items[partner] <= items[pivot]:
        partner -= 1
    items[pivot], items[partner] = items[partner], items[pivot]
    swapped = list(items)
    items[pivot + 1:] = reversed(items[pivot + 1:])
    return {"pivot": pivot, "partner": partner, "swapped": swapped, "result": items}


def cyclic_placement_trace(nums):
    """Swap each value v in 1..n to index v-1; the first index holding the wrong value gives the missing positive."""
    items = list(nums)
    n = len(items)
    swaps = []
    for i in range(n):
        while 1 <= items[i] <= n and items[items[i] - 1] != items[i]:
            target = items[i] - 1
            items[i], items[target] = items[target], items[i]
            swaps.append({"index": i, "target": target, "array": list(items)})
    missing = next((i + 1 for i in range(n) if items[i] != i + 1), n + 1)
    return {"swaps": swaps, "placed": items, "missing": missing}



def converging_pair_trace(nums, target):
    """Sorted pair search: each step compares the two ends with the target and discards one end."""
    left, right = 0, len(nums) - 1
    steps = []
    while left < right:
        total = nums[left] + nums[right]
        action = "found" if total == target else ("move left" if total < target else "move right")
        steps.append({"left": left, "right": right, "sum": total, "action": action})
        if total == target:
            return {"steps": steps, "pair": (left, right)}
        if total < target:
            left += 1
        else:
            right -= 1
    return {"steps": steps, "pair": None}


def container_trace(heights):
    """Container with most water: area at each step, then move the shorter wall inward."""
    left, right = 0, len(heights) - 1
    best = 0
    steps = []
    while left < right:
        area = min(heights[left], heights[right]) * (right - left)
        best = max(best, area)
        move = "left" if heights[left] <= heights[right] else "right"
        steps.append({"left": left, "right": right, "area": area, "best": best, "move": move})
        if move == "left":
            left += 1
        else:
            right -= 1
    return {"steps": steps, "best": best}


def three_sum_triples(nums):
    """Sorted array, one fixed element and a converging pair on the rest, skipping repeated values."""
    items = sorted(nums)
    triples = []
    for i in range(len(items) - 2):
        if i and items[i] == items[i - 1]:
            continue
        left, right = i + 1, len(items) - 1
        while left < right:
            total = items[i] + items[left] + items[right]
            if total < 0:
                left += 1
            elif total > 0:
                right -= 1
            else:
                triples.append((items[i], items[left], items[right]))
                left += 1
                while left < right and items[left] == items[left - 1]:
                    left += 1
    return {"sorted": items, "triples": triples}



def window_sum_trace(nums, k):
    """Fixed window: add the entering value, subtract the leaving one, and track the best sum."""
    steps = []
    total = 0
    best = None
    for right, value in enumerate(nums):
        total += value
        leaving = None
        if right >= k:
            leaving = nums[right - k]
            total -= leaving
        if right >= k - 1:
            best = total if best is None else max(best, total)
            steps.append({"start": right - k + 1, "end": right, "entering": value, "leaving": leaving,
                          "sum": total, "best": best})
    return {"steps": steps, "best": best}


def anagram_window_trace(text, pattern):
    """Slide a window of len(pattern) and keep the count of letters whose counts still differ."""
    need = {}
    for ch in pattern:
        need[ch] = need.get(ch, 0) + 1
    k = len(pattern)
    delta = {ch: -count for ch, count in need.items()}
    differing = len(delta)
    steps = []
    starts = []

    def bump(ch, change):
        nonlocal differing
        before = delta.get(ch, 0)
        after = before + change
        delta[ch] = after
        if before == 0 and after != 0:
            differing += 1
        elif before != 0 and after == 0:
            differing -= 1

    for right, ch in enumerate(text):
        bump(ch, 1)
        if right >= k:
            bump(text[right - k], -1)
        if right >= k - 1:
            start = right - k + 1
            if differing == 0:
                starts.append(start)
            steps.append({"start": start, "window": text[start:right + 1], "differing": differing})
    return {"steps": steps, "starts": starts}


def near_duplicate_trace(nums, k):
    """Keep the last k values in a set; report the index where a value repeats within distance k."""
    window = set()
    steps = []
    for i, value in enumerate(nums):
        hit = value in window
        steps.append({"index": i, "value": value, "hit": hit, "window": sorted(window)})
        if hit:
            return {"steps": steps, "found": i}
        window.add(value)
        if len(window) > k:
            window.remove(nums[i - k])
    return {"steps": steps, "found": None}


def longest_unique_trace(text):
    """Window with no repeated character: on a repeat the left edge jumps past the previous copy."""
    last = {}
    left = 0
    best = 0
    best_start = 0
    steps = []
    for right, ch in enumerate(text):
        jumped = ch in last and last[ch] >= left
        if jumped:
            left = last[ch] + 1
        last[ch] = right
        if right - left + 1 > best:
            best = right - left + 1
            best_start = left
        steps.append({"right": right, "char": ch, "left": left, "jumped": jumped,
                      "window": text[left:right + 1], "best": best})
    return {"steps": steps, "best": best, "best_window": text[best_start:best_start + best]}


def shortest_subarray_trace(target, nums):
    """Positive numbers: grow right until the sum reaches target, then shrink left while it still does."""
    left = 0
    total = 0
    best = None
    span = None
    steps = []
    for right, value in enumerate(nums):
        total += value
        while total >= target:
            length = right - left + 1
            if best is None or length < best:
                best = length
                span = (left, right)
            steps.append({"left": left, "right": right, "sum": total, "length": length, "best": best})
            total -= nums[left]
            left += 1
    return {"steps": steps, "best": best or 0, "span": span}


def replacement_window_trace(text, k):
    """A window is valid while its length minus its most common letter's count is at most k."""
    counts = {}
    left = 0
    best = 0
    steps = []
    for right, ch in enumerate(text):
        counts[ch] = counts.get(ch, 0) + 1
        while (right - left + 1) - max(counts.values()) > k:
            counts[text[left]] -= 1
            left += 1
        best = max(best, right - left + 1)
        steps.append({"right": right, "window": text[left:right + 1], "top": max(counts.values()),
                      "cost": (right - left + 1) - max(counts.values()), "best": best})
    return {"steps": steps, "best": best}


def bracket_trace(text):
    """Push openers, pop on closers; record the stack after each character and why a run fails."""
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    steps = []
    failure = None
    for i, ch in enumerate(text):
        if ch in pairs:
            if not stack or stack[-1] != pairs[ch]:
                failure = {"index": i, "char": ch, "top": stack[-1] if stack else None}
                steps.append({"index": i, "char": ch, "action": "mismatch", "stack": list(stack)})
                break
            stack.pop()
            steps.append({"index": i, "char": ch, "action": "pop", "stack": list(stack)})
        else:
            stack.append(ch)
            steps.append({"index": i, "char": ch, "action": "push", "stack": list(stack)})
    valid = failure is None and not stack
    return {"steps": steps, "valid": valid, "failure": failure, "left_over": list(stack)}


def min_stack_trace(ops):
    """Min stack: each entry stores (value, minimum at push time); pop restores the earlier minimum."""
    stack = []
    steps = []
    for op in ops:
        if op[0] == "push":
            low = op[1] if not stack else min(op[1], stack[-1][1])
            stack.append((op[1], low))
        else:
            stack.pop()
        steps.append({"op": op[0], "value": op[1] if op[0] == "push" else None,
                      "stack": list(stack), "min": stack[-1][1] if stack else None})
    return {"steps": steps}


def rpn_trace(tokens):
    """Evaluate reverse Polish notation; division truncates toward zero."""
    stack = []
    steps = []
    for token in tokens:
        if token in "+-*/" and len(token) == 1:
            right = stack.pop()
            left = stack.pop()
            if token == "+":
                value = left + right
            elif token == "-":
                value = left - right
            elif token == "*":
                value = left * right
            else:
                value = int(left / right)
            stack.append(value)
            steps.append({"token": token, "stack": list(stack), "applied": f"{left} {token} {right} = {value}"})
        else:
            stack.append(int(token))
            steps.append({"token": token, "stack": list(stack), "applied": None})
    return {"steps": steps, "result": stack[-1]}


def next_warmer_trace(temps):
    """Decreasing stack of indices still waiting for a warmer day; each arrival resolves the ones it beats."""
    stack = []
    waits = [0] * len(temps)
    steps = []
    for i, value in enumerate(temps):
        resolved = []
        while stack and temps[stack[-1]] < value:
            j = stack.pop()
            waits[j] = i - j
            resolved.append(j)
        stack.append(i)
        steps.append({"index": i, "value": value, "resolved": resolved, "stack": list(stack)})
    return {"steps": steps, "waits": waits}


def histogram_trace(heights):
    """Increasing stack of bar indices; a shorter bar ends the widest rectangle of each bar it pops."""
    stack = []
    pops = []
    best = 0
    best_pop = None
    for i in range(len(heights) + 1):
        current = heights[i] if i < len(heights) else 0
        while stack and heights[stack[-1]] >= current:
            top = stack.pop()
            left = stack[-1] + 1 if stack else 0
            area = heights[top] * (i - left)
            pop = {"bar": top, "height": heights[top], "left": left, "right": i - 1, "area": area}
            pops.append(pop)
            if area > best:
                best = area
                best_pop = pop
        stack.append(i)
    return {"pops": pops, "best": best, "best_pop": best_pop}


def window_max_trace(nums, k):
    """Monotonic deque of indices with decreasing values; the front is the maximum of the window."""
    from collections import deque
    window = deque()
    steps = []
    maxima = []
    for i, value in enumerate(nums):
        while window and nums[window[-1]] <= value:
            window.pop()
        window.append(i)
        if window[0] <= i - k:
            window.popleft()
        if i >= k - 1:
            maxima.append(nums[window[0]])
        steps.append({"index": i, "value": value, "deque": [nums[j] for j in window],
                      "max": nums[window[0]] if i >= k - 1 else None})
    return {"steps": steps, "maxima": maxima}


def lower_bound_trace(nums, target):
    """Half-open [lo, hi) search for the first index whose value is at least target."""
    lo, hi = 0, len(nums)
    steps = []
    while lo < hi:
        mid = (lo + hi) // 2
        go_right = nums[mid] < target
        steps.append({"lo": lo, "hi": hi, "mid": mid, "value": nums[mid],
                      "move": "lo = mid + 1" if go_right else "hi = mid"})
        if go_right:
            lo = mid + 1
        else:
            hi = mid
    found = lo < len(nums) and nums[lo] == target
    return {"steps": steps, "index": lo, "found": found}


def rotated_search_trace(nums, target):
    """Closed [lo, hi] search in a rotated sorted array of distinct values; one half is always sorted."""
    lo, hi = 0, len(nums) - 1
    steps = []
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            steps.append({"lo": lo, "hi": hi, "mid": mid, "value": nums[mid], "sorted_half": "-", "move": "found"})
            return {"steps": steps, "index": mid}
        if nums[lo] <= nums[mid]:
            half = "left"
            inside = nums[lo] <= target < nums[mid]
        else:
            half = "right"
            inside = nums[mid] < target <= nums[hi]
        keep_left = inside if half == "left" else not inside
        steps.append({"lo": lo, "hi": hi, "mid": mid, "value": nums[mid], "sorted_half": half,
                      "move": "hi = mid - 1" if keep_left else "lo = mid + 1"})
        if keep_left:
            hi = mid - 1
        else:
            lo = mid + 1
    return {"steps": steps, "index": -1}


def rotated_min_trace(nums):
    """Compare the midpoint with the right end: larger means the minimum is to its right."""
    lo, hi = 0, len(nums) - 1
    steps = []
    while lo < hi:
        mid = (lo + hi) // 2
        right = nums[mid] > nums[hi]
        steps.append({"lo": lo, "hi": hi, "mid": mid, "value": nums[mid], "end": nums[hi],
                      "move": "lo = mid + 1" if right else "hi = mid"})
        if right:
            lo = mid + 1
        else:
            hi = mid
    return {"steps": steps, "index": lo, "value": nums[lo]}


def eating_hours(piles, speed):
    return sum(-(-pile // speed) for pile in piles)


def min_speed_trace(piles, hours):
    """First-true search over speeds 1..max(piles); more speed never takes more hours."""
    lo, hi = 1, max(piles)
    steps = []
    while lo < hi:
        mid = (lo + hi) // 2
        needed = eating_hours(piles, mid)
        ok = needed <= hours
        steps.append({"lo": lo, "hi": hi, "mid": mid, "needed": needed, "ok": ok})
        if ok:
            hi = mid
        else:
            lo = mid + 1
    return {"steps": steps, "answer": lo}


def days_needed(weights, capacity):
    days, load = 1, 0
    for weight in weights:
        if load + weight > capacity:
            days += 1
            load = 0
        load += weight
    return days


def ship_capacity_trace(weights, days):
    """Search capacities between the heaviest package and the total; greedy loading counts the days."""
    lo, hi = max(weights), sum(weights)
    steps = []
    while lo < hi:
        mid = (lo + hi) // 2
        needed = days_needed(weights, mid)
        ok = needed <= days
        steps.append({"lo": lo, "hi": hi, "mid": mid, "needed": needed, "ok": ok})
        if ok:
            hi = mid
        else:
            lo = mid + 1
    return {"steps": steps, "answer": lo}


def median_partition_trace(a, b):
    """Binary search how many elements the shorter array puts in the left half of the merged order."""
    if len(a) > len(b):
        a, b = b, a
    inf = float("inf")
    half = (len(a) + len(b) + 1) // 2
    lo, hi = 0, len(a)
    steps = []
    while lo <= hi:
        i = (lo + hi) // 2
        j = half - i
        a_left = a[i - 1] if i > 0 else -inf
        a_right = a[i] if i < len(a) else inf
        b_left = b[j - 1] if j > 0 else -inf
        b_right = b[j] if j < len(b) else inf
        step = {"i": i, "j": j, "a_left": a_left, "a_right": a_right, "b_left": b_left, "b_right": b_right}
        if a_left > b_right:
            step["move"] = "hi = i - 1"
            hi = i - 1
        elif b_left > a_right:
            step["move"] = "lo = i + 1"
            lo = i + 1
        else:
            step["move"] = "found"
            steps.append(step)
            left_max = max(a_left, b_left)
            if (len(a) + len(b)) % 2:
                return {"steps": steps, "median": left_max}
            return {"steps": steps, "median": (left_max + min(a_right, b_right)) / 2}
        steps.append(step)
    raise ValueError("inputs are not sorted")


def reverse_list_trace(values):
    """Each step moves the head of the remaining list onto the front of the reversed part."""
    reversed_part = []
    steps = []
    for i, value in enumerate(values):
        reversed_part.insert(0, value)
        steps.append({"node": value, "reversed": list(reversed_part), "remaining": list(values[i + 1:])})
    return {"steps": steps, "result": reversed_part}


def merge_sorted_trace(a, b):
    """Splice the smaller head onto the tail until one list runs out, then attach the other in one step."""
    i = j = 0
    merged = []
    steps = []
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            source, value = "first", a[i]
            i += 1
        else:
            source, value = "second", b[j]
            j += 1
        merged.append(value)
        steps.append({"take": value, "source": source, "merged": list(merged)})
    leftover = a[i:] + b[j:]
    merged.extend(leftover)
    return {"steps": steps, "leftover": leftover, "result": merged}


def remove_nth_from_end_trace(values, n):
    """Lead pointer starts n nodes ahead of the trailer; a dummy head makes the trailer sit before the cut."""
    count = len(values)
    lead = n
    trailer = -1
    steps = [{"lead": lead, "trailer": trailer}]
    while lead < count:
        lead += 1
        trailer += 1
        steps.append({"lead": lead, "trailer": trailer})
    cut = trailer + 1
    return {"steps": steps, "cut": cut, "removed": values[cut], "result": values[:cut] + values[cut + 1:]}


def floyd_trace(nxt, start=0):
    """nxt[i] is the index after i, or -1 for the end. Phase one races slow and fast until they meet; phase two walks from the head and the meeting point in lockstep to the cycle's entrance."""
    slow = fast = start
    steps = [{"slow": slow, "fast": fast}]
    while True:
        ahead = nxt[fast]
        if ahead == -1 or nxt[ahead] == -1:
            return {"has_cycle": False, "steps": steps}
        slow, fast = nxt[slow], nxt[ahead]
        steps.append({"slow": slow, "fast": fast})
        if slow == fast:
            break
    meeting = slow
    a, b = start, meeting
    walk = [{"head": a, "meeting": b}]
    while a != b:
        a, b = nxt[a], nxt[b]
        walk.append({"head": a, "meeting": b})
    entrance = a
    cycle_length = 1
    node = nxt[entrance]
    while node != entrance:
        node = nxt[node]
        cycle_length += 1
    return {
        "has_cycle": True,
        "steps": steps,
        "meeting": meeting,
        "walk": walk,
        "entrance": entrance,
        "tail_length": len(walk) - 1,
        "cycle_length": cycle_length,
    }


def middle_trace(count):
    """Fast advances two nodes per slow step; the loop ends when fast has no node or no next node left."""
    if count < 1:
        raise ValueError("the list needs at least one node")
    slow = fast = 0
    steps = [{"slow": slow, "fast": fast}]
    while fast + 1 < count:
        slow += 1
        fast += 2
        steps.append({"slow": slow, "fast": fast})
    return {"steps": steps, "middle": slow}


def lru_trace(capacity, ops):
    """Each op is ["put", key, value] or ["get", key]; order lists keys most recently used first."""
    data = {}
    order = []
    steps = []
    for op in ops:
        evicted = None
        result = None
        if op[0] == "get":
            key = op[1]
            if key in data:
                order.remove(key)
                order.insert(0, key)
                result = data[key]
            else:
                result = -1
        else:
            _, key, value = op
            if key in data:
                order.remove(key)
            elif len(data) == capacity:
                evicted = order.pop()
                del data[evicted]
            data[key] = value
            order.insert(0, key)
        steps.append({"op": list(op), "result": result, "evicted": evicted, "order": list(order)})
    return steps


def copy_random_trace(random_to):
    """random_to[i] is the index node i's random pointer targets, or -1. Pass one makes a copy per node; pass two wires copies through the original-to-copy map."""
    count = len(random_to)
    wires = [
        {"node": i, "next": i + 1 if i + 1 < count else None, "random": random_to[i] if random_to[i] != -1 else None}
        for i in range(count)
    ]
    return {"copies": list(range(count)), "wires": wires}


def freq_stack_trace(ops):
    """Each op is ["push", value] or ["pop"]; levels[k] is the stack of values whose count reached k + 1, lowest level first."""
    counts = {}
    levels = {}
    steps = []
    for op in ops:
        popped = None
        if op[0] == "push":
            value = op[1]
            counts[value] = counts.get(value, 0) + 1
            levels.setdefault(counts[value], []).append(value)
        else:
            top = max(levels)
            popped = levels[top].pop()
            if not levels[top]:
                del levels[top]
            counts[popped] -= 1
        steps.append({
            "op": list(op),
            "popped": popped,
            "levels": [list(levels[k]) for k in sorted(levels)],
            "counts": {k: v for k, v in counts.items() if v},
        })
    return steps


def tree_orders(tree):
    """A tree is [value, left, right] with None for a missing child."""
    orders = {"preorder": [], "inorder": [], "postorder": []}

    def walk(node):
        if node is None:
            return
        orders["preorder"].append(node[0])
        walk(node[1])
        orders["inorder"].append(node[0])
        walk(node[2])
        orders["postorder"].append(node[0])

    walk(tree)
    return orders


def tree_layout(tree):
    """Nodes in preorder with their depth, inorder column and 1-based visit rank in each traversal; edges join parent and child indices."""
    nodes = []
    edges = []
    ranks = {"pre": 0, "in": 0, "post": 0}

    def walk(node, depth):
        if node is None:
            return None
        entry = {"value": node[0], "depth": depth}
        nodes.append(entry)
        index = len(nodes) - 1
        ranks["pre"] += 1
        entry["pre"] = ranks["pre"]
        left = walk(node[1], depth + 1)
        ranks["in"] += 1
        entry["in"] = ranks["in"]
        entry["x"] = ranks["in"] - 1
        right = walk(node[2], depth + 1)
        ranks["post"] += 1
        entry["post"] = ranks["post"]
        for child in (left, right):
            if child is not None:
                edges.append([index, child])
        return index

    walk(tree, 0)
    return {"nodes": nodes, "edges": edges, "levels": max(n["depth"] for n in nodes) + 1}


def tree_height_trace(tree):
    """Postorder: each node returns its height in nodes, and the longest path through it has left + right edges."""
    steps = []
    best = 0

    def height(node):
        nonlocal best
        if node is None:
            return 0
        left = height(node[1])
        right = height(node[2])
        best = max(best, left + right)
        steps.append({"node": node[0], "left": left, "right": right, "height": 1 + max(left, right), "through": left + right})
        return 1 + max(left, right)

    depth = height(tree)
    return {"steps": steps, "depth": depth, "diameter": best}


def max_path_sum_trace(tree):
    """Each node returns the best sum of a path that starts at it and goes down; the answer may bend through the node."""
    steps = []
    best = None

    def gain(node):
        nonlocal best
        if node is None:
            return 0
        left = max(0, gain(node[1]))
        right = max(0, gain(node[2]))
        through = node[0] + left + right
        best = through if best is None else max(best, through)
        steps.append({"node": node[0], "left": left, "right": right, "through": through, "returns": node[0] + max(left, right)})
        return node[0] + max(left, right)

    gain(tree)
    return {"steps": steps, "best": best}


def tree_bfs_info(tree):
    """Level-order facts for one tree: levels, the order a queue visits nodes, right-side view, zigzag, and level widths measured by heap-style positions (children of position i sit at 2i and 2i+1)."""
    levels, widths = [], []
    frontier = [(tree, 0)]
    while frontier:
        levels.append([node[0] for node, _ in frontier])
        widths.append(frontier[-1][1] - frontier[0][1] + 1)
        nxt = []
        for node, pos in frontier:
            if node[1] is not None:
                nxt.append((node[1], 2 * pos))
            if node[2] is not None:
                nxt.append((node[2], 2 * pos + 1))
        frontier = nxt
    return {
        "levels": levels,
        "order": [v for level in levels for v in level],
        "right_view": [level[-1] for level in levels],
        "zigzag": [level[::-1] if i % 2 else level for i, level in enumerate(levels)],
        "widths": widths,
        "max_width": max(widths),
    }


def bst_validate_trace(tree):
    """Preorder walk that passes the open interval (low, high) every value must fall in; stops at the first violation."""
    steps = []

    def walk(node, low, high):
        if node is None:
            return True
        ok = (low is None or node[0] > low) and (high is None or node[0] < high)
        steps.append({"node": node[0], "low": low, "high": high, "ok": ok})
        return ok and walk(node[1], low, node[0]) and walk(node[2], node[0], high)

    valid = walk(tree, None, None)
    return {"steps": steps, "valid": valid}


def bst_kth_smallest(tree, k):
    """Inorder walk that stops as soon as the kth value is reached; reports the values it visited."""
    visited = []

    def walk(node):
        if node is None or len(visited) == k:
            return
        walk(node[1])
        if len(visited) < k:
            visited.append(node[0])
        walk(node[2])

    walk(tree)
    return {"value": visited[-1] if len(visited) == k else None, "visited": visited}


def bst_lca_path(tree, p, q):
    """Walk down from the root; the first node between p and q (inclusive) is the lowest common ancestor."""
    path = []
    node = tree
    while node is not None:
        path.append(node[0])
        if p < node[0] and q < node[0]:
            node = node[1]
        elif p > node[0] and q > node[0]:
            node = node[2]
        else:
            return {"path": path, "ancestor": node[0]}
    return {"path": path, "ancestor": None}


def bst_delete(tree, key):
    """Delete key from a [value, left, right] search tree; a node with two children takes its inorder successor's value."""
    if tree is None:
        return None
    value, left, right = tree
    if key < value:
        return [value, bst_delete(left, key), right]
    if key > value:
        return [value, left, bst_delete(right, key)]
    if left is None:
        return right
    if right is None:
        return left
    successor = right
    while successor[1] is not None:
        successor = successor[1]
    return [successor[0], left, bst_delete(right, successor[0])]


def build_from_traversals(preorder, inorder):
    """Rebuild a tree of distinct values; each step records the root taken from preorder and the inorder slices left and right of it."""
    position = {value: i for i, value in enumerate(inorder)}
    steps = []
    cursor = 0

    def build(lo, hi):
        nonlocal cursor
        if lo > hi:
            return None
        root = preorder[cursor]
        cursor += 1
        mid = position[root]
        steps.append({"root": root, "left": inorder[lo:mid], "right": inorder[mid + 1:hi + 1]})
        left = build(lo, mid - 1)
        right = build(mid + 1, hi)
        return [root, left, right]

    return {"tree": build(0, len(inorder) - 1), "steps": steps}


def tree_serialize(tree):
    """Preorder tokens with "#" for every missing child."""
    tokens = []

    def walk(node):
        if node is None:
            tokens.append("#")
            return
        tokens.append(str(node[0]))
        walk(node[1])
        walk(node[2])

    walk(tree)
    return tokens


def tree_deserialize(tokens):
    stream = iter(tokens)

    def build():
        token = next(stream)
        if token == "#":
            return None
        return [int(token), build(), build()]

    return build()


def sorted_array_to_tree(nums):
    """The middle element becomes the root, so both halves differ in size by at most one."""
    if not nums:
        return None
    mid = len(nums) // 2
    return [nums[mid], sorted_array_to_tree(nums[:mid]), sorted_array_to_tree(nums[mid + 1:])]


def _trie_nodes(words):
    """Flat trie: node 0 is the root; each node keeps its character, parent, depth, children by character and whether a word ends there."""
    nodes = [{"char": "", "parent": None, "depth": 0, "kids": {}, "end": False}]
    for word in words:
        at = 0
        for ch in word:
            if ch not in nodes[at]["kids"]:
                nodes.append({"char": ch, "parent": at, "depth": nodes[at]["depth"] + 1, "kids": {}, "end": False})
                nodes[at]["kids"][ch] = len(nodes) - 1
            at = nodes[at]["kids"][ch]
        nodes[at]["end"] = True
    return nodes


def trie_layout(words):
    """Nodes with a column (leaves take consecutive columns, parents centre over their children) and the edges between them."""
    nodes = _trie_nodes(words)
    next_column = 0

    def place(at):
        nonlocal next_column
        kids = [nodes[at]["kids"][ch] for ch in sorted(nodes[at]["kids"])]
        if not kids:
            nodes[at]["x"] = float(next_column)
            next_column += 1
            return
        for kid in kids:
            place(kid)
        nodes[at]["x"] = (nodes[kids[0]]["x"] + nodes[kids[-1]]["x"]) / 2

    place(0)
    edges = [[n["parent"], i] for i, n in enumerate(nodes) if n["parent"] is not None]
    return {
        "nodes": [{"char": n["char"], "depth": n["depth"], "x": n["x"], "end": n["end"]} for n in nodes],
        "edges": edges,
        "columns": next_column,
        "levels": max(n["depth"] for n in nodes) + 1,
        "letters": sum(len(w) for w in words),
    }


def trie_lookup(words, query):
    """Walk the query down the trie: how many characters matched, whether the query is a stored word, and whether it is a prefix."""
    nodes = _trie_nodes(words)
    at = 0
    matched = 0
    for ch in query:
        if ch not in nodes[at]["kids"]:
            break
        at = nodes[at]["kids"][ch]
        matched += 1
    complete = matched == len(query)
    return {"matched": matched, "is_word": complete and nodes[at]["end"], "is_prefix": complete}


def trie_words_under(words, prefix):
    """Every stored word that starts with prefix, found by walking to the prefix node and collecting below it."""
    nodes = _trie_nodes(words)
    at = 0
    for ch in prefix:
        if ch not in nodes[at]["kids"]:
            return []
        at = nodes[at]["kids"][ch]
    found = []

    def collect(node, text):
        if nodes[node]["end"]:
            found.append(text)
        for ch in sorted(nodes[node]["kids"]):
            collect(nodes[node]["kids"][ch], text + ch)

    collect(at, prefix)
    return found


def trie_wildcard_trace(words, pattern):
    """Search where "." matches any one letter; counts the trie nodes entered, which is what a dot costs."""
    nodes = _trie_nodes(words)
    visited = 0

    def search(at, i):
        nonlocal visited
        if i == len(pattern):
            return nodes[at]["end"]
        if pattern[i] == ".":
            candidates = list(nodes[at]["kids"].values())
        elif pattern[i] in nodes[at]["kids"]:
            candidates = [nodes[at]["kids"][pattern[i]]]
        else:
            candidates = []
        for kid in candidates:
            visited += 1
            if search(kid, i + 1):
                return True
        return False

    return {"found": search(0, 0), "visited": visited}


def _sift_up(heap, i):
    swaps = 0
    while i > 0 and heap[(i - 1) // 2] > heap[i]:
        parent = (i - 1) // 2
        heap[parent], heap[i] = heap[i], heap[parent]
        i = parent
        swaps += 1
    return swaps


def _sift_down(heap, i, size):
    swaps = 0
    while True:
        smallest = i
        for child in (2 * i + 1, 2 * i + 2):
            if child < size and heap[child] < heap[smallest]:
                smallest = child
        if smallest == i:
            return swaps
        heap[i], heap[smallest] = heap[smallest], heap[i]
        i = smallest
        swaps += 1


def heap_build_trace(values):
    """Push values one at a time into a min-heap array, recording the array and the swaps each push needed."""
    heap = []
    steps = []
    for value in values:
        heap.append(value)
        swaps = _sift_up(heap, len(heap) - 1)
        steps.append({"value": value, "heap": list(heap), "swaps": swaps})
    return {"steps": steps, "heap": heap, "swaps": sum(s["swaps"] for s in steps)}


def heap_pop_trace(heap):
    """Pop the minimum: move the last item to the root, then sift it down."""
    heap = list(heap)
    smallest = heap[0]
    last = heap.pop()
    moved = last
    swaps = 0
    if heap:
        heap[0] = last
        swaps = _sift_down(heap, 0, len(heap))
    return {"popped": smallest, "moved": moved, "heap": heap, "swaps": swaps}


def heapify_compare(values):
    """Swaps used by bottom-up heapify against pushing the same values one by one."""
    heap = list(values)
    swaps = 0
    for i in range(len(heap) // 2 - 1, -1, -1):
        swaps += _sift_down(heap, i, len(heap))
    return {"heap": heap, "heapify_swaps": swaps, "push_swaps": heap_build_trace(values)["swaps"]}


def heap_layout(heap):
    """Array index i sits on level floor(log2(i + 1)); slots on each level are spread across the widest level."""
    levels = (len(heap)).bit_length()
    nodes = []
    for i, value in enumerate(heap):
        depth = (i + 1).bit_length() - 1
        slot = i + 1 - (1 << depth)
        span = 1 << depth
        nodes.append({"value": value, "depth": depth, "x": (slot + 0.5) / span * (1 << (levels - 1))})
    edges = [[(i - 1) // 2, i] for i in range(1, len(heap))]
    return {"nodes": nodes, "edges": edges, "levels": levels, "columns": 1 << (levels - 1)}


def last_stone_trace(stones):
    """Smash the two heaviest stones until at most one is left; each round pops two and may push their difference."""
    heap = [-s for s in stones]
    heapq.heapify(heap)
    rounds = []
    while len(heap) > 1:
        first = -heapq.heappop(heap)
        second = -heapq.heappop(heap)
        rest = first - second
        if rest:
            heapq.heappush(heap, -rest)
        rounds.append({"first": first, "second": second, "rest": rest, "left": sorted((-h for h in heap), reverse=True)})
    return {"rounds": rounds, "last": -heap[0] if heap else 0}


def top_k_largest_trace(values, k):
    """Keep a min-heap of the k largest values so far: the root is the bar a newcomer must beat."""
    heap = []
    steps = []
    for value in values:
        if len(heap) < k:
            heapq.heappush(heap, value)
            action = "fill"
        elif value > heap[0]:
            evicted = heapq.heapreplace(heap, value)
            action = f"replace {evicted}"
        else:
            action = "skip"
        steps.append({"value": value, "action": action, "bar": heap[0], "kept": sorted(heap, reverse=True)})
    return {"steps": steps, "answer": sorted(heap, reverse=True), "kth": heap[0]}


def top_k_frequent_trace(words, k):
    """Count, then keep the k best (count, word) pairs; ties go to the alphabetically earlier word."""
    counts = {}
    for word in words:
        counts[word] = counts.get(word, 0) + 1
    ranked = heapq.nsmallest(k, counts, key=lambda w: (-counts[w], w))
    return {"counts": counts, "answer": ranked, "distinct": len(counts)}


def closest_points_trace(points, k):
    """Squared distances are enough to rank by closeness; a max-heap of size k (negated) holds the closest so far."""
    heap = []
    steps = []
    for x, y in points:
        d = x * x + y * y
        if len(heap) < k:
            heapq.heappush(heap, (-d, x, y))
            action = "fill"
        elif d < -heap[0][0]:
            heapq.heapreplace(heap, (-d, x, y))
            action = "replace"
        else:
            action = "skip"
        steps.append({"point": [x, y], "dist2": d, "action": action, "worst": -heap[0][0]})
    return {"steps": steps, "answer": sorted([x, y] for _, x, y in heap)}


def merge_k_trace(lists):
    """Pop the smallest head, push its successor: the heap never holds more than one entry per list."""
    heap = [(seq[0], i, 0) for i, seq in enumerate(lists) if seq]
    heapq.heapify(heap)
    steps = []
    merged = []
    peak = len(heap)
    while heap:
        value, i, j = heapq.heappop(heap)
        merged.append(value)
        if j + 1 < len(lists[i]):
            heapq.heappush(heap, (lists[i][j + 1], i, j + 1))
        peak = max(peak, len(heap))
        steps.append({"value": value, "list": i, "size": len(heap), "heads": sorted(h[0] for h in heap)})
    return {"steps": steps, "merged": merged, "peak": peak}


def merge_strategy_costs(sizes):
    """Element moves for folding lists in one by one, merging pairs in rounds, and the heap (n items, ceil(log2 k) levels)."""
    n = sum(sizes)
    running = 0
    sequential = 0
    for index, size in enumerate(sizes):
        running += size
        if index:
            sequential += running
    rounds = 0
    level = list(sizes)
    pairwise = 0
    while len(level) > 1:
        rounds += 1
        level = [sum(level[i:i + 2]) for i in range(0, len(level), 2)]
        pairwise += n
    return {"n": n, "sequential": sequential, "pairwise": pairwise, "rounds": rounds, "heap": n * max(1, math.ceil(math.log2(len(sizes))))}


def smallest_range_trace(lists):
    """Keep one head per list in a min-heap plus the running maximum; the window [min, max] always touches every list."""
    heap = [(seq[0], i, 0) for i, seq in enumerate(lists)]
    heapq.heapify(heap)
    high = max(h[0] for h in heap)
    best = (heap[0][0], high)
    steps = []
    while True:
        low, i, j = heap[0]
        if high - low < best[1] - best[0]:
            best = (low, high)
        steps.append({"low": low, "high": high, "best": list(best)})
        if j + 1 == len(lists[i]):
            break
        nxt = lists[i][j + 1]
        heapq.heapreplace(heap, (nxt, i, j + 1))
        high = max(high, nxt)
    return {"steps": steps, "range": list(best)}


def running_median_trace(stream):
    """The lower half lives in a max-heap (stored negated), the upper half in a min-heap; sizes differ by at most one, lower side larger."""
    lower, upper = [], []
    steps = []
    for value in stream:
        heapq.heappush(lower, -value)
        heapq.heappush(upper, -heapq.heappop(lower))
        if len(upper) > len(lower):
            heapq.heappush(lower, -heapq.heappop(upper))
        median = -lower[0] if len(lower) > len(upper) else (-lower[0] + upper[0]) / 2
        steps.append({"value": value, "lower": sorted((-x for x in lower), reverse=True), "upper": sorted(upper), "median": median})
    return {"steps": steps, "median": steps[-1]["median"] if steps else None}


def ipo_trace(rounds, wealth, profits, capital):
    """Sort by capital, unlock every project the current wealth covers into a profit max-heap, take the best one each round."""
    projects = sorted(zip(capital, profits))
    available = []
    index = 0
    steps = []
    for number in range(1, rounds + 1):
        before = wealth
        unlocked = []
        while index < len(projects) and projects[index][0] <= wealth:
            heapq.heappush(available, -projects[index][1])
            unlocked.append(projects[index][1])
            index += 1
        if not available:
            break
        wealth += -heapq.heappop(available)
        steps.append({"round": number, "before": before, "unlocked": unlocked, "picked": wealth - before, "after": wealth})
    return {"steps": steps, "wealth": wealth}


def quickselect_trace(values, target):
    """Lomuto partition around the last item of the live range, then keep only the side that holds sorted index `target`."""
    a = list(values)
    lo, hi = 0, len(a) - 1
    rounds = []
    comparisons = 0
    while lo < hi:
        pivot = a[hi]
        boundary = lo
        for j in range(lo, hi):
            comparisons += 1
            if a[j] < pivot:
                a[boundary], a[j] = a[j], a[boundary]
                boundary += 1
        a[boundary], a[hi] = a[hi], a[boundary]
        rounds.append({"lo": lo, "hi": hi, "pivot": pivot, "index": boundary, "array": list(a)})
        if boundary == target:
            return {"answer": a[boundary], "rounds": rounds, "comparisons": comparisons}
        if target < boundary:
            hi = boundary - 1
        else:
            lo = boundary + 1
    return {"answer": a[target], "rounds": rounds, "comparisons": comparisons}


def kth_largest_target(length, k):
    """Index of the k-th largest in ascending order."""
    return length - k


def backtrack_tree(items, mode):
    """Decision tree of the choose-explore-unchoose search over `items`; mode is "subsets" or "permutations". Leaves get consecutive columns and parents sit above the mean of their children."""
    n = len(items)
    nodes = []
    leaves = [0]

    def build(path, parent):
        index = len(nodes)
        entry = {"path": [items[i] for i in path], "depth": len(path), "parent": parent, "x": 0.0}
        nodes.append(entry)
        if mode == "subsets":
            options = range(path[-1] + 1 if path else 0, n)
        else:
            options = [i for i in range(n) if i not in path]
        kids = [build(path + [i], index) for i in options]
        if kids:
            entry["x"] = sum(nodes[k]["x"] for k in kids) / len(kids)
        else:
            entry["x"] = float(leaves[0])
            leaves[0] += 1
        entry["leaf"] = not kids
        return index

    build([], None)
    return {"nodes": nodes, "levels": max(node["depth"] for node in nodes) + 1, "columns": leaves[0]}


def subsets_of(nums):
    """Every subset by choose-explore-unchoose, in the order the search records them, with the number of calls made."""
    results = []
    calls = [0]
    path = []

    def explore(start):
        calls[0] += 1
        results.append(list(path))
        for i in range(start, len(nums)):
            path.append(nums[i])
            explore(i + 1)
            path.pop()

    explore(0)
    return {"results": results, "calls": calls[0]}


def permutations_of(nums):
    results = []
    calls = [0]
    path = []
    used = [False] * len(nums)

    def explore():
        calls[0] += 1
        if len(path) == len(nums):
            results.append(list(path))
            return
        for i in range(len(nums)):
            if used[i]:
                continue
            used[i] = True
            path.append(nums[i])
            explore()
            path.pop()
            used[i] = False

    explore()
    return {"results": results, "calls": calls[0]}


def subsets_with_duplicates(nums, dedupe=True):
    """Subsets of a multiset; sorting plus skipping a value equal to its left sibling at the same depth removes repeats, and `skipped` counts those cuts."""
    nums = sorted(nums)
    results = []
    skipped = [0]
    path = []

    def explore(start):
        results.append(list(path))
        for i in range(start, len(nums)):
            if dedupe and i > start and nums[i] == nums[i - 1]:
                skipped[0] += 1
                continue
            path.append(nums[i])
            explore(i + 1)
            path.pop()

    explore(0)
    return {"results": results, "skipped": skipped[0]}


def combinations_of(n, k, prune=True):
    """k-subsets of 1..n; with pruning the loop stops once too few numbers remain to fill the path. Returns the results and the call count."""
    results = []
    calls = [0]
    path = []

    def explore(start):
        calls[0] += 1
        if len(path) == k:
            results.append(list(path))
            return
        last = n - (k - len(path)) + 1 if prune else n
        for value in range(start, last + 1):
            path.append(value)
            explore(value + 1)
            path.pop()

    explore(1)
    return {"results": results, "calls": calls[0]}


def parentheses_of(n):
    """Well-formed strings of n pairs, built by adding '(' while any remain and ')' only while it closes an open one."""
    results = []
    calls = [0]

    def explore(text, opened, closed):
        calls[0] += 1
        if len(text) == 2 * n:
            results.append(text)
            return
        if opened < n:
            explore(text + "(", opened + 1, closed)
        if closed < opened:
            explore(text + ")", opened, closed + 1)

    explore("", 0, 0)
    return {"results": results, "calls": calls[0]}


def combination_sum_of(candidates, target, reuse=True, prune=True):
    """Combinations summing to target by backtracking over sorted candidates. `reuse` lets an item repeat (Combination Sum); without it equal values are skipped among siblings (Combination Sum II). `prune` stops a loop at the first candidate that overshoots."""
    nums = sorted(candidates)
    results = []
    calls = [0]
    tested = [0]
    path = []

    def explore(start, remaining):
        calls[0] += 1
        if remaining == 0:
            results.append(list(path))
            return
        for i in range(start, len(nums)):
            tested[0] += 1
            if not reuse and i > start and nums[i] == nums[i - 1]:
                continue
            if nums[i] > remaining:
                if prune:
                    break
                continue
            path.append(nums[i])
            explore(i if reuse else i + 1, remaining - nums[i])
            path.pop()

    explore(0, target)
    return {"results": results, "calls": calls[0], "tested": tested[0]}


def n_queens_of(n):
    """All N-Queens solutions as column-per-row lists, plus the placement tree (path, depth, parent, layout column) of every safe prefix and the total number of squares tried."""
    solutions = []
    nodes = []
    leaves = [0]
    tried = [0]
    cols = set()
    diag = set()
    anti = set()
    path = []

    def explore(row, parent):
        index = len(nodes)
        entry = {"path": list(path), "depth": row, "parent": parent, "x": 0.0}
        nodes.append(entry)
        kids = []
        if row == n:
            solutions.append(list(path))
        else:
            for col in range(n):
                tried[0] += 1
                if col in cols or row - col in diag or row + col in anti:
                    continue
                cols.add(col)
                diag.add(row - col)
                anti.add(row + col)
                path.append(col)
                kids.append(explore(row + 1, index))
                path.pop()
                cols.remove(col)
                diag.remove(row - col)
                anti.remove(row + col)
        if kids:
            entry["x"] = sum(nodes[k]["x"] for k in kids) / len(kids)
        else:
            entry["x"] = float(leaves[0])
            leaves[0] += 1
        entry["solution"] = row == n
        return index

    explore(0, None)
    return {"solutions": solutions, "nodes": nodes, "columns": leaves[0], "tried": tried[0]}


def word_search_of(board, word):
    """Depth-first search for `word` on a grid, marking cells while they are on the path. Returns whether it was found, the cell path of the first match, and the call count."""
    grid = [list(row) for row in board]
    rows, cols = len(grid), len(grid[0])
    calls = [0]
    path = []

    def explore(r, c, i):
        calls[0] += 1
        if grid[r][c] != word[i]:
            return False
        path.append((r, c))
        if i == len(word) - 1:
            return True
        saved = grid[r][c]
        grid[r][c] = "#"
        for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
                if explore(nr, nc, i + 1):
                    grid[r][c] = saved
                    return True
        grid[r][c] = saved
        path.pop()
        return False

    for r in range(rows):
        for c in range(cols):
            path.clear()
            if explore(r, c, 0):
                return {"found": True, "path": list(path), "calls": calls[0]}
    return {"found": False, "path": [], "calls": calls[0]}


def palindrome_partitions_of(text):
    """Every way to cut `text` into palindromes, extending a prefix only when the piece it adds is a palindrome. Returns the partitions and the call count."""
    results = []
    calls = [0]
    path = []

    def explore(start):
        calls[0] += 1
        if start == len(text):
            results.append(list(path))
            return
        for end in range(start + 1, len(text) + 1):
            piece = text[start:end]
            if piece == piece[::-1]:
                path.append(piece)
                explore(end)
                path.pop()

    explore(0)
    return {"results": results, "calls": calls[0]}


def adjacency_list(node_count, edges, directed=False):
    adj = {node: [] for node in range(node_count)}
    for a, b in edges:
        adj[a].append(b)
        if not directed:
            adj[b].append(a)
    for node in adj:
        adj[node].sort()
    return adj


def graph_walks(adj, start):
    """Depth-first (recursive, preorder) and breadth-first visit orders from `start`, plus BFS distances and layers."""
    dfs_order = []
    seen = {start}

    def dfs(node):
        dfs_order.append(node)
        for nxt in adj[node]:
            if nxt not in seen:
                seen.add(nxt)
                dfs(nxt)

    dfs(start)
    distance = {start: 0}
    queue = [start]
    head = 0
    while head < len(queue):
        node = queue[head]
        head += 1
        for nxt in adj[node]:
            if nxt not in distance:
                distance[nxt] = distance[node] + 1
                queue.append(nxt)
    layers = [[node for node in queue if distance[node] == d] for d in range(max(distance.values()) + 1)]
    return {"dfs": dfs_order, "bfs": queue, "distance": distance, "layers": layers}


def connected_components_of(adj):
    """Components in order of their smallest node, each listed in DFS discovery order."""
    seen = set()
    components = []
    for root in sorted(adj):
        if root in seen:
            continue
        stack = [root]
        seen.add(root)
        order = []
        while stack:
            node = stack.pop()
            order.append(node)
            for nxt in reversed(adj[node]):
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        components.append(order)
    return components


def directed_cycle_of(adj):
    """Finds a cycle in a directed graph with three-colour DFS; returns it as a node list that starts and ends on the same node, or None."""
    state = {node: 0 for node in adj}
    stack = []

    def dfs(node):
        state[node] = 1
        stack.append(node)
        for nxt in adj[node]:
            if state[nxt] == 1:
                return stack[stack.index(nxt):] + [nxt]
            if state[nxt] == 0:
                found = dfs(nxt)
                if found:
                    return found
        stack.pop()
        state[node] = 2
        return None

    for node in sorted(adj):
        if state[node] == 0:
            found = dfs(node)
            if found:
                return found
    return None


def word_ladder_of(begin, end, words):
    """Shortest transformation sequence by BFS over words that differ in one letter, grouping words by wildcard pattern. Every word after `begin`, `end` included, must come from `words`. Returns the sequence (or None) and how many words were dequeued."""
    buckets = {}
    for word in set(words) | {begin}:
        for i in range(len(word)):
            buckets.setdefault(word[:i] + "*" + word[i + 1:], []).append(word)
    parent = {begin: None}
    queue = [begin]
    head = 0
    while head < len(queue):
        word = queue[head]
        head += 1
        if word == end:
            break
        for i in range(len(word)):
            for nxt in buckets[word[:i] + "*" + word[i + 1:]]:
                if nxt not in parent:
                    parent[nxt] = word
                    queue.append(nxt)
    if end not in parent:
        return {"path": None, "dequeued": head}
    path = []
    node = end
    while node is not None:
        path.append(node)
        node = parent[node]
    return {"path": path[::-1], "dequeued": head}


def clone_graph_of(adj, start):
    """Copies the component of `start` with fresh ids assigned in discovery order. Returns the copy's adjacency and the old-to-new id map."""
    new_id = {start: 0}
    order = [start]
    head = 0
    while head < len(order):
        node = order[head]
        head += 1
        for nxt in adj[node]:
            if nxt not in new_id:
                new_id[nxt] = len(new_id)
                order.append(nxt)
    copy = {new_id[node]: [new_id[nxt] for nxt in adj[node]] for node in order}
    return {"adj": copy, "ids": new_id}


GRID_STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def grid_islands_of(grid):
    """Labels 4-connected groups of '1' cells with flood fill. Returns labels (-1 for water), the area of each island in discovery order, and the total perimeter of all land."""
    rows, cols = len(grid), len(grid[0])
    labels = [[-1] * cols for _ in range(rows)]
    areas = []
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "1" or labels[r][c] != -1:
                continue
            label = len(areas)
            labels[r][c] = label
            stack = [(r, c)]
            area = 0
            while stack:
                cr, cc = stack.pop()
                area += 1
                for dr, dc in GRID_STEPS:
                    nr, nc = cr + dr, cc + dc
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "1" and labels[nr][nc] == -1:
                        labels[nr][nc] = label
                        stack.append((nr, nc))
            areas.append(area)
    perimeter = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "1":
                for dr, dc in GRID_STEPS:
                    nr, nc = r + dr, c + dc
                    if not (0 <= nr < rows and 0 <= nc < cols) or grid[nr][nc] != "1":
                        perimeter += 1
    return {"labels": labels, "areas": areas, "perimeter": perimeter}


def grid_distance_from_zeros(grid):
    """Multi-source BFS: every '0' starts in the queue at distance 0; returns the distance from each cell to its nearest '0' and the number of cells enqueued."""
    rows, cols = len(grid), len(grid[0])
    dist = [[-1] * cols for _ in range(rows)]
    queue = []
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "0":
                dist[r][c] = 0
                queue.append((r, c))
    head = 0
    while head < len(queue):
        r, c = queue[head]
        head += 1
        for dr, dc in GRID_STEPS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and dist[nr][nc] == -1:
                dist[nr][nc] = dist[r][c] + 1
                queue.append((nr, nc))
    return {"dist": dist, "enqueued": len(queue)}


def rotting_minutes_of(grid):
    """Minutes until no fresh ('1') cell remains when each rotten ('2') cell infects its neighbors every minute, or -1 if some fresh cell is unreachable."""
    rows, cols = len(grid), len(grid[0])
    cells = [list(row) for row in grid]
    frontier = [(r, c) for r in range(rows) for c in range(cols) if cells[r][c] == "2"]
    fresh = sum(row.count("1") for row in cells)
    minutes = 0
    while frontier and fresh:
        nxt = []
        for r, c in frontier:
            for dr, dc in GRID_STEPS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and cells[nr][nc] == "1":
                    cells[nr][nc] = "2"
                    fresh -= 1
                    nxt.append((nr, nc))
        frontier = nxt
        minutes += 1
    return -1 if fresh else minutes


def flood_fill_of(grid, row, col, color):
    """Recolors the 4-connected region containing (row, col) and returns the new grid and how many cells changed."""
    old = grid[row][col]
    out = [list(line) for line in grid]
    if old == color:
        return {"grid": ["".join(line) for line in out], "changed": 0}
    stack = [(row, col)]
    out[row][col] = color
    changed = 0
    while stack:
        r, c = stack.pop()
        changed += 1
        for dr, dc in GRID_STEPS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < len(out) and 0 <= nc < len(out[0]) and out[nr][nc] == old:
                out[nr][nc] = color
                stack.append((nr, nc))
    return {"grid": ["".join(line) for line in out], "changed": changed}


def pacific_atlantic_of(heights):
    """Cells whose water can reach both oceans, found by searching uphill from each ocean's border instead of downhill from every cell."""
    rows, cols = len(heights), len(heights[0])

    def reach(starts):
        seen = set(starts)
        stack = list(starts)
        while stack:
            r, c = stack.pop()
            for dr, dc in GRID_STEPS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen and heights[nr][nc] >= heights[r][c]:
                    seen.add((nr, nc))
                    stack.append((nr, nc))
        return seen

    pacific = reach([(0, c) for c in range(cols)] + [(r, 0) for r in range(1, rows)])
    atlantic = reach([(rows - 1, c) for c in range(cols)] + [(r, cols - 1) for r in range(rows - 1)])
    return {"pacific": pacific, "atlantic": atlantic, "both": sorted(pacific & atlantic)}


def kahn_order_of(node_count, edges):
    """Kahn's algorithm. Returns the order produced, the rounds (nodes whose last prerequisite finished in the same round) and the nodes left over, which are non-empty exactly when the graph has a cycle."""
    adj = adjacency_list(node_count, edges, directed=True)
    indegree = {node: 0 for node in adj}
    for _, b in edges:
        indegree[b] += 1
    ready = [node for node in sorted(adj) if indegree[node] == 0]
    order = []
    rounds = []
    while ready:
        rounds.append(ready)
        order.extend(ready)
        following = []
        for node in ready:
            for nxt in adj[node]:
                indegree[nxt] -= 1
                if indegree[nxt] == 0:
                    following.append(nxt)
        ready = following
    return {"order": order, "rounds": rounds, "stuck": sorted(set(adj) - set(order)), "indegree": {node: sum(1 for _, b in edges if b == node) for node in sorted(adj)}}


def dfs_topological_order_of(node_count, edges):
    """Reverse DFS finishing order; returns None when a cycle is found."""
    adj = adjacency_list(node_count, edges, directed=True)
    state = {node: 0 for node in adj}
    finished = []

    def visit(node):
        state[node] = 1
        for nxt in adj[node]:
            if state[nxt] == 1:
                return False
            if state[nxt] == 0 and not visit(nxt):
                return False
        state[node] = 2
        finished.append(node)
        return True

    for node in sorted(adj):
        if state[node] == 0 and not visit(node):
            return None
    return finished[::-1]


def alien_order_of(words):
    """Letter order implied by a dictionary-sorted word list. Each adjacent pair gives at most one edge (its first differing letters). Returns the edges, the order ('' if impossible) and why."""
    letters = sorted({ch for word in words for ch in word})
    edges = []
    for first, second in zip(words, words[1:]):
        for a, b in zip(first, second):
            if a != b:
                if (a, b) not in edges:
                    edges.append((a, b))
                break
        else:
            if len(first) > len(second):
                return {"edges": edges, "order": "", "why": "prefix"}
    index = {ch: i for i, ch in enumerate(letters)}
    result = kahn_order_of(len(letters), [(index[a], index[b]) for a, b in edges])
    if result["stuck"]:
        return {"edges": edges, "order": "", "why": "cycle"}
    return {"edges": edges, "order": "".join(letters[i] for i in result["order"]), "why": None}


def min_height_roots_of(node_count, edges):
    """Roots giving the shortest rooted tree, found by peeling leaves round by round. Returns the roots and the number of rounds peeled."""
    if node_count == 1:
        return {"roots": [0], "rounds": 0}
    adj = adjacency_list(node_count, edges)
    degree = {node: len(adj[node]) for node in adj}
    leaves = [node for node in sorted(adj) if degree[node] == 1]
    remaining = node_count
    rounds = 0
    while remaining > 2:
        remaining -= len(leaves)
        following = []
        for leaf in leaves:
            for nxt in adj[leaf]:
                degree[nxt] -= 1
                if degree[nxt] == 1:
                    following.append(nxt)
        leaves = following
        rounds += 1
    return {"roots": sorted(leaves), "rounds": rounds}


def union_find_trace(node_count, edges, by_size=True, compress=True):
    """Runs union-find over `edges` in order. Returns, per edge, whether it merged two sets, plus the final parent array, the component count, the first redundant edge, the deepest chain a find had to walk and the total parent hops."""
    parent = list(range(node_count))
    size = [1] * node_count
    hops = [0]
    deepest = [0]

    def find(x):
        root = x
        walked = 0
        while parent[root] != root:
            root = parent[root]
            walked += 1
        hops[0] += walked
        deepest[0] = max(deepest[0], walked)
        if compress:
            while parent[x] != root:
                parent[x], x = root, parent[x]
        return root

    merged = []
    components = node_count
    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra == rb:
            merged.append(False)
            continue
        if by_size and size[ra] < size[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        size[ra] += size[rb]
        components -= 1
        merged.append(True)
    redundant = next((edge for edge, did in zip(edges, merged) if not did), None)
    return {"merged": merged, "parent": parent, "components": components, "redundant": redundant, "deepest": deepest[0], "hops": hops[0]}


def forest_layout_of(parent):
    """Depth and left-to-right slot of each node in a parent-pointer forest, for drawing."""
    def depth(node):
        steps = 0
        while parent[node] != node:
            node = parent[node]
            steps += 1
        return steps

    slots = {}
    layout = {}
    for node in range(len(parent)):
        d = depth(node)
        layout[node] = (d, slots.get(d, 0))
        slots[d] = slots.get(d, 0) + 1
    return layout


def is_valid_tree_of(node_count, edges):
    """A graph is a tree exactly when it has n - 1 edges and none of them closes a cycle."""
    if len(edges) != node_count - 1:
        return False
    return union_find_trace(node_count, edges)["components"] == 1


def accounts_merge_of(accounts):
    """Merges accounts that share an email. Each account is [name, email, ...]; returns [name, sorted emails...] lists ordered by their first email."""
    parent = {}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    owner = {}
    for name, *emails in accounts:
        for email in emails:
            parent.setdefault(email, email)
            owner[email] = name
        for email in emails[1:]:
            ra, rb = find(emails[0]), find(email)
            if ra != rb:
                parent[rb] = ra
    groups = {}
    for email in parent:
        groups.setdefault(find(email), []).append(email)
    merged = [[owner[root]] + sorted(emails) for root, emails in groups.items()]
    return sorted(merged, key=lambda row: row[1])


def gcd_traversal_of(nums):
    """Whether every pair of indices is connected, where two indices link when their numbers share a prime factor. Unions each index with the primes of its number and counts the sets that contain an index."""
    if len(nums) == 1:
        return True
    if 1 in nums:
        return False
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, value in enumerate(nums):
        factor = 2
        while factor * factor <= value:
            if value % factor == 0:
                parent[find(("p", factor))] = find(("i", i))
                while value % factor == 0:
                    value //= factor
            factor += 1
        if value > 1:
            parent[find(("p", value))] = find(("i", i))
    return len({find(("i", i)) for i in range(len(nums))}) == 1


def dijkstra_trace(node_count, edges, source):
    """Dijkstra over directed weighted `edges` (u, v, w). Returns final distances (None when unreachable), parents, the order nodes were settled with their distances, and counts of heap pushes, pops and stale pops skipped."""
    graph = [[] for _ in range(node_count)]
    for u, v, w in edges:
        graph[u].append((v, w))
    dist = [None] * node_count
    best = {source: 0}
    parent = [None] * node_count
    heap = [(0, source)]
    pushes, pops, stale = 1, 0, 0
    settled = []
    while heap:
        d, u = heapq.heappop(heap)
        pops += 1
        if dist[u] is not None:
            stale += 1
            continue
        dist[u] = d
        settled.append((u, d))
        for v, w in graph[u]:
            nd = d + w
            if dist[v] is None and (v not in best or nd < best[v]):
                best[v] = nd
                parent[v] = u
                heapq.heappush(heap, (nd, v))
                pushes += 1
    return {"dist": dist, "parent": parent, "settled": settled, "pushes": pushes, "pops": pops, "stale": stale}


def shortest_path_to(trace, target):
    """The node sequence from the source to `target` by following parents, or None when unreachable."""
    if trace["dist"][target] is None:
        return None
    path = [target]
    while trace["parent"][path[-1]] is not None:
        path.append(trace["parent"][path[-1]])
    return path[::-1]


def network_delay_of(times, node_count, source):
    """Time for a signal from `source` (1-indexed nodes) to reach every node, or -1."""
    trace = dijkstra_trace(node_count + 1, [(u, v, w) for u, v, w in times], source)
    reached = trace["dist"][1:]
    return -1 if None in reached else max(reached)


def minimum_effort_of(heights):
    """Smallest possible largest height step on a route from the top-left to the bottom-right cell, found with a heap keyed by the worst step so far."""
    rows, cols = len(heights), len(heights[0])
    best = {(0, 0): 0}
    heap = [(0, 0, 0)]
    while heap:
        effort, r, c = heapq.heappop(heap)
        if (r, c) == (rows - 1, cols - 1):
            return effort
        if effort > best[(r, c)]:
            continue
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                step = max(effort, abs(heights[nr][nc] - heights[r][c]))
                if step < best.get((nr, nc), math.inf):
                    best[(nr, nc)] = step
                    heapq.heappush(heap, (step, nr, nc))


def swim_in_water_of(grid):
    """Earliest time you can walk from the top-left to the bottom-right when cell (r, c) is only enterable once the time reaches grid[r][c]."""
    size = len(grid)
    seen = {(0, 0)}
    heap = [(grid[0][0], 0, 0)]
    while heap:
        t, r, c = heapq.heappop(heap)
        if (r, c) == (size - 1, size - 1):
            return t
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < size and 0 <= nc < size and (nr, nc) not in seen:
                seen.add((nr, nc))
                heapq.heappush(heap, (max(t, grid[nr][nc]), nr, nc))


def negative_edge_counterexample():
    """A three-node graph where a negative edge into an already settled node breaks Dijkstra. Returns (distance Dijkstra reports for node 1, true shortest distance to node 1)."""
    edges = [(0, 1, 1), (0, 2, 2), (2, 1, -5)]
    return dijkstra_trace(3, edges, 0)["dist"][1], 2 + -5


def bellman_ford_rounds(node_count, edges, source, max_rounds=None, snapshot=True):
    """Bellman-Ford relaxation rounds. After round r, dist holds the cheapest cost using at most r edges when `snapshot` is True (each round reads the previous round's values). Returns the distance list after every round (round 0 first), the round at which nothing changed, and whether a further round would still improve (a negative cycle)."""
    inf = math.inf
    dist = [inf] * node_count
    dist[source] = 0
    history = [list(dist)]
    limit = node_count if max_rounds is None else max_rounds
    stable_at = None
    for round_number in range(1, limit + 1):
        read = list(dist) if snapshot else dist
        changed = False
        for u, v, w in edges:
            if read[u] != inf and read[u] + w < dist[v]:
                dist[v] = read[u] + w
                changed = True
        history.append(list(dist))
        if not changed:
            stable_at = round_number
            break
    has_negative_cycle = False
    if max_rounds is None and stable_at is None:
        has_negative_cycle = any(dist[u] != inf and dist[u] + w < dist[v] for u, v, w in edges)
    return {"history": history, "stable_at": stable_at, "negative_cycle": has_negative_cycle}


def cheapest_flights_of(node_count, flights, source, target, stops):
    """Cheapest price from source to target using at most `stops` intermediate cities, or -1."""
    run = bellman_ford_rounds(node_count, flights, source, stops + 1)
    price = run["history"][-1][target]
    return -1 if price == math.inf else price


def has_negative_cycle_of(node_count, edges):
    """Whether any negative cycle exists anywhere: start every node at distance 0 so cycles unreachable from one source still show."""
    dist = [0] * node_count
    for _ in range(node_count):
        changed = False
        for u, v, w in edges:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                changed = True
        if not changed:
            return False
    return True


def kruskal_trace(node_count, edges):
    """Kruskal's algorithm over undirected `edges` (u, v, w). Returns the edges in the order they were considered, each marked taken or skipped, the chosen edges, the total weight, and whether they connect every node."""
    parent = list(range(node_count))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    considered = []
    chosen = []
    total = 0
    for u, v, w in sorted(edges, key=lambda e: e[2]):
        ru, rv = find(u), find(v)
        taken = ru != rv
        if taken:
            parent[ru] = rv
            chosen.append((u, v, w))
            total += w
        considered.append(((u, v, w), taken))
    return {"considered": considered, "chosen": chosen, "total": total, "connected": len(chosen) == node_count - 1}


def prim_trace(node_count, edges, start=0):
    """Prim's algorithm with a heap. Returns the edges in the order they were added (each as (parent, node, weight)), the total weight, and whether every node was reached."""
    graph = [[] for _ in range(node_count)]
    for u, v, w in edges:
        graph[u].append((w, u, v))
        graph[v].append((w, v, u))
    seen = {start}
    heap = list(graph[start])
    heapq.heapify(heap)
    added = []
    total = 0
    while heap and len(seen) < node_count:
        w, u, v = heapq.heappop(heap)
        if v in seen:
            continue
        seen.add(v)
        added.append((u, v, w))
        total += w
        for item in graph[v]:
            if item[2] not in seen:
                heapq.heappush(heap, item)
    return {"added": added, "total": total, "connected": len(seen) == node_count}


def connect_points_cost_of(points):
    """Minimum total Manhattan length of segments joining every point (Prim on the implicit complete graph, O(n^2))."""
    n = len(points)
    best = [math.inf] * n
    best[0] = 0
    used = [False] * n
    total = 0
    for _ in range(n):
        u = min((i for i in range(n) if not used[i]), key=lambda i: best[i])
        used[u] = True
        total += best[u]
        for v in range(n):
            if not used[v]:
                best[v] = min(best[v], abs(points[u][0] - points[v][0]) + abs(points[u][1] - points[v][1]))
    return total


def critical_edges_of(node_count, edges):
    """Classifies each edge index of a connected graph: critical (in every minimum spanning tree) or pseudo-critical (in some but not all). Returns (critical, pseudo_critical) as sorted index lists."""
    def mst_weight(skip=None, force=None):
        parent = list(range(node_count))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        total = 0
        count = 0
        if force is not None:
            u, v, w = edges[force]
            parent[find(u)] = find(v)
            total += w
            count += 1
        for i in sorted(range(len(edges)), key=lambda i: edges[i][2]):
            if i == skip or i == force:
                continue
            u, v, w = edges[i]
            ru, rv = find(u), find(v)
            if ru != rv:
                parent[ru] = rv
                total += w
                count += 1
        return total if count == node_count - 1 else math.inf

    base = mst_weight()
    critical, pseudo = [], []
    for i in range(len(edges)):
        if mst_weight(skip=i) > base:
            critical.append(i)
        elif mst_weight(force=i) == base:
            pseudo.append(i)
    return critical, pseudo


def euler_kind_of(edges):
    """Classifies a directed edge list: an Eulerian "circuit" (every node balanced), a "path" (one start with one extra out-edge, one end with one extra in-edge) or "none". Also requires every edge to lie in one weakly connected piece."""
    out, into = {}, {}
    for u, v in edges:
        out[u] = out.get(u, 0) + 1
        into[v] = into.get(v, 0) + 1
    starts, ends = [], []
    for node in set(out) | set(into):
        diff = out.get(node, 0) - into.get(node, 0)
        if diff == 1:
            starts.append(node)
        elif diff == -1:
            ends.append(node)
        elif diff != 0:
            return {"kind": "none", "start": None, "end": None}
    neighbors = {}
    for u, v in edges:
        neighbors.setdefault(u, set()).add(v)
        neighbors.setdefault(v, set()).add(u)
    if neighbors:
        first = next(iter(neighbors))
        seen = {first}
        stack = [first]
        while stack:
            for nxt in neighbors[stack.pop()]:
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        if len(seen) != len(neighbors):
            return {"kind": "none", "start": None, "end": None}
    if not starts and not ends:
        return {"kind": "circuit", "start": None, "end": None}
    if len(starts) == 1 and len(ends) == 1:
        return {"kind": "path", "start": starts[0], "end": ends[0]}
    return {"kind": "none", "start": None, "end": None}


def hierholzer_trace(tickets, start):
    """Hierholzer's algorithm over directed `tickets` (from, to), always taking the smallest unused destination first. Returns the route (None when it cannot use every ticket) and one step per stack change as (action, node, stack, finished), where finished holds the nodes popped so far in pop order."""
    graph = {}
    for u, v in sorted(tickets, reverse=True):
        graph.setdefault(u, []).append(v)
    stack = [start]
    finished = []
    steps = []
    while stack:
        u = stack[-1]
        if graph.get(u):
            v = graph[u].pop()
            stack.append(v)
            steps.append(("walk", v, list(stack), list(finished)))
        else:
            finished.append(stack.pop())
            steps.append(("back", u, list(stack), list(finished)))
    route = finished[::-1]
    return {"route": route if len(route) == len(tickets) + 1 else None, "steps": steps}


def greedy_walk_of(tickets, start):
    """Walks to the smallest unused destination and never backs up. Returns the walk and how many tickets stayed unused when it got stuck."""
    graph = {}
    for u, v in sorted(tickets, reverse=True):
        graph.setdefault(u, []).append(v)
    walk = [start]
    while graph.get(walk[-1]):
        walk.append(graph[walk[-1]].pop())
    return {"walk": walk, "unused": len(tickets) - (len(walk) - 1)}


def fib_call_tally(n):
    """How many times plain recursion calls fib(k) while computing fib(n), with fib(0) = 0 and fib(1) = 1. Returns {k: calls}."""
    tally = {}

    def fib(k):
        tally[k] = tally.get(k, 0) + 1
        return k if k < 2 else fib(k - 1) + fib(k - 2)

    fib(n)
    return tally


def fib_memo_calls(n):
    """The same recursion with a cache. Returns the value, the total number of calls, and the number of distinct states computed."""
    cache = {}
    calls = 0

    def fib(k):
        nonlocal calls
        calls += 1
        if k < 2:
            return k
        if k not in cache:
            cache[k] = fib(k - 1) + fib(k - 2)
        return cache[k]

    value = fib(n)
    return {"value": value, "calls": calls, "states": len(cache)}


def fib_table_of(n):
    """Bottom-up table of fib(0) through fib(n)."""
    table = [0, 1][: n + 1]
    for k in range(2, n + 1):
        table.append(table[-1] + table[-2])
    return table


def triangle_dp_of(triangle):
    """Minimum top-to-bottom path sum of a number triangle (each step moves to the same index or the next one below), by bottom-up DP. Returns best_from (the cheapest finish from every cell, in the triangle's shape), the answer, the chosen path as (row, index) cells, and the sum a greedy smaller-child walk would get."""
    best = [list(row) for row in triangle]
    for i in range(len(triangle) - 2, -1, -1):
        for j in range(len(triangle[i])):
            best[i][j] = triangle[i][j] + min(best[i + 1][j], best[i + 1][j + 1])
    path = [(0, 0)]
    for i in range(1, len(triangle)):
        j = path[-1][1]
        path.append((i, j if best[i][j] <= best[i][j + 1] else j + 1))
    greedy, j = triangle[0][0], 0
    for i in range(1, len(triangle)):
        if triangle[i][j + 1] < triangle[i][j]:
            j += 1
        greedy += triangle[i][j]
    return {"best_from": best, "answer": best[0][0], "path": path, "greedy": greedy}


def climb_table_of(n):
    """ways[i] = number of ways to climb i stairs taking one or two at a time; ways[0] = 1."""
    ways = [1, 1][: n + 1]
    for i in range(2, n + 1):
        ways.append(ways[-1] + ways[-2])
    return ways


def min_cost_climb_of(cost):
    """Cheapest way to reach the top of a staircase where stepping off stair i costs cost[i] and you may start on stair 0 or 1. Returns the table of cheapest costs to stand on position i (position len(cost) is the top) and the answer."""
    table = [0, 0]
    for i in range(2, len(cost) + 1):
        table.append(min(table[i - 1] + cost[i - 1], table[i - 2] + cost[i - 2]))
    return {"table": table, "answer": table[-1]}


def house_robber_trace(nums):
    """Maximum sum of non-adjacent values. best[i] is the answer using only houses 0 through i. Returns best, the answer and the indices chosen."""
    prefix = [0]
    for i, value in enumerate(nums):
        prefix.append(max(prefix[-1], (prefix[-2] if i else 0) + value))
    chosen = []
    i = len(nums)
    while i > 0:
        if prefix[i] == prefix[i - 1]:
            i -= 1
        else:
            chosen.append(i - 1)
            i -= 2
    return {"best": prefix[1:], "answer": prefix[-1], "chosen": chosen[::-1]}


def circular_robber_of(nums):
    """House robber on a ring: the first and last houses are neighbours, so the answer is the better of skipping the first or skipping the last."""
    if len(nums) == 1:
        return {"without_first": 0, "without_last": 0, "answer": nums[0]}
    without_last = house_robber_trace(nums[:-1])["answer"]
    without_first = house_robber_trace(nums[1:])["answer"]
    return {"without_first": without_first, "without_last": without_last, "answer": max(without_first, without_last)}


def decode_ways_trace(text):
    """Number of ways to read a digit string as letters 1-26. table[i] is the count for the first i characters."""
    table = [1, 1 if text and text[0] != "0" else 0]
    for i in range(2, len(text) + 1):
        ways = 0
        if text[i - 1] != "0":
            ways += table[i - 1]
        if 10 <= int(text[i - 2 : i]) <= 26:
            ways += table[i - 2]
        table.append(ways)
    return {"table": table if text else [1], "answer": table[-1] if text else 0}


def max_product_trace(nums):
    """Largest product of a contiguous run. Each row is (value, biggest product ending here, smallest product ending here); the smallest is kept because a negative number can turn it into the biggest."""
    rows = []
    high = low = None
    best = None
    for value in nums:
        if high is None:
            high = low = value
        else:
            options = (value, high * value, low * value)
            high, low = max(options), min(options)
        rows.append((value, high, low))
        best = high if best is None else max(best, high)
    return {"rows": rows, "answer": best}


def tribonacci_of(n):
    """T(0) = 0, T(1) = T(2) = 1, T(i) = T(i-1) + T(i-2) + T(i-3). Returns the table up to n."""
    table = [0, 1, 1][: n + 1]
    for i in range(3, n + 1):
        table.append(table[-1] + table[-2] + table[-3])
    return table


def integer_break_of(n):
    """Largest product of two or more positive integers summing to n. best[i] is the answer for a part of size i that may stay whole."""
    best = [0] * (n + 1)
    best[1] = 1
    for i in range(2, n + 1):
        best[i] = max(max(j * (i - j), j * best[i - j]) for j in range(1, i))
    return {"table": best, "answer": best[n] if n > 1 else 1}


def stone_game_three_of(values):
    """Players alternate taking one to three stones from the front of the row, each maximizing their own total. diff[i] is the mover's lead from position i. Returns diff, the first player's lead and the result."""
    n = len(values)
    diff = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        diff[i] = max(sum(values[i : i + k]) - diff[i + k] for k in (1, 2, 3) if i + k <= n)
    lead = diff[0]
    return {"diff": diff, "lead": lead, "result": "first" if lead > 0 else "second" if lead < 0 else "tie"}


def subset_sum_trace(nums, target):
    """0/1 knapsack as reachability. rows[i] is the sorted sums reachable (at most target) using the first i numbers."""
    reachable = {0}
    rows = [(None, [0])]
    for value in nums:
        reachable |= {total + value for total in reachable if total + value <= target}
        rows.append((value, sorted(reachable)))
    return {"rows": rows, "answer": target in reachable}


def coin_change_trace(coins, amount):
    """Fewest coins for every amount up to the target, unlimited copies. -1 marks an amount nothing reaches."""
    inf = amount + 1
    table = [0] + [inf] * amount
    for total in range(1, amount + 1):
        for coin in coins:
            if coin <= total:
                table[total] = min(table[total], table[total - coin] + 1)
    shown = [-1 if value == inf else value for value in table]
    return {"table": shown, "answer": shown[amount]}


def greedy_coin_count(coins, amount):
    """Largest coin first, the strategy the DP exists to beat. Returns the coins used, or None when the remainder gets stuck."""
    used = []
    for coin in sorted(coins, reverse=True):
        while amount >= coin:
            amount -= coin
            used.append(coin)
    return used if amount == 0 else None


def coin_ways_of(coins, amount):
    """Counts the unordered combinations (coins in the outer loop) and the ordered sequences (amounts in the outer loop) that make each amount."""
    combos = [1] + [0] * amount
    for coin in coins:
        for total in range(coin, amount + 1):
            combos[total] += combos[total - coin]
    orders = [1] + [0] * amount
    for total in range(1, amount + 1):
        for coin in coins:
            if coin <= total:
                orders[total] += orders[total - coin]
    return {"combinations": combos, "orders": orders}


def word_break_table(text, words):
    """reach[i] is True when the first i characters split into dictionary words. Returns the table and the answer."""
    vocabulary = set(words)
    reach = [True] + [False] * len(text)
    for end in range(1, len(text) + 1):
        reach[end] = any(reach[start] and text[start:end] in vocabulary for start in range(end))
    return {"reach": reach, "answer": reach[len(text)]}


def target_sum_of(nums, target):
    """Ways to put + or - before each number to reach target, by reducing to a subset count of (total + target) / 2."""
    total = sum(nums)
    if abs(target) > total or (total + target) % 2:
        return {"subset_target": None, "table": [], "answer": 0}
    goal = (total + target) // 2
    table = [1] + [0] * goal
    for value in nums:
        for amount in range(goal, value - 1, -1):
            table[amount] += table[amount - value]
    return {"subset_target": goal, "table": table, "answer": table[goal]}


def palindrome_table_of(text):
    """is_pal[i][j] is True when text[i..j] reads the same both ways; filled by increasing length. Returns the table, the longest palindromic substring (leftmost on ties) and the count of palindromic substrings."""
    n = len(text)
    is_pal = [[False] * n for _ in range(n)]
    count, longest = 0, ""
    for length in range(1, n + 1):
        for i in range(n - length + 1):
            j = i + length - 1
            if text[i] == text[j] and (length <= 2 or is_pal[i + 1][j - 1]):
                is_pal[i][j] = True
                count += 1
                if length > len(longest):
                    longest = text[i : j + 1]
    return {"table": is_pal, "longest": longest, "count": count}


def expand_centers_trace(text):
    """Expands outward from each of the 2n-1 centers (characters and gaps). Each row is (center label, start index, widest palindrome there). Returns the rows, the longest palindrome (leftmost on ties) and the count."""
    rows, longest, count = [], "", 0
    for center in range(2 * len(text) - 1):
        left, right = center // 2, center // 2 + center % 2
        while left >= 0 and right < len(text) and text[left] == text[right]:
            left -= 1
            right += 1
            count += 1
        found = text[left + 1 : right]
        label = f"char {center // 2}" if center % 2 == 0 else f"gap {center // 2}|{center // 2 + 1}"
        rows.append((label, left + 1, found))
        if len(found) > len(longest):
            longest = found
    return {"rows": rows, "longest": longest, "count": count}


def manacher_of(text):
    """Manacher's algorithm on the text with a separator between characters. radii[k] is how far the palindrome centred at k extends in that padded string, which equals its length in the original."""
    padded = "#" + "#".join(text) + "#"
    radii = [0] * len(padded)
    centre = right = 0
    for k in range(len(padded)):
        if k < right:
            radii[k] = min(right - k, radii[2 * centre - k])
        while (
            k - radii[k] - 1 >= 0
            and k + radii[k] + 1 < len(padded)
            and padded[k - radii[k] - 1] == padded[k + radii[k] + 1]
        ):
            radii[k] += 1
        if k + radii[k] > right:
            centre, right = k, k + radii[k]
    if not text:
        return {"padded": padded, "radii": radii, "longest": ""}
    k = max(range(len(padded)), key=lambda index: (radii[index], -index))
    start = (k - radii[k]) // 2
    return {"padded": padded, "radii": radii, "longest": text[start : start + radii[k]]}


def lis_dp_trace(nums):
    """Quadratic DP: length[i] is the longest strictly increasing subsequence ending at index i. Returns the lengths, the parent links, the answer and one longest subsequence (as values and as indices)."""
    length = [1] * len(nums)
    parent = [None] * len(nums)
    for i in range(len(nums)):
        for j in range(i):
            if nums[j] < nums[i] and length[j] + 1 > length[i]:
                length[i] = length[j] + 1
                parent[i] = j
    if not nums:
        return {"length": [], "parent": [], "answer": 0, "sequence": [], "indices": []}
    end = max(range(len(nums)), key=lambda index: (length[index], -index))
    indices = []
    while end is not None:
        indices.append(end)
        end = parent[end]
    indices.reverse()
    return {"length": length, "parent": parent, "answer": len(indices), "sequence": [nums[i] for i in indices], "indices": indices}


def patience_trace(nums):
    """Binary-search version: tails[k] is the smallest tail of any increasing subsequence of length k + 1. Each row is (value, slot it lands in, replaced value or None, tails afterwards)."""
    tails, rows = [], []
    for value in nums:
        low, high = 0, len(tails)
        while low < high:
            mid = (low + high) // 2
            if tails[mid] < value:
                low = mid + 1
            else:
                high = mid
        replaced = tails[low] if low < len(tails) else None
        if low == len(tails):
            tails.append(value)
        else:
            tails[low] = value
        rows.append((value, low, replaced, list(tails)))
    return {"rows": rows, "answer": len(tails), "tails": tails}


def lis_count_of(nums):
    """How many distinct index sets form a longest strictly increasing subsequence. Returns the length and the count."""
    n = len(nums)
    length, count = [1] * n, [1] * n
    for i in range(n):
        for j in range(i):
            if nums[j] < nums[i]:
                if length[j] + 1 > length[i]:
                    length[i], count[i] = length[j] + 1, count[j]
                elif length[j] + 1 == length[i]:
                    count[i] += count[j]
    best = max(length, default=0)
    return {"length": best, "count": sum(count[i] for i in range(n) if length[i] == best)}


def grid_paths_table(rows, cols, blocked=()):
    """Number of right/down routes from the top-left cell to every cell; a blocked cell holds 0."""
    blocked = set(blocked)
    table = [[0] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            if (r, c) in blocked:
                continue
            if r == 0 and c == 0:
                table[r][c] = 1
            else:
                table[r][c] = (table[r - 1][c] if r else 0) + (table[r][c - 1] if c else 0)
    return {"table": table, "answer": table[-1][-1] if rows and cols else 0}


def min_path_sum_table(grid):
    """Cheapest right/down path cost to every cell, plus the cells of one cheapest path (walked back from the corner)."""
    rows, cols = len(grid), len(grid[0])
    cost = [[0] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            options = []
            if r:
                options.append(cost[r - 1][c])
            if c:
                options.append(cost[r][c - 1])
            cost[r][c] = grid[r][c] + (min(options) if options else 0)
    path, r, c = [(rows - 1, cols - 1)], rows - 1, cols - 1
    while (r, c) != (0, 0):
        if r and (not c or cost[r - 1][c] <= cost[r][c - 1]):
            r -= 1
        else:
            c -= 1
        path.append((r, c))
    path.reverse()
    return {"cost": cost, "answer": cost[-1][-1], "path": path}


def maximal_square_table(matrix):
    """side[r][c] is the side of the largest all-ones square whose bottom-right corner is (r, c)."""
    rows, cols = len(matrix), len(matrix[0])
    side = [[0] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            if matrix[r][c] == 1:
                if r == 0 or c == 0:
                    side[r][c] = 1
                else:
                    side[r][c] = 1 + min(side[r - 1][c], side[r][c - 1], side[r - 1][c - 1])
    best = max(max(row) for row in side)
    corner = next((r, c) for r in range(rows) for c in range(cols) if side[r][c] == best)
    return {"side": side, "best": best, "area": best * best, "corner": corner}


def longest_increasing_path_of(matrix):
    """Memoized DFS: length[r][c] is the longest strictly increasing path starting at (r, c). Also returns one longest path."""
    rows, cols = len(matrix), len(matrix[0])
    length = [[0] * cols for _ in range(rows)]

    def solve(r, c):
        if length[r][c]:
            return length[r][c]
        best = 1
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and matrix[nr][nc] > matrix[r][c]:
                best = max(best, 1 + solve(nr, nc))
        length[r][c] = best
        return best

    for r in range(rows):
        for c in range(cols):
            solve(r, c)
    best = max(max(row) for row in length)
    r, c = next((r, c) for r in range(rows) for c in range(cols) if length[r][c] == best)
    path = [(r, c)]
    while length[r][c] > 1:
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and matrix[nr][nc] > matrix[r][c] and length[nr][nc] == length[r][c] - 1:
                r, c = nr, nc
                path.append((r, c))
                break
    return {"length": length, "answer": best, "path": path}


def lcs_table(a, b):
    """table[i][j] is the length of the longest common subsequence of a[:i] and b[:j]. Also returns one such subsequence, walked back from the corner."""
    table = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                table[i][j] = table[i - 1][j - 1] + 1
            else:
                table[i][j] = max(table[i - 1][j], table[i][j - 1])
    i, j, letters, cells = len(a), len(b), [], [(len(a), len(b))]
    while i and j:
        if a[i - 1] == b[j - 1]:
            letters.append(a[i - 1])
            i, j = i - 1, j - 1
        elif table[i - 1][j] >= table[i][j - 1]:
            i -= 1
        else:
            j -= 1
        cells.append((i, j))
    return {"table": table, "answer": table[-1][-1], "subsequence": "".join(reversed(letters)), "cells": cells}


def edit_distance_table(a, b):
    """table[i][j] is the fewest insert, delete or replace steps turning a[:i] into b[:j]. Also returns one cheapest script as (operation, detail) pairs."""
    table = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1):
        table[i][0] = i
    for j in range(len(b) + 1):
        table[0][j] = j
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                table[i][j] = table[i - 1][j - 1]
            else:
                table[i][j] = 1 + min(table[i - 1][j], table[i][j - 1], table[i - 1][j - 1])
    i, j, script, cells = len(a), len(b), [], [(len(a), len(b))]
    while i or j:
        if i and j and a[i - 1] == b[j - 1] and table[i][j] == table[i - 1][j - 1]:
            i, j = i - 1, j - 1
        elif i and j and table[i][j] == table[i - 1][j - 1] + 1:
            script.append(("replace", a[i - 1] + " with " + b[j - 1]))
            i, j = i - 1, j - 1
        elif i and table[i][j] == table[i - 1][j] + 1:
            script.append(("delete", a[i - 1]))
            i -= 1
        else:
            script.append(("insert", b[j - 1]))
            j -= 1
        cells.append((i, j))
    script.reverse()
    return {"table": table, "answer": table[-1][-1], "script": script, "cells": cells}


def interleave_table(first, second, target):
    """table[i][j] is True when first[:i] and second[:j] can be woven (each kept in order) into target[:i + j]."""
    if len(first) + len(second) != len(target):
        return {"table": [], "answer": False}
    table = [[False] * (len(second) + 1) for _ in range(len(first) + 1)]
    table[0][0] = True
    for i in range(len(first) + 1):
        for j in range(len(second) + 1):
            if i and table[i - 1][j] and first[i - 1] == target[i + j - 1]:
                table[i][j] = True
            if j and table[i][j - 1] and second[j - 1] == target[i + j - 1]:
                table[i][j] = True
    return {"table": table, "answer": table[-1][-1]}


def distinct_subsequences_table(source, target):
    """table[i][j] counts the ways target[:j] appears as a subsequence of source[:i]."""
    table = [[0] * (len(target) + 1) for _ in range(len(source) + 1)]
    for i in range(len(source) + 1):
        table[i][0] = 1
    for i in range(1, len(source) + 1):
        for j in range(1, len(target) + 1):
            table[i][j] = table[i - 1][j]
            if source[i - 1] == target[j - 1]:
                table[i][j] += table[i - 1][j - 1]
    return {"table": table, "answer": table[-1][-1]}


def regex_match_table(text, pattern):
    """table[i][j] is True when text[:i] matches pattern[:j] under '.' (any one letter) and 'x*' (zero or more x)."""
    table = [[False] * (len(pattern) + 1) for _ in range(len(text) + 1)]
    table[0][0] = True
    for j in range(2, len(pattern) + 1):
        if pattern[j - 1] == "*":
            table[0][j] = table[0][j - 2]
    for i in range(1, len(text) + 1):
        for j in range(1, len(pattern) + 1):
            if pattern[j - 1] == "*":
                table[i][j] = table[i][j - 2] or (pattern[j - 2] in (text[i - 1], ".") and table[i - 1][j])
            else:
                table[i][j] = pattern[j - 1] in (text[i - 1], ".") and table[i - 1][j - 1]
    return {"table": table, "answer": table[-1][-1]}


def burst_balloons_table(nums):
    """Pad the row with a 1 on each side; coins[l][r] is the most you can earn bursting every balloon strictly between l and r. last[l][r] is the balloon chosen to burst last in that range."""
    padded = [1] + list(nums) + [1]
    size = len(padded)
    coins = [[0] * size for _ in range(size)]
    last = [[None] * size for _ in range(size)]
    for gap in range(2, size):
        for left in range(size - gap):
            right = left + gap
            for k in range(left + 1, right):
                value = coins[left][k] + padded[left] * padded[k] * padded[right] + coins[k][right]
                if value > coins[left][right]:
                    coins[left][right] = value
                    last[left][right] = k
    order = []

    def walk(left, right):
        k = last[left][right]
        if k is None:
            return
        walk(left, k)
        walk(k, right)
        order.append(k - 1)

    walk(0, size - 1)
    return {"padded": padded, "coins": coins, "last": last, "answer": coins[0][size - 1], "order": order}


def stone_game_diff_table(piles):
    """diff[l][r] is the best (mover's score minus opponent's score) from piles[l..r] when the mover takes either end. The table is upper triangular; entries below the diagonal stay 0."""
    n = len(piles)
    diff = [[0] * n for _ in range(n)]
    for i in range(n):
        diff[i][i] = piles[i]
    for gap in range(1, n):
        for left in range(n - gap):
            right = left + gap
            diff[left][right] = max(piles[left] - diff[left + 1][right], piles[right] - diff[left][right - 1])
    total = sum(piles)
    first = (total + diff[0][n - 1]) // 2
    return {"diff": diff, "margin": diff[0][n - 1], "first": first, "second": total - first, "first_wins": diff[0][n - 1] > 0}


def stone_game_two_value(piles):
    """Stone Game II: the mover may take the first 1..2M piles of what remains and then M becomes max(M, taken). Returns the most stones the first player can collect and the memo of (start, M) -> best haul."""
    n = len(piles)
    suffix = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        suffix[i] = suffix[i + 1] + piles[i]
    memo = {}

    def best(start, m):
        if start >= n:
            return 0
        if start + 2 * m >= n:
            return suffix[start]
        if (start, m) not in memo:
            memo[(start, m)] = max(suffix[start] - best(start + x, max(m, x)) for x in range(1, 2 * m + 1))
        return memo[(start, m)]

    return {"answer": best(0, 1), "memo": memo, "suffix": suffix}


_HEADING = re.compile(r'<h([23]) id="([^"]+)"[^>]*>(.*?)</h\1>', re.S)
_TAG = re.compile(r"<[^>]+>")


def stock_cooldown_table(prices):
    """Three states per day: hold (own a share), sold (sold today) and rest (own nothing, free to buy). Day 0 starts with sold = 0, which equals rest and never beats it. rows[i] is (hold, sold, rest) after day i; the answer is the larger of sold and rest on the last day."""
    hold, sold, rest = float("-inf"), 0, 0
    rows = []
    for day, price in enumerate(prices):
        hold, sold, rest = max(hold, rest - price), (hold + price if day else 0), max(rest, sold)
        rows.append((hold, sold, rest))
    return {"rows": rows, "answer": max(rows[-1][1], rows[-1][2]) if rows else 0}


def stock_unlimited_states(prices):
    """Unlimited transactions, no cooldown: two states, holding and free. Also returns the sum of positive day-over-day increases, which is always the same number."""
    hold, free = float("-inf"), 0
    rows = []
    for price in prices:
        hold, free = max(hold, free - price), max(free, hold + price)
        rows.append((hold, free))
    rises = sum(max(0, b - a) for a, b in zip(prices, prices[1:]))
    return {"rows": rows, "answer": free, "rises": rises}


def target_sum_states(nums, target):
    """Walk the numbers keeping a map from running sum to the number of sign choices that reach it. states[i] is the map after i numbers."""
    states = [{0: 1}]
    for value in nums:
        nxt = {}
        for running, ways in states[-1].items():
            nxt[running + value] = nxt.get(running + value, 0) + ways
            nxt[running - value] = nxt.get(running - value, 0) + ways
        states.append(nxt)
    return {"states": states, "answer": states[-1].get(target, 0)}


def jump_reach_trace(nums):
    """Jump Game: reach[i] is the farthest index reachable using only positions 0..i, or None where position i itself was unreachable. can_finish says whether the last index is reachable."""
    reach, trace = 0, []
    for i, step in enumerate(nums):
        if i > reach:
            trace.append(None)
            continue
        reach = max(reach, i + step)
        trace.append(reach)
    return {"trace": trace, "can_finish": reach >= len(nums) - 1 if nums else True}


def min_jumps_levels(nums):
    """Jump Game II as a breadth-first search over index ranges. levels[k] is the (first, last) index range first reachable with k jumps; jumps is None when the end cannot be reached."""
    n = len(nums)
    if n <= 1:
        return {"levels": [(0, 0)] if n else [], "jumps": 0}
    levels, start, end = [(0, 0)], 0, 0
    while end < n - 1:
        farthest = max(i + nums[i] for i in range(start, end + 1))
        if farthest <= end:
            return {"levels": levels, "jumps": None}
        start, end = end + 1, min(farthest, n - 1)
        levels.append((start, end))
    return {"levels": levels, "jumps": len(levels) - 1}


def gas_station_trace(gas, cost):
    """Gas Station: the running tank after each station when starting from the current candidate, restarting after any negative tank. Returns the start index (or -1), the tank after each station from the restart point, and the total surplus."""
    total, tank, start = 0, 0, 0
    tanks = []
    for i, (g, c) in enumerate(zip(gas, cost)):
        total += g - c
        tank += g - c
        tanks.append(tank)
        if tank < 0:
            tank, start = 0, i + 1
    return {"start": start if total >= 0 else -1, "tanks": tanks, "total": total}


def straights_groups(hand, group_size):
    """Hand of Straights: always open a group at the smallest remaining card. Returns the groups formed, or None when some needed value is missing."""
    if group_size <= 0 or len(hand) % group_size:
        return None
    counts = {}
    for card in hand:
        counts[card] = counts.get(card, 0) + 1
    groups = []
    for card in sorted(counts):
        while counts[card]:
            group = []
            for value in range(card, card + group_size):
                if counts.get(value, 0) == 0:
                    return None
                counts[value] -= 1
                group.append(value)
            groups.append(group)
    return groups


def kadane_trace(nums):
    """ending[i] is the best sum of a subarray that ends at i. Returns that list, the best overall sum and the (first, last) indices of the leftmost best subarray."""
    ending, best, span, begin = [], None, (0, 0), 0
    for i, value in enumerate(nums):
        if i and ending[-1] > 0:
            ending.append(ending[-1] + value)
        else:
            ending.append(value)
            begin = i
        if best is None or ending[-1] > best:
            best, span = ending[-1], (begin, i)
    return {"ending": ending, "best": best, "span": span}


def min_subarray_sum(nums):
    """Smallest sum of a non-empty subarray: Kadane on the negated values."""
    return -kadane_trace([-value for value in nums])["best"]


def circular_max_subarray(nums):
    """Maximum non-empty subarray of a circular array: the larger of the plain maximum and the total minus the minimum subarray, except when every value is negative (then the wrap would be empty)."""
    total = sum(nums)
    straight = kadane_trace(nums)["best"]
    lowest = min_subarray_sum(nums)
    wrapped = total - lowest
    use_wrap = wrapped > straight and lowest != total
    return {"total": total, "straight": straight, "lowest": lowest, "wrapped": wrapped, "answer": wrapped if use_wrap else straight}


def max_product_pairs(nums):
    """Maximum product subarray: track the largest and smallest product ending at each index, since a negative value swaps them. rows[i] is (largest, smallest) ending at i."""
    high = low = nums[0]
    rows, best = [(high, low)], high
    for value in nums[1:]:
        high, low = max(value, high * value, low * value), min(value, high * value, low * value)
        rows.append((high, low))
        best = max(best, high)
    return {"rows": rows, "best": best}


def merge_intervals_trace(intervals):
    """Merge Intervals over closed intervals: sort by start, then each interval opens a new block, extends the last block, or lies inside it. steps[i] holds the interval, that action and the blocks so far."""
    ordered = sorted(tuple(interval) for interval in intervals)
    merged, steps = [], []
    for start, end in ordered:
        if merged and start <= merged[-1][1]:
            if end > merged[-1][1]:
                merged[-1] = (merged[-1][0], end)
                action = "extend"
            else:
                action = "inside"
        else:
            merged.append((start, end))
            action = "new block"
        steps.append({"interval": (start, end), "action": action, "merged": list(merged)})
    return {"sorted": ordered, "steps": steps, "merged": merged}


def insert_interval_parts(intervals, new):
    """Insert Interval into sorted, disjoint closed intervals: the ones ending before the new interval, the ones it absorbs, the merged interval, the ones starting after it, and the joined result."""
    start, end = new
    i, n = 0, len(intervals)
    before, absorbed = [], []
    while i < n and intervals[i][1] < start:
        before.append(tuple(intervals[i]))
        i += 1
    while i < n and intervals[i][0] <= end:
        absorbed.append(tuple(intervals[i]))
        start, end = min(start, intervals[i][0]), max(end, intervals[i][1])
        i += 1
    after = [tuple(interval) for interval in intervals[i:]]
    return {"before": before, "absorbed": absorbed, "merged": (start, end), "after": after, "result": before + [(start, end)] + after}


def first_conflict_of(meetings):
    """Meeting Rooms over half-open [start, end) meetings: sort by start and return the first neighbouring pair that overlaps, or None when one person can attend them all."""
    ordered = sorted(tuple(meeting) for meeting in meetings)
    for previous, current in zip(ordered, ordered[1:]):
        if current[0] < previous[1]:
            return {"sorted": ordered, "conflict": (previous, current)}
    return {"sorted": ordered, "conflict": None}


def room_sweep_trace(meetings):
    """Meeting Rooms II as a sweep over half-open meetings: +1 at each start, -1 at each end, with ends sorted before starts at the same time. steps[i] is (time, change, rooms in use after it)."""
    events = sorted([(start, 1) for start, _ in meetings] + [(end, -1) for _, end in meetings])
    steps, in_use, peak = [], 0, 0
    for time, change in events:
        in_use += change
        peak = max(peak, in_use)
        steps.append((time, change, in_use))
    return {"steps": steps, "rooms": peak}


def rooms_heap_trace(meetings):
    """Meeting Rooms II with a min-heap of end times: in start order, free every room whose meeting has ended, then take one. rows[i] holds the meeting, the end times freed and the sorted heap after."""
    heap, rows, peak = [], [], 0
    for start, end in sorted(meetings):
        freed = []
        while heap and heap[0] <= start:
            freed.append(heapq.heappop(heap))
        heapq.heappush(heap, end)
        peak = max(peak, len(heap))
        rows.append({"meeting": (start, end), "freed": freed, "heap": sorted(heap)})
    return {"rows": rows, "rooms": peak}


def car_pool_trace(trips, capacity):
    """Car Pooling with a difference array: add passengers at pickup, subtract at drop-off, then take running sums. Returns the change and load at each location, the first location over capacity (or None) and whether the trips fit."""
    last = max((end for _, _, end in trips), default=0)
    change = [0] * (last + 1)
    for passengers, start, end in trips:
        change[start] += passengers
        change[end] -= passengers
    load, running, first_over = [], 0, None
    for location, delta in enumerate(change):
        running += delta
        load.append(running)
        if running > capacity and first_over is None:
            first_over = location
    return {"change": change, "load": load, "first_over": first_over, "fits": first_over is None}


def common_free_time_of(schedules):
    """Employee Free Time: merge everyone's busy intervals in start order; the finite gaps between merged blocks are the shared free time."""
    busy = sorted(interval for schedule in schedules for interval in schedule)
    merged = []
    for start, end in busy:
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    gaps = [(a[1], b[0]) for a, b in zip(merged, merged[1:])]
    return {"busy": busy, "merged": merged, "free": gaps}


def min_interval_queries_trace(intervals, queries):
    """Minimum Interval to Include Each Query: visit queries in increasing order, push every interval that has started onto a heap keyed by size, pop the ones that already ended, and read the top. rows follow sorted query order; answers follow the original order."""
    ordered = sorted(intervals)
    heap, i, rows = [], 0, []
    answers = [-1] * len(queries)
    for index in sorted(range(len(queries)), key=lambda k: queries[k]):
        query = queries[index]
        added, dropped = [], []
        while i < len(ordered) and ordered[i][0] <= query:
            start, end = ordered[i]
            heapq.heappush(heap, (end - start + 1, end, start))
            added.append(ordered[i])
            i += 1
        while heap and heap[0][1] < query:
            _, end, start = heapq.heappop(heap)
            dropped.append((start, end))
        answers[index] = heap[0][0] if heap else -1
        rows.append({"query": query, "added": added, "dropped": dropped, "answer": answers[index]})
    return {"rows": rows, "answers": answers}


def transpose_of(matrix):
    """Transpose Matrix: cell (i, j) of the result is cell (j, i) of the input, so an r x c matrix becomes c x r."""
    return [list(column) for column in zip(*matrix)]


def rotate_matrix_stages(matrix):
    """Rotate Image clockwise in place: transpose across the main diagonal, then reverse each row. Returns both stages and the number of swaps each step made."""
    grid = [row[:] for row in matrix]
    n = len(grid)
    transpose_swaps = 0
    for i in range(n):
        for j in range(i + 1, n):
            grid[i][j], grid[j][i] = grid[j][i], grid[i][j]
            transpose_swaps += 1
    transposed = [row[:] for row in grid]
    for row in grid:
        row.reverse()
    return {"transposed": transposed, "rotated": grid, "transpose_swaps": transpose_swaps, "reverse_swaps": n * (n // 2)}


def rotation_cycles(n):
    """The four-cell cycles a layer-by-layer clockwise rotation of an n x n matrix moves: each is (top, right, bottom, left) positions, and the value at each moves to the next."""
    cycles = []
    for layer in range(n // 2):
        last = n - 1 - layer
        for k in range(last - layer):
            cycles.append(((layer, layer + k), (layer + k, last), (last, last - k), (last - k, layer)))
    return cycles


def spiral_trace(matrix):
    """Spiral Matrix with four shrinking boundaries. sides[i] holds which side was walked, the cells visited and the bounds left afterwards; order is every value in spiral order."""
    if not matrix or not matrix[0]:
        return {"sides": [], "order": []}
    top, bottom, left, right = 0, len(matrix) - 1, 0, len(matrix[0]) - 1
    sides, order = [], []

    def walk(name, cells):
        order.extend(matrix[r][c] for r, c in cells)
        sides.append({"side": name, "cells": cells, "bounds": (top, bottom, left, right)})

    while top <= bottom and left <= right:
        cells = [(top, c) for c in range(left, right + 1)]
        top += 1
        walk("top row, left to right", cells)
        cells = [(r, right) for r in range(top, bottom + 1)]
        right -= 1
        if cells:
            walk("right column, downward", cells)
        if top <= bottom:
            cells = [(bottom, c) for c in range(right, left - 1, -1)]
            bottom -= 1
            if cells:
                walk("bottom row, right to left", cells)
        if left <= right:
            cells = [(r, left) for r in range(bottom, top - 1, -1)]
            left += 1
            if cells:
                walk("left column, upward", cells)
    return {"sides": sides, "order": order}


def set_zeroes_trace(matrix):
    """Set Matrix Zeroes with O(1) extra space: record whether the first row and column hold a zero, mark each other zero's row and column in that first row and column, clear from the markers, then clear the first row and column last."""
    grid = [row[:] for row in matrix]
    rows, cols = len(grid), len(grid[0])
    first_row = any(value == 0 for value in grid[0])
    first_col = any(grid[r][0] == 0 for r in range(rows))
    for r in range(1, rows):
        for c in range(1, cols):
            if grid[r][c] == 0:
                grid[r][0] = grid[0][c] = 0
    marked = [row[:] for row in grid]
    for r in range(1, rows):
        for c in range(1, cols):
            if grid[r][0] == 0 or grid[0][c] == 0:
                grid[r][c] = 0
    if first_row:
        grid[0] = [0] * cols
    if first_col:
        for r in range(rows):
            grid[r][0] = 0
    return {"first_row": first_row, "first_col": first_col, "marked": marked, "result": grid}


INT_MAX = 2 ** 31 - 1
INT_MIN = -(2 ** 31)


def reverse_digits_trace(x):
    """Reverse Integer: peel the last digit off |x| and append it to the result, checking before each append that result * 10 + digit still fits the signed 32-bit range. Returns 0 on overflow, as the problem asks."""
    sign = -1 if x < 0 else 1
    limit = INT_MAX if sign > 0 else -INT_MIN
    rest, result, rows = abs(x), 0, []
    while rest:
        rest, digit = divmod(rest, 10)
        safe = result < limit // 10 or (result == limit // 10 and digit <= limit % 10)
        rows.append({"digit": digit, "before": result, "rest": rest, "safe": safe,
                     "after": result * 10 + digit if safe else None})
        if not safe:
            return {"rows": rows, "value": 0, "overflow": True, "limit": limit}
        result = result * 10 + digit
    return {"rows": rows, "value": sign * result, "overflow": False, "limit": limit}


def palindrome_half_trace(x):
    """Palindrome Number without strings: move digits from the end of x onto a reversed number until the reversed half is at least as long as what is left, then compare the halves (dropping the middle digit when the length is odd)."""
    if x < 0 or (x % 10 == 0 and x != 0):
        return {"rows": [], "is_palindrome": False, "early": True}
    rest, half, rows = x, 0, []
    while rest > half:
        rest, digit = divmod(rest, 10)
        half = half * 10 + digit
        rows.append({"digit": digit, "rest": rest, "half": half})
    return {"rows": rows, "is_palindrome": rest == half or rest == half // 10, "early": False}


def binary_power_trace(base, exponent):
    """Pow(x, n) by iterative square-and-multiply: read the exponent's bits from the lowest, squaring the running power of the base each step and multiplying it into the result when the bit is 1. A negative exponent inverts the base first."""
    if exponent < 0:
        base, exponent = 1 / base, -exponent
    result, power, rows, multiplications = 1, base, [], 0
    position = 0
    while exponent:
        bit = exponent & 1
        if bit:
            result *= power
            multiplications += 1
        rows.append({"position": position, "bit": bit, "power": power, "result": result})
        exponent >>= 1
        if exponent:
            power *= power
            multiplications += 1
        position += 1
    return {"rows": rows, "value": result, "multiplications": multiplications}


def multiply_strings_trace(a, b):
    """Multiply Strings with a positions array: digit i of a times digit j of b lands in slot i + j + 1, its carry in slot i + j. steps[k] records one digit product and the slots afterwards."""
    slots = [0] * (len(a) + len(b))
    steps = []
    for i in range(len(a) - 1, -1, -1):
        for j in range(len(b) - 1, -1, -1):
            product = int(a[i]) * int(b[j])
            total = product + slots[i + j + 1]
            slots[i + j + 1] = total % 10
            slots[i + j] += total // 10
            steps.append({"i": i, "j": j, "product": product, "low": i + j + 1, "slots": slots[:]})
    product = "".join(map(str, slots)).lstrip("0") or "0"
    return {"steps": steps, "slots": slots, "product": product}


def column_title_trace(number):
    """Excel Sheet Column Title: bijective base 26 has digits 1..26 and no zero, so subtract one before each divmod to map the digit onto A..Z."""
    rows, letters = [], []
    while number:
        shifted = number - 1
        quotient, remainder = divmod(shifted, 26)
        letter = chr(ord("A") + remainder)
        rows.append({"number": number, "shifted": shifted, "remainder": remainder, "letter": letter, "next": quotient})
        letters.append(letter)
        number = quotient
    return {"rows": rows, "title": "".join(reversed(letters))}


def euclid_trace(a, b):
    """Euclid's algorithm: gcd(a, b) = gcd(b, a mod b), stopping when the second number is 0."""
    rows = []
    while b:
        rows.append({"a": a, "b": b, "remainder": a % b})
        a, b = b, a % b
    return {"rows": rows, "gcd": a}


def gcd_of_strings_of(first, second):
    """Greatest Common Divisor of Strings: a common divisor exists only when the two concatenation orders agree, and then the longest one has length gcd(len(first), len(second))."""
    if first + second != second + first:
        return ""
    return first[:math.gcd(len(first), len(second))]


def atoi_trace(text):
    """String to Integer (atoi) as a state machine: skip leading spaces, read at most one sign, then digits, clamping to the 32-bit range and stopping at the first other character."""
    rows, index, sign, value = [], 0, 1, 0
    while index < len(text) and text[index] == " ":
        rows.append({"char": " ", "state": "space", "value": 0})
        index += 1
    if index < len(text) and text[index] in "+-":
        sign = -1 if text[index] == "-" else 1
        rows.append({"char": text[index], "state": "sign", "value": 0})
        index += 1
    while index < len(text) and text[index].isdigit():
        value = value * 10 + int(text[index])
        clamped = value * sign > INT_MAX or value * sign < INT_MIN
        rows.append({"char": text[index], "state": "clamp" if clamped else "digit", "value": sign * value})
        if clamped:
            return {"rows": rows, "value": INT_MAX if sign > 0 else INT_MIN}
        index += 1
    if index < len(text):
        rows.append({"char": text[index], "state": "stop", "value": sign * value})
    return {"rows": rows, "value": sign * value}


ROMAN_VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


def roman_trace(text):
    """Roman to Integer: a symbol worth less than the one after it is subtracted, every other symbol is added."""
    rows, total = [], 0
    for index, symbol in enumerate(text):
        value = ROMAN_VALUES[symbol]
        following = ROMAN_VALUES[text[index + 1]] if index + 1 < len(text) else 0
        signed = -value if value < following else value
        total += signed
        rows.append({"symbol": symbol, "signed": signed, "total": total})
    return {"rows": rows, "value": total}


def plus_one_of(digits):
    """Plus One: add from the last digit; a 9 becomes 0 and carries left, and only all nines grow a new leading 1."""
    result = digits[:]
    for index in range(len(result) - 1, -1, -1):
        if result[index] < 9:
            result[index] += 1
            return result
        result[index] = 0
    return [1] + result


MASK_32 = 0xFFFFFFFF


def binary_of(n, width):
    """n's low `width` bits as a 0/1 string, most significant first."""
    return format(n & ((1 << width) - 1), "0%db" % width)


def xor_fold_trace(nums):
    """Single Number: XOR everything together; x ^ x = 0 and x ^ 0 = x, so every pair cancels and the lone value is left."""
    rows, acc = [], 0
    for value in nums:
        acc ^= value
        rows.append({"value": value, "acc": acc})
    return {"rows": rows, "value": acc}


def popcount_trace(n):
    """Number of 1 Bits: n & (n - 1) clears the lowest set bit, so the loop runs once per set bit."""
    rows = []
    while n:
        rows.append({"n": n, "lowest": n & -n, "next": n & (n - 1)})
        n &= n - 1
    return {"rows": rows, "count": len(rows)}


def counting_bits_table(n):
    """Counting Bits: bits(i) = bits(i >> 1) + (i & 1), since shifting right drops exactly the lowest bit."""
    counts, rows = [0] * (n + 1), []
    for i in range(n + 1):
        if i:
            counts[i] = counts[i >> 1] + (i & 1)
        rows.append({"i": i, "half": i >> 1, "low": i & 1, "count": counts[i]})
    return {"rows": rows, "counts": counts}


def add_without_plus_trace(a, b):
    """Sum of Two Integers: a ^ b is the sum without carries and (a & b) << 1 is the carries; repeat until no carry is left. Python ints are unbounded, so every step is masked to 32 bits and the result read back as signed."""
    a, b, rows = a & MASK_32, b & MASK_32, []
    while b:
        total, carry = a ^ b, ((a & b) << 1) & MASK_32
        rows.append({"a": a, "b": b, "sum": total, "carry": carry})
        a, b = total, carry
    return {"rows": rows, "value": a if a <= INT_MAX else a - (1 << 32)}


def reverse_bits_of(n):
    """Reverse Bits: shift the low bit out of n and into the result, 32 times."""
    result = 0
    for _ in range(32):
        result = (result << 1) | (n & 1)
        n >>= 1
    return result


def range_and_trace(left, right):
    """Bitwise AND of Numbers Range: any bit below the highest bit where left and right differ is 0 somewhere in the range, so the answer is their common prefix."""
    rows, shift = [], 0
    while left != right:
        rows.append({"left": left, "right": right, "shift": shift})
        left, right, shift = left >> 1, right >> 1, shift + 1
    rows.append({"left": left, "right": right, "shift": shift})
    return {"rows": rows, "value": left << shift}


def minimum_array_end_of(n, x):
    """Minimum Array End: every element must keep x's set bits, so the k-th smallest valid value writes k (here n - 1) into the zero bits of x, lowest first."""
    result, position, k, filled = x, 0, n - 1, []
    while k:
        if not x >> position & 1:
            if k & 1:
                result |= 1 << position
            filled.append({"position": position, "bit": k & 1})
            k >>= 1
        position += 1
    return {"value": result, "filled": filled}


def add_binary_of(a, b):
    """Add Binary: column addition from the right with a carry, in base two."""
    i, j, carry, digits = len(a) - 1, len(b) - 1, 0, []
    while i >= 0 or j >= 0 or carry:
        total = carry + (int(a[i]) if i >= 0 else 0) + (int(b[j]) if j >= 0 else 0)
        digits.append(str(total & 1))
        carry = total >> 1
        i, j = i - 1, j - 1
    return "".join(reversed(digits)) or "0"


def missing_number_xor(nums):
    """Missing Number: XOR every index 0..n with every value; each present number cancels with its index, leaving the missing one."""
    acc = len(nums)
    for index, value in enumerate(nums):
        acc ^= index ^ value
    return acc


def _merge_sort_counting(values):
    if len(values) <= 1:
        return values, 0
    middle = len(values) // 2
    left, left_count = _merge_sort_counting(values[:middle])
    right, right_count = _merge_sort_counting(values[middle:])
    merged, i, j, count = [], 0, 0, left_count + right_count
    while i < len(left) and j < len(right):
        count += 1
        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    return merged + left[i:] + right[j:], count


def two_sum_costs(nums, target):
    """The three Two Sum approaches an interview walks through, each counted in its own basic step: pairs checked, sort comparisons plus pointer moves, and dictionary lookups. Each finds the same pair of values."""
    pairs, found = 0, None
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            pairs += 1
            if nums[i] + nums[j] == target:
                found = (nums[i], nums[j])
                break
        if found:
            break
    ordered, comparisons = _merge_sort_counting(list(nums))
    low, high, moves = 0, len(ordered) - 1, 0
    while low < high and ordered[low] + ordered[high] != target:
        moves += 1
        if ordered[low] + ordered[high] < target:
            low += 1
        else:
            high -= 1
    seen, lookups, hashed = set(), 0, None
    for value in nums:
        lookups += 1
        if target - value in seen:
            hashed = (target - value, value)
            break
        seen.add(value)
    return {
        "brute": {"steps": pairs, "pair": found},
        "sorted": {"steps": comparisons + moves, "comparisons": comparisons, "moves": moves,
                   "pair": (ordered[low], ordered[high]) if low < high else None},
        "hashed": {"steps": lookups, "pair": hashed},
    }


def two_sum_growth(sizes):
    """two_sum_costs on 1..n with the answer the last two values, the worst case for the brute force."""
    rows = []
    for n in sizes:
        costs = two_sum_costs(list(range(1, n + 1)), 2 * n - 1)
        rows.append({"n": n, "brute": costs["brute"]["steps"], "sorted": costs["sorted"]["steps"], "hashed": costs["hashed"]["steps"]})
    return rows


def hash_two_sum_trace(nums, target):
    """The one-pass dictionary version: for each value, ask whether its complement was seen earlier, then remember the value's index."""
    seen, rows = {}, []
    for index, value in enumerate(nums):
        need = target - value
        rows.append({"index": index, "value": value, "need": need, "hit": seen.get(need), "seen": dict(seen)})
        if need in seen:
            return {"rows": rows, "answer": (seen[need], index)}
        seen[value] = index
    return {"rows": rows, "answer": None}


def buggy_kadane_counterexample(values=range(-2, 3), max_length=3):
    """The smallest input on which a maximum-subarray loop that starts its best at 0 disagrees with brute force, searching shortest arrays first. It shows why 'test the all-negative case' is on every checklist."""
    for length in range(1, max_length + 1):
        for nums in itertools.product(values, repeat=length):
            best, running = 0, 0
            for value in nums:
                running = max(value, running + value)
                best = max(best, running)
            correct = max(sum(nums[i:j]) for i in range(length) for j in range(i + 1, length + 1))
            if best != correct:
                return {"nums": list(nums), "buggy": best, "correct": correct}
    return None


SEGMENT_COMBINE = {"sum": lambda a, b: a + b, "min": min, "max": max}


def segment_tree_of(nums, combine="sum"):
    """A recursive segment tree: node 1 covers the whole array and node v's children 2v and 2v + 1 cover its two halves. Returns the nodes in index order."""
    op = SEGMENT_COMBINE[combine]
    nodes = {}

    def build(node, lo, hi, depth):
        if lo == hi:
            value = nums[lo]
        else:
            mid = (lo + hi) // 2
            value = op(build(2 * node, lo, mid, depth + 1), build(2 * node + 1, mid + 1, hi, depth + 1))
        nodes[node] = {"node": node, "lo": lo, "hi": hi, "value": value, "depth": depth}
        return value

    build(1, 0, len(nums) - 1, 0)
    return [nodes[node] for node in sorted(nodes)]


def segment_query_trace(nums, left, right, combine="sum"):
    """Every node a range query visits, in visit order: a node outside [left, right] contributes nothing, one inside contributes its stored value, and one that straddles a bound splits into its children."""
    tree = {entry["node"]: entry for entry in segment_tree_of(nums, combine)}
    return _trace_query(tree, left, right, SEGMENT_COMBINE[combine])


def _trace_query(tree, left, right, op):
    visits = []

    def query(node):
        entry = tree[node]
        if entry["hi"] < left or right < entry["lo"]:
            visits.append({**entry, "kind": "outside", "contribution": None})
            return None
        if left <= entry["lo"] and entry["hi"] <= right:
            visits.append({**entry, "kind": "inside", "contribution": entry["value"]})
            return entry["value"]
        visits.append({**entry, "kind": "split", "contribution": None})
        parts = [part for part in (query(2 * node), query(2 * node + 1)) if part is not None]
        return parts[0] if len(parts) == 1 else op(*parts)

    value = query(1)
    return {"visits": visits, "value": value, "inside": [v["node"] for v in visits if v["kind"] == "inside"]}


def segment_update_trace(nums, index, value, combine="sum"):
    """A point update: overwrite the leaf, then recombine each ancestor on the way back to the root. Only the nodes on that one path change."""
    before = {entry["node"]: entry for entry in segment_tree_of(nums, combine)}
    updated = list(nums)
    updated[index] = value
    after = {entry["node"]: entry for entry in segment_tree_of(updated, combine)}
    node = next(n for n, entry in before.items() if entry["lo"] == entry["hi"] == index)
    path = []
    while node:
        path.append({"node": node, "lo": before[node]["lo"], "hi": before[node]["hi"],
                     "old": before[node]["value"], "new": after[node]["value"]})
        node //= 2
    changed = sorted(n for n in before if before[n]["value"] != after[n]["value"])
    return {"path": path, "nums": updated, "changed": changed}


def segment_tree_sizes(sizes):
    """For each n: nodes in the tree, the largest node index (why arrays are sized 4n) and the most nodes any single range query visits, found by trying every range."""
    rows = []
    for n in sizes:
        tree = segment_tree_of([0] * n)
        by_node = {entry["node"]: entry for entry in tree}
        op = SEGMENT_COMBINE["sum"]
        worst = max(
            len(_trace_query(by_node, left, right, op)["visits"])
            for left in range(n) for right in range(left, n)
        )
        rows.append({"n": n, "nodes": len(tree), "largest_index": tree[-1]["node"],
                     "worst_visits": worst, "depth": max(1, (n - 1).bit_length())})
    return rows


def fenwick_tree_of(nums):
    """A Fenwick tree over nums, 1-indexed: slot i stores the sum of the lowbit(i) values ending at position i."""
    tree = [0] * (len(nums) + 1)
    for i, value in enumerate(nums, 1):
        j = i
        while j < len(tree):
            tree[j] += value
            j += j & -j
    return [
        {"i": i, "binary": format(i, "b").zfill(len(nums).bit_length()), "lowbit": i & -i,
         "lo": i - (i & -i) + 1, "hi": i, "value": tree[i]}
        for i in range(1, len(tree))
    ]


def fenwick_prefix_trace(nums, i):
    """prefix(i): add slot i, then strip its lowest set bit and repeat until i is 0. Each slot covers the block just left of the previous one."""
    slots = {entry["i"]: entry for entry in fenwick_tree_of(nums)}
    steps, total = [], 0
    while i > 0:
        total += slots[i]["value"]
        steps.append({**slots[i], "running": total, "next": i - (i & -i)})
        i -= i & -i
    return {"steps": steps, "total": total}


def fenwick_update_trace(nums, i, delta):
    """add(i, delta): fix slot i, then add its lowest set bit to reach the next slot whose block also contains position i."""
    before = {entry["i"]: entry for entry in fenwick_tree_of(nums)}
    updated = list(nums)
    updated[i - 1] += delta
    after = {entry["i"]: entry for entry in fenwick_tree_of(updated)}
    steps = []
    while i <= len(nums):
        steps.append({**before[i], "old": before[i]["value"], "new": after[i]["value"], "next": i + (i & -i)})
        i += i & -i
    changed = [j for j in before if before[j]["value"] != after[j]["value"]]
    return {"steps": steps, "nums": updated, "changed": changed}


def fenwick_count_smaller_trace(nums):
    """For each element, how many later elements are smaller: walk from the right, ask the tree how many ranks below this one have been seen, then record this rank."""
    ranks = {value: rank for rank, value in enumerate(sorted(set(nums)), 1)}
    tree = [0] * (len(ranks) + 1)
    rows, counts = [], [0] * len(nums)
    for index in range(len(nums) - 1, -1, -1):
        rank = ranks[nums[index]]
        i, smaller = rank - 1, 0
        while i > 0:
            smaller += tree[i]
            i -= i & -i
        counts[index] = smaller
        i = rank
        while i < len(tree):
            tree[i] += 1
            i += i & -i
        rows.append({"index": index, "value": nums[index], "rank": rank, "smaller": smaller,
                     "seen": sorted(nums[index:])})
    return {"ranks": ranks, "rows": rows, "counts": counts}


def fenwick_costs(sizes):
    """For each n, the most slots any prefix query or point update touches, found by trying every position, against the bit length of n."""
    rows = []
    for n in sizes:
        prefix = max(bin(i).count("1") for i in range(1, n + 1))
        update = 0
        for i in range(1, n + 1):
            steps, j = 0, i
            while j <= n:
                steps += 1
                j += j & -j
            update = max(update, steps)
        rows.append({"n": n, "prefix": prefix, "updates": update, "bits": n.bit_length()})
    return rows


def failure_table(pattern):
    """KMP's failure function: for each prefix of the pattern, the length of its longest proper prefix that is also a suffix."""
    lps = [0] * len(pattern)
    length = 0
    for i in range(1, len(pattern)):
        while length and pattern[i] != pattern[length]:
            length = lps[length - 1]
        if pattern[i] == pattern[length]:
            length += 1
        lps[i] = length
    return [{"i": i, "char": ch, "lps": lps[i], "border": pattern[:lps[i]]} for i, ch in enumerate(pattern)]


def kmp_search_trace(text, pattern):
    """One row per text character: j is how much of the pattern is matched before it, each fallback j = lps[j - 1] on a mismatch, and j after it."""
    lps = [row["lps"] for row in failure_table(pattern)]
    steps, matches, comparisons, j = [], [], 0, 0
    for i, ch in enumerate(text):
        before, fallbacks = j, []
        while True:
            comparisons += 1
            if ch == pattern[j]:
                j += 1
                break
            if j == 0:
                break
            j = lps[j - 1]
            fallbacks.append(j)
        match = None
        if j == len(pattern):
            match = i - j + 1
            matches.append(match)
            j = lps[j - 1]
        steps.append({"i": i, "char": ch, "before": before, "fallbacks": fallbacks, "after": j, "match": match})
    return {"steps": steps, "matches": matches, "comparisons": comparisons}


def naive_search_comparisons(text, pattern):
    """Character comparisons made by checking every start and stopping at the first mismatch."""
    comparisons, matches = 0, []
    for start in range(len(text) - len(pattern) + 1):
        for k, ch in enumerate(pattern):
            comparisons += 1
            if text[start + k] != ch:
                break
        else:
            matches.append(start)
    return {"comparisons": comparisons, "matches": matches}


def string_search_costs(cases):
    """Comparisons for naive search against KMP on texts of n a's with a pattern of m - 1 a's then b, the naive method's worst case."""
    rows = []
    for n, m in cases:
        text, pattern = "a" * n, "a" * (m - 1) + "b"
        rows.append({"n": n, "m": m, "naive": naive_search_comparisons(text, pattern)["comparisons"],
                     "kmp": kmp_search_trace(text, pattern)["comparisons"]})
    return rows


def rabin_karp_trace(text, pattern, base=26, mod=11):
    """Rolling hashes of every window, letters valued a = 1 onward. A matching hash is only a candidate; comparing the characters tells a real match from a collision."""
    m = len(pattern)
    value = {ch: ord(ch) - ord("a") + 1 for ch in set(text + pattern)}
    high = pow(base, m - 1, mod)
    target = 0
    for ch in pattern:
        target = (target * base + value[ch]) % mod
    windows, h = [], 0
    for ch in text[:m]:
        h = (h * base + value[ch]) % mod
    for start in range(len(text) - m + 1):
        if start:
            h = ((h - value[text[start - 1]] * high) * base + value[text[start + m - 1]]) % mod
        window = text[start:start + m]
        windows.append({"start": start, "window": window, "hash": h,
                        "candidate": h == target, "match": h == target and window == pattern})
    return {"target": target, "windows": windows, "high": high,
            "matches": [w["start"] for w in windows if w["match"]],
            "collisions": [w["start"] for w in windows if w["candidate"] and not w["match"]]}


def assignment_dp_trace(cost):
    """Assignment by DP over subsets: dp[mask] is the cheapest way to give the first popcount(mask) workers the jobs whose bits are set in mask."""
    n = len(cost)
    full = (1 << n) - 1
    dp = [math.inf] * (1 << n)
    choice = [None] * (1 << n)
    dp[0] = 0
    for mask in range(1 << n):
        if dp[mask] == math.inf:
            continue
        worker = bin(mask).count("1")
        if worker == n:
            continue
        for job in range(n):
            if not mask >> job & 1:
                bigger = mask | 1 << job
                if dp[mask] + cost[worker][job] < dp[bigger]:
                    dp[bigger] = dp[mask] + cost[worker][job]
                    choice[bigger] = (mask, job)
    rows = []
    for mask in sorted(range(1 << n), key=lambda m: (bin(m).count("1"), m)):
        previous, job = choice[mask] if choice[mask] else (None, None)
        rows.append({"mask": mask, "bits": binary_of(mask, n), "jobs": [j for j in range(n) if mask >> j & 1],
                     "workers": bin(mask).count("1"), "cost": dp[mask], "from": previous, "job": job})
    path, mask = [], full
    while mask:
        previous, job = choice[mask]
        path.append({"worker": bin(previous).count("1"), "job": job, "mask": mask, "from": previous})
        mask = previous
    path.reverse()
    greedy, taken = [], 0
    for worker in range(n):
        job = min((j for j in range(n) if not taken >> j & 1), key=lambda j: cost[worker][j])
        taken |= 1 << job
        greedy.append(job)
    return {"rows": rows, "best": dp[full], "path": path, "greedy": greedy,
            "greedy_cost": sum(cost[w][j] for w, j in enumerate(greedy))}


def held_karp_of(dist):
    """Held-Karp: dp[(mask, end)] is the shortest path that starts at city 0, visits exactly the cities in mask and stops at end."""
    n = len(dist)
    dp = {(1, 0): (0, None)}
    for mask in range(1, 1 << n):
        if not mask & 1:
            continue
        for end in range(n):
            if (mask, end) not in dp:
                continue
            here = dp[(mask, end)][0]
            for city in range(1, n):
                if mask >> city & 1:
                    continue
                key = (mask | 1 << city, city)
                if key not in dp or here + dist[end][city] < dp[key][0]:
                    dp[key] = (here + dist[end][city], end)
    full = (1 << n) - 1
    closing = [{"end": end, "path": dp[(full, end)][0], "back": dist[end][0],
                "total": dp[(full, end)][0] + dist[end][0]} for end in range(1, n)]
    best = min(closing, key=lambda row: row["total"])
    tour, mask, end = [0], full, best["end"]
    while end is not None and mask != 1:
        tour.append(end)
        previous = dp[(mask, end)][1]
        mask ^= 1 << end
        end = previous
    tour.append(0)
    tour.reverse()
    states, mask = [], 0
    for city in tour[:-1]:
        mask |= 1 << city
        states.append({"mask": mask, "bits": binary_of(mask, n), "end": city, "cost": dp[(mask, city)][0]})
    rows = [{"mask": mask, "bits": binary_of(mask, n), "cities": [c for c in range(n) if mask >> c & 1],
             "end": end, "cost": cost, "from": previous}
            for (mask, end), (cost, previous) in sorted(dp.items(), key=lambda item: (bin(item[0][0]).count("1"), item[0][0], item[0][1]))]
    return {"rows": rows, "closing": closing, "best": best["total"], "tour": tour, "states": states}


def submasks_of(mask):
    """Every submask of mask, largest first, by the sub = (sub - 1) & mask step, ending with 0."""
    result, sub = [], mask
    while True:
        result.append(sub)
        if sub == 0:
            return result
        sub = (sub - 1) & mask


def bitmask_state_counts(sizes):
    """Work for n items: every order (n!), every set of chosen items with a last item (n^2 * 2^n), and every set alone (n * 2^n)."""
    return [{"n": n, "orders": math.factorial(n), "held_karp": n * n * 2 ** n,
             "assignment": n * 2 ** n, "submask_pairs": 3 ** n} for n in sizes]


def problem_url(slug):
    return f"https://leetcode.com/problems/{slug}/"


def ready_pages():
    return [page for page in PAGES if page["ready"]]


def pages_by_area():
    return [
        {"area": area, "pages": [page for page in PAGES if page["area"] == area["slug"]]}
        for area in AREAS
    ]


def connections(slug):
    by_slug = {page["slug"]: page for page in PAGES}
    page = by_slug[slug]
    return {
        "prerequisites": [by_slug[prerequisite] for prerequisite in page["prerequisites"]],
        "leads_to": [entry for entry in PAGES if slug in entry["prerequisites"]],
    }


def learning_path():
    by_slug = {page["slug"]: page for page in PAGES}
    return [
        {"title": step["title"], "pages": [by_slug[slug] for slug in step["slugs"]]}
        for step in LEARNING_PATH
    ]


def problems_for(slug):
    return sorted(
        (problem for problem in PROBLEMS if problem["home"] == slug),
        key=lambda problem: (["Easy", "Medium", "Hard"].index(problem["difficulty"]), problem["number"]),
    )


def problems_also_using(slug):
    return sorted(
        (problem for problem in PROBLEMS if slug in problem["patterns"]),
        key=lambda problem: (["Easy", "Medium", "Hard"].index(problem["difficulty"]), problem["number"]),
    )


def coverage():
    ready = {page["slug"] for page in ready_pages()}
    result = []
    for entry in LISTS:
        on_list = [problem for problem in PROBLEMS if entry["slug"] in problem["lists"]]
        covered = sum(1 for problem in on_list if problem["home"] in ready)
        result.append({**entry, "known": len(on_list), "covered": covered})
    return result


def find_area(slug):
    return next((area for area in AREAS if area["slug"] == slug), None)


def find_page(slug):
    return next((page for page in ready_pages() if page["slug"] == slug), None)


def table_of_contents(html):
    return [
        {"level": int(level), "id": anchor, "text": unescape(_TAG.sub("", text)).strip()}
        for level, anchor, text in _HEADING.findall(html)
    ]


def _neighbours(slug):
    pages = ready_pages()
    slugs = [page["slug"] for page in pages]
    if slug not in slugs:
        return None, None
    position = slugs.index(slug)
    previous = pages[position - 1] if position > 0 else None
    following = pages[position + 1] if position + 1 < len(pages) else None
    return previous, following


def render(slug, render_template):
    if slug is None:
        page = None
        template = "leetcode/index.html"
    else:
        page = find_page(slug)
        if page is None:
            return None
        template = f"leetcode/{slug}.html"

    previous, following = _neighbours(slug)
    context = {
        "page": page,
        "pages": PAGES,
        "areas": AREAS,
        "lists": LISTS,
        "pages_by_area": pages_by_area(),
        "area": find_area(page["area"]) if page else None,
        "connections": connections(page["slug"]) if page else None,
        "learning_path": learning_path(),
        "ready_slugs": {entry["slug"] for entry in ready_pages()},
        "problems": problems_for(page["slug"]) if page else [],
        "also_using": problems_also_using(page["slug"]) if page else [],
        "growth_rows": growth_rows,
        "budget_table": budget_table,
        "doubling_append_costs": doubling_append_costs,
        "nested_pair_count": nested_pair_count,
        "halving_steps": halving_steps,
        "heap_push_trace": heap_push_trace,
        "bisect_left_steps": bisect_left_steps,
        "front_removal_moves": front_removal_moves,
        "fib_call_tree": fib_call_tree,
        "fib_call_counts": fib_call_counts,
        "fast_power_trace": fast_power_trace,
        "two_sum_trace": two_sum_trace,
        "bucket_layout": bucket_layout,
        "consecutive_runs": consecutive_runs,
        "letter_count_rows": letter_count_rows,
        "majority_vote_trace": majority_vote_trace,
        "frequency_buckets": frequency_buckets,
        "anagram_groups": anagram_groups,
        "prefix_table": prefix_table,
        "range_sum": range_sum,
        "subarray_sum_trace": subarray_sum_trace,
        "product_except_self": product_except_self,
        "prefix_table_2d": prefix_table_2d,
        "rectangle_sum": rectangle_sum,
        "compact_trace": compact_trace,
        "rotate_stages": rotate_stages,
        "next_permutation_steps": next_permutation_steps,
        "cyclic_placement_trace": cyclic_placement_trace,
        "converging_pair_trace": converging_pair_trace,
        "container_trace": container_trace,
        "three_sum_triples": three_sum_triples,
        "window_sum_trace": window_sum_trace,
        "anagram_window_trace": anagram_window_trace,
        "near_duplicate_trace": near_duplicate_trace,
        "longest_unique_trace": longest_unique_trace,
        "shortest_subarray_trace": shortest_subarray_trace,
        "replacement_window_trace": replacement_window_trace,
        "bracket_trace": bracket_trace,
        "min_stack_trace": min_stack_trace,
        "rpn_trace": rpn_trace,
        "next_warmer_trace": next_warmer_trace,
        "histogram_trace": histogram_trace,
        "window_max_trace": window_max_trace,
        "lower_bound_trace": lower_bound_trace,
        "rotated_search_trace": rotated_search_trace,
        "rotated_min_trace": rotated_min_trace,
        "eating_hours": eating_hours,
        "min_speed_trace": min_speed_trace,
        "ship_capacity_trace": ship_capacity_trace,
        "median_partition_trace": median_partition_trace,
        "reverse_list_trace": reverse_list_trace,
        "merge_sorted_trace": merge_sorted_trace,
        "remove_nth_from_end_trace": remove_nth_from_end_trace,
        "floyd_trace": floyd_trace,
        "middle_trace": middle_trace,
        "lru_trace": lru_trace,
        "copy_random_trace": copy_random_trace,
        "freq_stack_trace": freq_stack_trace,
        "tree_orders": tree_orders,
        "tree_layout": tree_layout,
        "tree_height_trace": tree_height_trace,
        "max_path_sum_trace": max_path_sum_trace,
        "tree_bfs_info": tree_bfs_info,
        "bst_validate_trace": bst_validate_trace,
        "bst_kth_smallest": bst_kth_smallest,
        "bst_lca_path": bst_lca_path,
        "bst_delete": bst_delete,
        "build_from_traversals": build_from_traversals,
        "tree_serialize": tree_serialize,
        "tree_deserialize": tree_deserialize,
        "sorted_array_to_tree": sorted_array_to_tree,
        "trie_layout": trie_layout,
        "trie_lookup": trie_lookup,
        "trie_words_under": trie_words_under,
        "trie_wildcard_trace": trie_wildcard_trace,
        "heap_build_trace": heap_build_trace,
        "heap_pop_trace": heap_pop_trace,
        "heapify_compare": heapify_compare,
        "heap_layout": heap_layout,
        "last_stone_trace": last_stone_trace,
        "top_k_largest_trace": top_k_largest_trace,
        "top_k_frequent_trace": top_k_frequent_trace,
        "closest_points_trace": closest_points_trace,
        "merge_k_trace": merge_k_trace,
        "running_median_trace": running_median_trace,
        "ipo_trace": ipo_trace,
        "quickselect_trace": quickselect_trace,
        "kth_largest_target": kth_largest_target,
        "backtrack_tree": backtrack_tree,
        "subsets_of": subsets_of,
        "permutations_of": permutations_of,
        "subsets_with_duplicates": subsets_with_duplicates,
        "combinations_of": combinations_of,
        "parentheses_of": parentheses_of,
        "combination_sum_of": combination_sum_of,
        "n_queens_of": n_queens_of,
        "word_search_of": word_search_of,
        "palindrome_partitions_of": palindrome_partitions_of,
        "adjacency_list": adjacency_list,
        "graph_walks": graph_walks,
        "connected_components_of": connected_components_of,
        "directed_cycle_of": directed_cycle_of,
        "word_ladder_of": word_ladder_of,
        "clone_graph_of": clone_graph_of,
        "union_find_trace": union_find_trace,
        "dijkstra_trace": dijkstra_trace,
        "kruskal_trace": kruskal_trace,
        "prim_trace": prim_trace,
        "connect_points_cost_of": connect_points_cost_of,
        "critical_edges_of": critical_edges_of,
        "euler_kind_of": euler_kind_of,
        "hierholzer_trace": hierholzer_trace,
        "greedy_walk_of": greedy_walk_of,
        "fib_call_tally": fib_call_tally,
        "fib_memo_calls": fib_memo_calls,
        "fib_table_of": fib_table_of,
        "triangle_dp_of": triangle_dp_of,
        "climb_table_of": climb_table_of,
        "min_cost_climb_of": min_cost_climb_of,
        "house_robber_trace": house_robber_trace,
        "circular_robber_of": circular_robber_of,
        "decode_ways_trace": decode_ways_trace,
        "max_product_trace": max_product_trace,
        "tribonacci_of": tribonacci_of,
        "integer_break_of": integer_break_of,
        "stone_game_three_of": stone_game_three_of,
        "subset_sum_trace": subset_sum_trace,
        "coin_change_trace": coin_change_trace,
        "coin_ways_of": coin_ways_of,
        "greedy_coin_count": greedy_coin_count,
        "word_break_table": word_break_table,
        "target_sum_of": target_sum_of,
        "palindrome_table_of": palindrome_table_of,
        "expand_centers_trace": expand_centers_trace,
        "manacher_of": manacher_of,
        "lis_dp_trace": lis_dp_trace,
        "patience_trace": patience_trace,
        "lis_count_of": lis_count_of,
        "grid_paths_table": grid_paths_table,
        "lcs_table": lcs_table,
        "burst_balloons_table": burst_balloons_table,
        "stone_game_diff_table": stone_game_diff_table,
        "stone_game_two_value": stone_game_two_value,
        "stock_cooldown_table": stock_cooldown_table,
        "jump_reach_trace": jump_reach_trace,
        "kadane_trace": kadane_trace,
        "circular_max_subarray": circular_max_subarray,
        "max_product_pairs": max_product_pairs,
        "merge_intervals_trace": merge_intervals_trace,
        "insert_interval_parts": insert_interval_parts,
        "first_conflict_of": first_conflict_of,
        "room_sweep_trace": room_sweep_trace,
        "rooms_heap_trace": rooms_heap_trace,
        "car_pool_trace": car_pool_trace,
        "common_free_time_of": common_free_time_of,
        "min_interval_queries_trace": min_interval_queries_trace,
        "transpose_of": transpose_of,
        "rotate_matrix_stages": rotate_matrix_stages,
        "rotation_cycles": rotation_cycles,
        "spiral_trace": spiral_trace,
        "set_zeroes_trace": set_zeroes_trace,
        "min_jumps_levels": min_jumps_levels,
        "gas_station_trace": gas_station_trace,
        "straights_groups": straights_groups,
        "stock_unlimited_states": stock_unlimited_states,
        "target_sum_states": target_sum_states,
        "edit_distance_table": edit_distance_table,
        "interleave_table": interleave_table,
        "distinct_subsequences_table": distinct_subsequences_table,
        "regex_match_table": regex_match_table,
        "min_path_sum_table": min_path_sum_table,
        "maximal_square_table": maximal_square_table,
        "longest_increasing_path_of": longest_increasing_path_of,
        "bellman_ford_rounds": bellman_ford_rounds,
        "cheapest_flights_of": cheapest_flights_of,
        "has_negative_cycle_of": has_negative_cycle_of,
        "shortest_path_to": shortest_path_to,
        "network_delay_of": network_delay_of,
        "minimum_effort_of": minimum_effort_of,
        "swim_in_water_of": swim_in_water_of,
        "negative_edge_counterexample": negative_edge_counterexample,
        "is_valid_tree_of": is_valid_tree_of,
        "forest_layout_of": forest_layout_of,
        "accounts_merge_of": accounts_merge_of,
        "gcd_traversal_of": gcd_traversal_of,
        "kahn_order_of": kahn_order_of,
        "dfs_topological_order_of": dfs_topological_order_of,
        "alien_order_of": alien_order_of,
        "min_height_roots_of": min_height_roots_of,
        "grid_islands_of": grid_islands_of,
        "grid_distance_from_zeros": grid_distance_from_zeros,
        "rotting_minutes_of": rotting_minutes_of,
        "flood_fill_of": flood_fill_of,
        "pacific_atlantic_of": pacific_atlantic_of,
        "merge_strategy_costs": merge_strategy_costs,
        "smallest_range_trace": smallest_range_trace,
        "reverse_digits_trace": reverse_digits_trace,
        "palindrome_half_trace": palindrome_half_trace,
        "binary_power_trace": binary_power_trace,
        "multiply_strings_trace": multiply_strings_trace,
        "column_title_trace": column_title_trace,
        "euclid_trace": euclid_trace,
        "gcd_of_strings_of": gcd_of_strings_of,
        "atoi_trace": atoi_trace,
        "roman_trace": roman_trace,
        "plus_one_of": plus_one_of,
        "MASK_32": MASK_32,
        "binary_of": binary_of,
        "xor_fold_trace": xor_fold_trace,
        "popcount_trace": popcount_trace,
        "counting_bits_table": counting_bits_table,
        "add_without_plus_trace": add_without_plus_trace,
        "reverse_bits_of": reverse_bits_of,
        "range_and_trace": range_and_trace,
        "minimum_array_end_of": minimum_array_end_of,
        "add_binary_of": add_binary_of,
        "missing_number_xor": missing_number_xor,
        "two_sum_costs": two_sum_costs,
        "two_sum_growth": two_sum_growth,
        "hash_two_sum_trace": hash_two_sum_trace,
        "buggy_kadane_counterexample": buggy_kadane_counterexample,
        "segment_tree_of": segment_tree_of,
        "segment_query_trace": segment_query_trace,
        "segment_update_trace": segment_update_trace,
        "segment_tree_sizes": segment_tree_sizes,
        "fenwick_tree_of": fenwick_tree_of,
        "fenwick_prefix_trace": fenwick_prefix_trace,
        "fenwick_update_trace": fenwick_update_trace,
        "fenwick_count_smaller_trace": fenwick_count_smaller_trace,
        "fenwick_costs": fenwick_costs,
        "failure_table": failure_table,
        "kmp_search_trace": kmp_search_trace,
        "naive_search_comparisons": naive_search_comparisons,
        "string_search_costs": string_search_costs,
        "rabin_karp_trace": rabin_karp_trace,
        "assignment_dp_trace": assignment_dp_trace,
        "held_karp_of": held_karp_of,
        "submasks_of": submasks_of,
        "bitmask_state_counts": bitmask_state_counts,
        "coverage": coverage(),
        "problem_url": problem_url,
        "previous_page": previous,
        "next_page": following,
    }
    content = render_template(template, **context)
    intro, separator, body = content.partition("</header>")
    if not separator:
        intro, body = "", content
    else:
        intro += separator
    return render_template(
        "leetcode/base.html",
        intro=intro,
        content=body,
        toc=table_of_contents(body),
        **context,
    )
