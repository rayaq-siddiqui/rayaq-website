# rayaq.ca/leetcode — build progress

This is the running log for the leetcode Routine. Read it first and update it last. The
contract is `specs/leetcode.md` (spec v1, read-only without the owner's say-so). This file
records where the build actually stands.

**Last updated:** 2026-12-26 (nineteenth audit run). All 58 pages are ready and the queue is empty. This audit re-read the 17 pages rewritten on 2026-12-19 and fixed seven of them where the prose no longer matched the new values. So **the next run is another audit run** (spec §8.1). This session had no `update_trigger` tool either (see Known gaps). Before any other work, the next run moves this Routine to weekly: `update_trigger` on `trig_01XkmtUwbN1iL5esk5KeGRPa` with `CRON_TZ=America/Los_Angeles 14 4 * * 2`.

## The Routine

"rayaq.ca/leetcode — pattern reference agent" runs every 5 hours in a fresh session (spec §8),
weekly once the build is complete, and pushes straight to `main`. The phone check before each push is
`NODE_PATH=$(npm root -g) node tools/leetcode/check_mobile.js / /leetcode <ready pages>`.

## Research

- [x] Blind 75 in `PROBLEMS` (75 problems), sources recorded below
- [x] Grind 169 in `PROBLEMS` (169 problems), sources recorded below
- [x] NeetCode 150 in `PROBLEMS` (150 problems), sources recorded below
- [x] NeetCode 250 in `PROBLEMS` (250 problems), sources recorded below
- [x] Every problem has a `home` page and a one-line original `insight`

### Sources

| List | Source URL | Accessed | Size |
|---|---|---|---|
| Blind 75 | https://github.com/neetcode-gh/leetcode/blob/main/.problemSiteData.json (`blind75` flag) | 2026-10-08 | 75 |
| Blind 75 | https://github.com/wislertt/leetcode-py (`.claude/.dev/problem_lists/blind_75.py`) | 2026-10-08 | 75 |
| Blind 75 | https://github.com/open-minded13/leetcode-blind-75-solutions (README; cross-check only) | 2026-10-08 | 68 |
| Grind 169 | https://github.com/wislertt/leetcode-py (`.claude/.dev/problem_lists/grind.py`) | 2026-10-08 | 169 |
| Grind 169 | https://github.com/open-minded13/leetcode-grind-169-solutions (README, Parts 1–16) | 2026-10-08 | 169 |
| NeetCode 150 | https://github.com/neetcode-gh/leetcode/blob/main/.problemSiteData.json (`neetcode150` flag) | 2026-10-08 | 150 |
| NeetCode 150 | https://github.com/wislertt/leetcode-py (`.claude/.dev/problem_lists/neetcode_150.py`) | 2026-10-08 | 150 |
| NeetCode 250 | https://github.com/wislertt/leetcode-py (`.claude/.dev/problem_lists/neetcode_250.py`) | 2026-10-08 | 250 |
| NeetCode 250 | https://github.com/ascherj/neetcode-250-guide (`neetcode_250_complete.json`) | 2026-10-08 | 250 |
| Titles, slugs, difficulty | https://github.com/wislertt/leetcode-py (per-problem JSON `problem_title`), cross-checked with the sources above | 2026-10-08 | 297 |

## Coverage

| List | Problems with a ready home | Size |
|---|---|---|
| Blind 75 | 75 | 75 |
| Grind 169 | 169 | 169 |
| NeetCode 150 | 150 | 150 |
| NeetCode 250 | 250 | 250 |

## Queue

Prerequisites come first (tested). `✓` marks ready pages; `← next` marks the next page to
build once research is done.

1. `complexity-analysis` ✓
2. `python-toolkit` ✓
3. `recursion` ✓
4. `hash-maps-and-sets` ✓
5. `counting-and-bucketing` ✓
6. `prefix-sums` ✓
7. `in-place-array-tricks` ✓
8. `two-pointers` ✓
9. `fixed-size-window` ✓
10. `variable-size-window` ✓
11. `stack` ✓
12. `monotonic-stack` ✓
13. `binary-search` ✓
14. `binary-search-on-answer` ✓
15. `linked-list-basics` ✓
16. `fast-slow-pointers` ✓
17. `linked-list-design` ✓
18. `tree-dfs` ✓
19. `tree-bfs` ✓
20. `binary-search-trees` ✓
21. `tree-construction` ✓
22. `tries` ✓
23. `heaps` ✓
24. `top-k-elements` ✓
25. `k-way-merge` ✓
26. `two-heaps` ✓
27. `quickselect` ✓
28. `subsets-and-permutations` ✓
29. `constraint-backtracking` ✓
30. `graph-traversal` ✓
31. `grid-graphs` ✓
32. `topological-sort` ✓
33. `union-find` ✓
34. `dijkstra` ✓
35. `bellman-ford` ✓
36. `minimum-spanning-trees` ✓
37. `eulerian-paths` ✓
38. `dp-fundamentals` ✓
39. `linear-dp` ✓
40. `knapsack-dp` ✓
41. `palindrome-dp` ✓
42. `longest-increasing-subsequence` ✓
43. `grid-dp` ✓
44. `string-dp` ✓
45. `interval-dp` ✓
46. `state-machine-dp` ✓
47. `greedy` ✓
48. `kadanes-algorithm` ✓
49. `interval-merging` ✓
50. `sweep-line` ✓
51. `matrix-manipulation` ✓
52. `number-math` ✓
53. `bit-manipulation` ✓
54. `interview-approach` ✓
55. `segment-trees` ✓
56. `fenwick-trees` ✓
57. `string-matching` ✓
58. `bitmask-dp` ✓

## Decisions

- **Scaffolding (2026-10-08).** The registry follows the NeetCode roadmap's 18 topics, plus
  *Foundations* and *Beyond the interview*. Pages teach patterns, not problems; each problem
  has exactly one home page. The section reuses `jj.css` for layout, like `/ml-models`.
- **Owner answers (2026-10-08).** Coverage adds **NeetCode 250** as a fourth list (spec v1
  updated with the owner's approval). Page code stays Python only. Once an audit run finds no
  gaps, the Routine moves itself to weekly audits. Notifications stay push.
- **Three pages per build run (2026-10-08, owner).** A build run does not stop until it has
  built three queue items (or emptied the queue), pushing after each one. (Briefly five,
  then lowered to three the same day.)
- **Page helpers (2026-10-08).** Each page's worked-example helpers live in `leetcode_docs.py`
  and are passed to templates through `render()`'s context; list problems render through the
  shared `leetcode/_problems.html` partial (home problems by difficulty with list badges and
  insights, then the "also uses" list). Pages are marked ready by adding their slug to `READY`.
- **Research reconciliation (2026-10-08).** The list sites (leetcode.com, neetcode.io,
  techinterviewhandbook.org) are blocked by the network policy, so every list comes from two
  independent GitHub-hosted sources that agree exactly (see Sources). Blind 75 follows
  NeetCode's version (39 Combination Sum); open-minded13's README omits the seven premium
  problems and uses 377 Combination Sum IV instead, and was used only as a cross-check.
  Grind 169 excludes the "Additional Exercises" beyond Part 16. Union: 297 problems.
  Edit Distance (72) is Medium (two sources against one); 242 Valid Anagram is Easy; title
  casing follows LeetCode's (e.g. "Remove Duplicates from Sorted Array").
- **Homes (2026-10-08).** Every problem has one home; no pages were added, split or merged.
  Seven pages own no problems by design and teach through `patterns` and prose instead:
  `complexity-analysis`, `dp-fundamentals`, `interview-approach`, `segment-trees`,
  `fenwick-trees`, `string-matching`, `bitmask-dp`.

- **Pull before every change (2026-10-09, owner).** The Routine fetches and
  rebases with jj (steps in `AGENTS.md`) before it starts each page or any other development, not only at the start of a
  run, and re-reads this file if anything came in.

- **Audit checks (2026-10-12).** Audit runs render every ready page and check internal links and
  `#anchors`, problem link format, home and "also uses" problems, the quiz count and the
  references. Spec §6's textbook list (CLRS, Skiena, Sedgewick & Wayne) is read as all three per
  page, and `test_ready_page_follows_the_format` now enforces it. Sedgewick & Wayne section
  numbers were checked against the `Section x.y` headers in the algs4 sources on GitHub.
- **Worked-example tables (2026-10-12).** Spec §6's "traced step by step in a table" is read as
  an HTML `<table>` inside the `worked-example` section; an SVG drawn as a grid elsewhere on the
  page does not count. `test_ready_page_follows_the_format` now enforces it.
- **Brute-force baselines (2026-10-12).** Spec §6's "the brute-force baseline" is read as an
  explicit mention (brute force, naive or baseline) inside the `tradeoffs` section; a baseline
  given only under Problem does not count. `test_ready_page_follows_the_format` now enforces it.
  Pages whose "also uses" list is empty show none: the list is built from `PROBLEMS`, and no
  problem's `patterns` names them.
- **Sedgewick & Wayne sections (2026-10-12).** Every Sedgewick & Wayne citation names a section
  (or chapter) of the 4th edition, and never 6.2 (B-trees) or 6.4 (max flow), which no page
  teaches. Section titles were checked against the `Section x.y` headers in the algs4 sources
  (`FordFulkerson.java` is 6.4, `BTree.java` 6.2, `AcyclicSP.java` 4.4, `NFA.java` 5.4,
  `LongestCommonSubstring.java` 6.3). `test_sedgewick_citations_name_real_sections` enforces it.

- **Runnable page code (2026-10-12).** Every ready page's `<pre><code>` blocks, joined in page
  order, must parse and import or define every name they use, so a reader can copy them. The only
  exceptions are deliberate placeholders listed in `CODE_PLACEHOLDERS` (the recursion skeleton's
  steps, the toolkit's cheat-sheet variables, LeetCode's own `Node` class in Clone Graph, and the
  submask-loop fragment). `test_page_code_parses_and_imports_what_it_uses` enforces it.

- **Page code gives right answers (2026-10-13).** Audit runs also execute every ready page's code
  and compare each function against an independent brute force on random inputs (within the
  problem's real constraints). A function whose answer is wrong is a gap. Pages state the input
  assumptions they rely on (for example, distinct values in rotated-array search). Functions
  that were wrong get a regression test that runs the page's own code (`run_page_code`).

- **Weekly audits now (2026-10-13, owner).** All 58 pages are ready, so the owner moved the
  Routine from every 5 hours to weekly audits (Tuesdays 04:14 America/Los_Angeles). This applies
  even when an audit finds and fixes a gap. The sixth audit's session had no tool that edits
  Routine schedules, so the next run makes the change (see Known gaps).

- **Prose is fact-checked (2026-10-13).** Audit runs also read every ready page's prose, quiz answers,
  captions, complexity claims, citations and home-problem insights against the rendered values and
  the literature. A false statement is a gap even when the code and tables are right. Captions that
  describe example values bind them from the helper rather than restating numbers by hand.

- **Diagram labels are readable (2026-11-21).** Every SVG label must reach 4.5:1 contrast
  (`--jj-text`) or 3:1 (`--jj-muted`) against the colour actually behind it, including the
  translucent `lc-fill-*` highlights composited over `--jj-bg` or `--jj-surface-2`. The
  highlight fills are now 0.3 opacity. `test_diagram_labels_stay_readable_on_highlight_fills`
  enforces it from the CSS tokens; audit runs also measure every rendered label in a browser.

- **Diagram labels fit their viewBox (2026-11-28).** An inline SVG clips anything outside its
  `viewBox`, so every `<text>` label's bounding box (including descenders) must sit inside it.
  Diagrams whose width depends on helper data size the `viewBox` from that data (or a minimum
  that fits the title label). `tools/leetcode/check_mobile.js` now fails on any clipped label,
  so the phone check before each push enforces it.

- **Page text is readable (2026-12-05).** All HTML text outside diagrams, including the nav,
  captions, insights and the footer, must reach 4.5:1 against the background it is painted on
  (3:1 for large text). `--jj-faint` (3.88:1 on `--jj-bg`) is too faint for body text, so the
  `/leetcode` footer uses `--jj-muted` through the section's own `lc-footer` class;
  `test_footer_text_is_readable` enforces it, and audit runs measure every text node in a browser
  at 1280px and 390px.

- **Worked examples use original inputs (2026-12-19).** Spec §3.2 bans copying LeetCode's
  examples, and that covers the inputs too. No worked example, diagram, caption or quiz may reuse
  one of a problem's own example inputs, and a copy with values appended, reordered or changed
  slightly still counts. Pick fresh values, check that the helper output still shows the point
  being taught (for example, a greedy trap still traps), and bind every count, index and value in
  the prose to the helper. Textbook instances (CLRS, Skiena) and trivial 1..n runs are fine.

## Known gaps and questions for the owner

- **Schedule not yet weekly (2026-10-13).** The owner asked for weekly audits, but the session that
  recorded the request had no `update_trigger` tool. The next run calls `update_trigger` on
  `trig_01XkmtUwbN1iL5esk5KeGRPa` with `CRON_TZ=America/Los_Angeles 14 4 * * 2` and clears this
  gap. If it can't, the owner can change the schedule by hand under the Routine's settings at
  claude.ai/code. The seventh through nineteenth audits' sessions had no `update_trigger` tool either. The build is
  complete (tenth audit), so the 5-hour schedule now only re-runs audits; please move it to weekly by hand. The tenth through thirteenth audits ran exactly a week apart (all Saturdays), so the schedule may already be weekly, but on Saturdays rather than the Tuesdays 04:14 the owner asked for; please confirm it under the Routine's settings.


## Run log

Keep only the latest run here; the history is in `jj log -p specs/leetcode-progress.md`.

### 2026-12-26 — audit run (nineteenth)

Gap fixed: some prose on the pages rewritten on 2026-12-19 no longer matched the new example
values, or had been imprecise before. All 17 pages were read against their rendered values; seven
needed corrections:
- `binary-search-on-answer`: the ship table header said "Within 5?" for a 4-day limit.
- `tree-construction`: quiz 1 said the two-value left block consumes one value and gave the wrong
  start for the right call (it is 3).
- `hash-maps-and-sets`: the diagram description listed five map sizes for six columns.
- `in-place-array-tricks`: the rotation diagram coloured three values for a rotation by 2.
- `fixed-size-window`: six windows were called six updates; there are five slides after the first
  window. The existing test pinned the old sentence and was corrected with it.
- `knapsack-dp`: the caption blamed greedy's first 5, but the best answer 4 + 4 + 5 also uses one;
  the mistake is the second 5.
- `two-pointers`: the diagram description ran its steps together without a space.

The first five now take these values from the helpers or page inputs, and
`test_prose_tracks_the_values_it_describes` covers every correction except the `two-pointers`
spacing. A browser check at 1200px found no text overlapping or leaving its frame in the section's
diagrams (diagrams that use group transforms were not measured). `/leetcode` and all 58 pages
return 200 and the phone check passed on `/`, `/leetcode` and every ready page. pytest is green
under the sandbox's Python 3.13 (1099 passed). Coverage is unchanged at 100% (Blind 75 75/75,
Grind 169 169/169, NeetCode 150 150/150, NeetCode 250 250/250). This session had no
`update_trigger` tool, so the schedule could not be moved. Next: another audit run, which moves
the schedule first.
