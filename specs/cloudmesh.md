# rayaq.ca/cloudmesh — product and technical spec

**Status:** built · **Owner:** Rayaq Siddiqui · **Spec version:** 1 (2026-12-28)

## 1. Goal

Explain CloudMesh, a capstone that trains one model across several people's computers, in a few short
pages, and send readers straight to its source: https://github.com/DCP-CloudMesh/CloudMesh.

The owner asked for pages in the style of `/rml`, for a direct GitHub link, and for DistributedML to be
a mention on a subpage to keep things minimal.

## 2. Non-goals

- A section, homepage panel or Useful references tile for DistributedML or PeerToPeer.
- A page per source file. Fewer, solid pages beat many thin ones.
- Setup instructions. The upstream README has them.

## 3. Pages

| Page | Must cover |
|---|---|
| `/cloudmesh` | GitHub button, headline results, system diagram, page list, team |
| `/cloudmesh/training-round` | Split, leader, one epoch, average, return, and what it doesn't do |
| `/cloudmesh/networking` | Bootstrap node, TCP, file protocol, ZeroMQ, Tailscale, limits, PeerToPeer |
| `/cloudmesh/results` | The three published runs, their sources, and how far to trust them |
| `/cloudmesh/distributedml` | GitHub button, the ten shuffle runs each way, three ways to average |

## 4. Accuracy

1. Every claim comes from the three repositories: code first, then READMEs, the final report and poster.
2. Where a document and the code disagree, describe the code and say what the document claims.
3. Every source link goes through `cloudmesh_docs.source_url` or `tree_url`, pinned to the commit in
   `UPSTREAMS`. Only the GitHub buttons link to a repository's front page.
4. Figures live once, in `RESULTS`, `SHUFFLE_RUNS` and `HIGHLIGHTS`. Tests check that the pages, charts
   and homepage agree with them.
5. The upstream repositories are read, never run.

## 5. Format

Follow `docs/DESIGN.md` and `/rml`: short, plain sentences, `jj.css` for layout, tokens for color,
`data-hue="blue"`, inline SVG with a title and description. Every page reads without JavaScript, works
in both themes and never scrolls sideways at 390px.

## 6. Acceptance

- Every registered page is ready, linked from `/cloudmesh`, and in the sitemap, search and sections menu.
- The homepage's CloudMesh panel opens `/cloudmesh` and keeps a direct GitHub link.
- `backend/tests/cloudmesh_docs_tests.py` passes, and so does `tools/rml/check_mobile.js` on every page.
