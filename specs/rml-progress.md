# rayaq.ca/rml — build progress

Running log for the rml build loop and the daily Routine. Read this first, update it last.
The contract is `specs/rml.md` (spec v2); this file records where the build actually stands.

**Last updated:** 2026-12-27 (daily run). rml build complete; maintaining daily. rml's origin/main is unchanged at `d4573da`, so no page changed. The next run follows upstream: when rml's origin/main moves, re-check every affected page and move the pin.

## Upstream pin

`rayaq-siddiqui/rml@d4573da8df639e0efbe3748e59830a8b0934f4db` (committed 2026-12-26,
"perf: AVX2 panels for prompts on CPUs without AVX-512"), rml 0.1.0, Apache-2.0, analyzed 2026-12-27. Moved
on 2026-12-26 from `6e49ee7` (10 commits): AVX2 and AVX-512 VNNI dot products (`dot_x86`),
`PanelDots`, weight prefetching, F16C and AVX2 attention, `docs/bench/llm.md`, the Linux-first
target, and a manual-only CI workflow. Held in `rml_docs.UPSTREAM`. The repository is private, so
pinned links 404 until it is public.

## §10 acceptance criteria

- [x] `/rml` renders the §6 diagram and lists every §5 page.
- [x] Every §5 page exists, meets its "Must cover" column, and is marked ready.
- [x] `decoder` meets §8 with at least two SVG diagrams.
- [x] Every Inference stack page is ready and `stack` has its layer diagram.
- [x] Every source link is pinned; §7.5 tests exist and pass.
- [x] Homepage card links to `/rml`.
- [x] Mobile at 390px: no horizontal page scroll (`/rml`, `/rml/tensors`, `/rml/runtime`, `/rml/linalg`, `/rml/random`, `/rml/autograd`, `/rml/stack`, `/rml/exporters`, `/rml/graph-ir`, `/rml/executor`, `/rml/lowering`, `/rml/benchmarks`, `/rml/nn`, `/rml/training`, `/rml/data-metrics`, `/rml/classical`, `/rml/retrieval`, `/rml/quantization`, `/rml/model-files`, `/rml/tokenizers`, `/rml/decoder`, `/rml/generation`, `/rml/kernels`, `/rml/models-memory`, `/rml/examples`, `/rml/testing`; rerun per page).
- [x] The daily Routine has run at least once and cloned rml.

## Queue

Shipped before spec v2:

1. ~~Scaffold (module, routes, layout, index with §6 diagram, CSS, tests, homepage card,
   `AGENTS.md` notes)~~
2. ~~`tensors`~~
3. ~~`runtime`~~
4. ~~`linalg`~~
5. ~~`random`~~
6. ~~`autograd`~~

Spec v2 order, Inference stack first:

7. ~~`stack`~~
8. ~~`exporters`~~
9. ~~`graph-ir`~~
10. ~~`executor`~~
11. ~~`lowering`~~
12. ~~`benchmarks`~~
13. ~~`nn`~~
14. ~~`training`~~
15. ~~`data-metrics`~~
16. ~~`classical`~~
17. ~~`retrieval`~~
18. ~~`quantization`~~
19. ~~`model-files`~~
20. ~~`tokenizers`~~
21. ~~`decoder` (flagship, §8)~~
22. ~~`generation`~~
23. ~~`kernels`~~
24. ~~`models-memory`~~
25. ~~`examples`~~
26. ~~`testing`~~

The queue is empty. New modules or examples upstream get a row here (spec §5 "New code upstream").

## Daily Routine

"rayaq.ca/rml — architecture reference agent" (`trig_013XRvvZHP2ya9Z56nrmi7B1`), daily
12:44 UTC on Opus 5.5, fresh session per run (weekly on Saturdays until 2026-10-24). Each
run follows rml upstream first (re-checks ready pages, moves the pin), then builds up to
three queued pages; once the queue is empty it keeps following upstream daily. The
session-only `/loop` jobs that built pages earlier are retired.

## Log

- 2026-10-20 — `00e22a1` spec and progress log; `8242e96` scaffold; `3155c71` `AGENTS.md`
  notes; `d49afa8` `tensors` page, plus `rml_docs.page_link`, which renders plain text for
  pages not yet ready so cross-links never 404.
- 2026-10-20 — `032d685` `runtime` page (errors, allocation, arena, thread pool).
- 2026-10-20 — `9b1b305` `linalg` page (Matrix, MatMul, blocked GEMM and benchmark, LU, QR,
  Cholesky, Jacobi eigen and SVD, norms). No benchmark numbers are committed upstream, so none are quoted.
- 2026-10-21 — `d98c9e8` fixed clipped labels and black-filled accent boxes in the `linalg`
  diagrams; `b5ec1b2` `random` page (Philox, Generator, distributions, callers).
- 2026-10-21 — `b09ea6c`, `5cff680` homepage card first in the grid and rewritten for the
  new direction; `7775841` commits are authored by the owner (`AGENTS.md`).
- 2026-10-21 — `7fffc8a` `autograd` page. `346fedb` spec v2 (owner's redirect to the
  inference stack). Re-pin to `928a285` with the Inference stack group, `rml/graph` and
  `examples/graph_run` in the registry, the index rewritten, and the runtime page's arena
  citation corrected.
- 2026-10-22 — `e0c793d` `stack` page (levels diagram, scope, zoo plan, first results).
- 2026-10-24 — `2daeab6` `exporters` page (builder, three exporters, passes, zoo, golden fixtures).
- 2026-10-24 — first daily scheduled run: blocked. The session had no access to
  `rayaq-siddiqui/rml` (git clone asked for credentials; GitHub access was scoped to
  `rayaq-website` only, and no `add_repo` tool was available). Pin unchanged, no pages built;
  all 1066 tests passed.
- 2026-10-24 — daily run, rml readable. `7142b9c` follow upstream to `a948ac7`: stack (every
  level built, 19-model table, new benchmark status), exporters (StableHLO route, new passes,
  zoo, six fixture routes, agreement tests), linalg (dispatch, GEMV and few-row paths,
  `PackedB`, `docs/kernels.md` numbers), runtime (`BufferPool`, spinning pool, grains),
  tensors (line ranges, pooled storage), index; `buffer_pool`, `fusion`, `kernels` added to
  `MODULES`. `3b6553e` `graph-ir` page; `f782b89` `executor` page; `628e0ac` `lowering`
  page; `a81aba6` AGENTS.md note. All 1066 tests pass; mobile check passes on every ready page.
- 2026-10-24 — second daily run. `6b5ef5c` follow upstream to `22c99d3`: lowering (grouping
  rules, `FusedGroup` outputs, row-strided inputs, new "An LSTM step" section, packed-weight
  timings, line ranges), executor and stack (multi-output groups), linalg (packed-weight
  timings), exporters (Python 3.12 venv), runtime, index; `docs/progress.md` and
  `docs/kernels.md` line ranges moved everywhere. `3abe91e` `benchmarks` page; `ff29950` `nn`
  page; `c81dae4` `training` page. All 1066 tests pass; mobile check passes on every ready page.

- 2026-10-25 — daily run. `849a599` follow upstream to `2b04eb6`: benchmarks (results rewritten
  from the re-run report), lowering (GEMM column balancing, dropped recurrence fold, new conv bias
  section, strided copy, results), executor (conv2d+add fold), linalg (`UnitColumns`,
  `BM_GemmPackedB`), tensors (`StridedCopy`), runtime, exporters (new "Exact tiny examples"
  section; `tiny_net` and `tiny_models` added to `EXAMPLES`), stack, index; moved line ranges
  everywhere. `61efbeb` `data-metrics` page; `0e12d60` `classical` page (registry summary now
  says fifteen estimators); `1790c62` `retrieval` page. All 1067 tests pass; mobile check passes
  on every ready page.
- 2026-10-26 — daily run. `bf5ed85` follow upstream to `13234ae`: exporters (new
  `hoist_step_projections` row, test bullet and unrolled-RNN note; every `passes.py` range
  moved), lowering (two new gap rows, LSTM note on the hoist, an im2col paragraph under "Conv
  bias and im2col", `kernels.cc` and `passes.py` ranges moved), benchmarks (both A/B gains
  postdate the report), stack and index (`progress.md` ranges). `3aa9b6e` `quantization` page;
  `595e31b` `model-files` page; `ba63103` `tokenizers` page. All 1067 tests pass; mobile check
  passes on every ready page.
- 2026-10-27 — daily run. rml's origin/main still at `13234ae`, so no page changed for upstream;
  `analyzed_on` moved to today. `2b2368c` `decoder` page (§8 sections in order, two SVGs: one
  layer's forward pass and the paged KV cache with an `Attend` task); `444a99c` `generation`
  page (sampler with a worked example, `Session::Generate` and speculative-round SVGs, rml-chat);
  `4d4f3df` `kernels` page (caller map SVG, each kernel beside its reference, the planned
  Phase 5 work). All 1067 tests pass; mobile check passes on every ready page.
- 2026-10-28 — daily run. rml's origin/main still at `13234ae`, so no page changed for upstream;
  `analyzed_on` moved to today. `f3460a3` `models-memory` page (budget formula, `ParameterCount`
  and its tests, a to-scale Llama 3.1 8B budget SVG, a worked KV-cache example, status per model,
  `download_model.py`); `94e4f7e` `examples` page (the library/binary/test split with an SVG, all
  32 examples in six groups with modules, concept and tests, coverage, the four tools, headline
  tests); `b22d79d` `testing` page (MODULE.bazel, configs, `rml_cc_*` macros, GoogleTest,
  Benchmark and death tests, the golden pipeline SVG, fixture tools, the CI jobs SVG). Queue
  empty: rml build complete. All 1067 tests pass; mobile check passes on all 25 ready pages.
- 2026-10-29 — daily run. rml's origin/main still at `13234ae`; no page changed, `analyzed_on`
  moved to today. All 1067 tests pass; `/rml` and all 25 ready pages return 200.
- 2026-10-30 — daily run. rml's origin/main still at `13234ae`; no page changed, `analyzed_on`
  moved to today (`ed2813a`). All 1073 tests pass; `/rml` and all 25 ready pages return 200; mobile
  check passes on every ready page.
- 2026-10-31 — daily run. rml's origin/main still at `13234ae`; no page changed, `analyzed_on`
  moved to today (`6071a70`). All 1073 tests pass; `/rml` and all 25 ready pages return 200; mobile
  check passes on every ready page.
- 2026-11-01 — daily run. rml's origin/main still at `13234ae`; no page changed, `analyzed_on`
  moved to today (`2fa6176`). All 1073 tests pass; `/rml` and all 25 ready pages return 200; mobile
  check passes on every ready page.
- 2026-11-02 — daily run. rml's origin/main still at `13234ae`; no page changed, `analyzed_on`
  moved to today (`9b17d97`). All 1073 tests pass; `/rml` and all 25 ready pages return 200; mobile
  check passes on every ready page.
- 2026-11-03 — daily run. rml's origin/main still at `13234ae`; no page changed, `analyzed_on`
  moved to today (`09afa65`). All 1073 tests pass; `/rml` and all 25 ready pages return 200; mobile
  check passes on every ready page.
- 2026-11-04 — daily run. Followed upstream `13234ae` → `0950246` (`a2e8002`): rml re-ran every
  framework and rml cell in one sweep and found the previous summary overstated rml. `benchmarks`
  rewritten from the new report (summary and corner tables, wins, the six trailing models with
  rml's stated causes, the LSTM worked example, 32 of 171 thread cells, StableHLO within 2–13%,
  caveats for a single sweep); `stack` and `lowering` carry the same headline (0.96×, 46 of 114);
  `docs/progress.md` line references after L171 shifted by one on six pages. All 1073 tests pass;
  `/rml` and all 25 ready pages return 200; mobile check passes on every ready page. No SVG changed.
- 2026-11-05 — daily run. rml's origin/main unchanged at `0950246` (2026-11-03); no page
  changed, `analyzed_on` moved to 2026-11-05. Queue empty. All 1073 tests pass; `/rml` and all
  25 ready pages return 200; mobile check passes on every ready page.
- 2026-11-06 — daily run. rml's origin/main unchanged at `0950246` (2026-11-03); no page
  changed, `analyzed_on` moved to today (`56ebbaa`). All 1073 tests pass; `/rml` and all 25 ready
  pages return 200; mobile check passes on every ready page.
- 2026-11-07 — daily run. rml's origin/main unchanged at `0950246` (2026-11-03); no page
  changed, `analyzed_on` moved to today (`7bd5399`). All 1073 tests pass; `/rml` and all 25 ready
  pages return 200; mobile check passes on every ready page. Open gaps re-checked; all still apply.
- 2026-11-08 — daily run. rml's origin/main unchanged at `0950246` (2026-11-03); no page
  changed, `analyzed_on` moved to today (`79b5f2c`). All 1073 tests pass; `/rml` and all 25 ready
  pages return 200; mobile check passes on every ready page. Open gaps unchanged (no upstream change).
- 2026-11-09 — daily run. rml's origin/main unchanged at `0950246` (2026-11-03); no page
  changed, `analyzed_on` moved to today (`34c56c5`). All 1073 tests pass; `/rml` and all 25 ready
  pages return 200; mobile check passes on every ready page. Open gaps unchanged (no upstream change).

- 2026-11-10 — daily run. rml's origin/main unchanged at `0950246` (2026-11-03); no page
  changed, `analyzed_on` moved to today (`39685ef`). All 1073 tests pass; `/rml` and all 25 ready
  pages return 200; mobile check passes on every ready page. Open gaps unchanged (no upstream change).
- 2026-11-11 — daily run. rml's origin/main unchanged at `0950246` (2026-11-03); no page
  changed, `analyzed_on` moved to 2026-11-11. Queue empty. All 1073 tests pass; `/rml` and every
  ready page return 200 and pass the 390px check.
- 2026-11-13 — daily run. rml's origin/main moved `0950246` → `b5c2fb9` (2026-11-11), one commit
  adding shifted-product convolutions. `d71ba05`: `executor` conv2d row covers `ShiftedConv2d` and
  its gate, test count 28 → 29 with the new test; `lowering` gains a gap-table row, a section on the
  shifted-image derivation with a 3×3 worked example and the A/B ratios (progress.md L172), and the
  `Im2ColPositions` row notes the incremental tap; `benchmarks` and `lowering` "Where it stands" note
  that the change postdates the 2026-11-03 sweep; `graph-ir` test count 29. Every link into
  `ops.cc` (+84/+92 lines), `kernels.cc`, `executor_test.cc` and `progress.md` (≥ L172 +1) remapped
  by diff on `executor`, `graph-ir`, `lowering`, `linalg`, `stack`, `index`, `exporters`,
  `generation`, `models-memory`. No SVG changed. All 1079 tests pass; `/rml` and all 25 ready pages
  return 200 and pass the 390px check.
- 2026-11-14 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today. All 1079 tests pass; `/rml` and all 25 ready pages return
  200 and pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-11-15 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today. All 1079 tests pass; `/rml` and all 25 ready pages return
  200 and pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-11-16 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`a8d211c`). All 1079 tests pass; `/rml` and all 25 ready pages
  return 200 and pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-11-17 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`1ca011f`). All 1079 tests pass; `/rml` and all 25 ready pages
  return 200 and pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-11-18 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`a3b85cd`). All 1079 tests pass; `/rml` and all 25 ready pages
  return 200 and pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-11-19 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`861b126`). All 1079 tests pass; `/rml` and all 25 ready pages
  return 200 and pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-11-20 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`c302951`). All 1086 tests pass; `/rml` and all 25 ready pages
  return 200 and pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-11-21 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`bbf8abd`). All 1086 tests pass; `/rml` and all 25 ready pages
  return 200 and pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-11-22 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`6f7210e`). All 1087 tests pass; `/rml` and all 25 ready pages
  return 200 and pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-11-23 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`c780282`). All 1087 tests pass; `/rml` and all 25 ready pages
  return 200 and pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-11-24 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`eefbf2d`). All 1087 tests pass; `/rml` and all 25 ready pages
  return 200 and pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-11-25 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`14ebf4e`). All 1087 tests pass; `/rml` and all 25 ready pages
  return 200 and pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-11-26 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`5474932`). All 1087 tests pass; `/rml` and all 25 ready pages
  return 200 and pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-11-27 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`c6d2208`). All 1092 tests pass; `/rml` and all 25 ready pages
  return 200 and pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-11-28 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`00484a8`). All 1092 tests pass; `/rml` and all 25 ready pages
  return 200 and pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-11-29 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`feebdcf`). All 1092 tests pass; `/rml` and all 25 ready pages
  return 200 and pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-11-30 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`6007a4e`). All 1092 tests pass; `/rml` and all 25 ready pages
  return 200 and pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-12-01 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`a5a0b93`). All 1092 tests pass; `/rml` and all 25 ready pages
  return 200 and pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-12-02 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`c777956`). All 1092 tests pass; `/rml` and all 25 ready pages
  return 200 and pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-12-03 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`acfea41`). All 1092 tests pass; `/rml` and all 25 ready pages
  return 200 and pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-12-04 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`c8b842d`). All 60 rml and app tests pass; `/rml` and all 25
  ready pages return 200 and pass the 390px check. Ten `/ml-models` tests fail in this container
  (Python 3.13, `math domain error` on `/ml-models/numerical-stability`) but pass in CI; outside
  this section, left alone. Open gaps unchanged (no upstream change).
- 2026-12-05 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today. rml and app tests pass (60); `/rml` and all 25 ready pages
  return 200 and pass the 390px check. Ten `ml_models_docs_tests` fail locally under Python 3.13
  (`math domain error` on `/ml-models/numerical-stability`) but pass in CI on `b53df7a`; outside
  /rml, not touched. Open gaps unchanged (no upstream change).
- 2026-12-06 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today. rml and app tests pass (60); `/rml` and all 25 ready pages
  return 200 and pass the 390px check. The same ten `ml_models_docs_tests` fail locally under
  Python 3.13; outside /rml, not touched. Open gaps unchanged (no upstream change).
- 2026-12-07 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today. rml and app tests pass (60); `/rml` and all 25 ready pages
  return 200 and pass the 390px check. The same ten `ml_models_docs_tests` fail locally under
  Python 3.13 (`math domain error` on `/ml-models/numerical-stability`); outside /rml, not touched.
  Open gaps unchanged (no upstream change).
- 2026-12-08 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today. rml and app tests pass (60); `/rml` and all 25 ready pages
  return 200 and pass the 390px check. The same ten `ml_models_docs_tests` fail locally under
  Python 3.13; outside /rml, not touched. Open gaps unchanged (no upstream change).
- 2026-12-09 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`53f6211`). rml and app tests pass (60); `/rml` and all 25 ready
  pages return 200 and pass the 390px check. The same ten `ml_models_docs_tests` fail locally under
  Python 3.13; outside /rml, not touched. Open gaps unchanged (no upstream change).
- 2026-12-10 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`b46a12f`). rml and app tests pass (60); `/rml` and all 25 ready
  pages return 200 and pass the 390px check. The same ten `ml_models_docs_tests` fail locally under
  Python 3.13; outside /rml, not touched. Open gaps unchanged (no upstream change).
- 2026-12-11 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`4b020e2`). rml and app tests pass (60); `/rml` and all 25 ready
  pages return 200 and pass the 390px check. The same ten `ml_models_docs_tests` fail locally under
  Python 3.13; outside /rml, not touched. Open gaps unchanged (no upstream change).
- 2026-12-12 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`1c37a5d`). rml and app tests pass (60); `/rml` and all 25 ready
  pages return 200 and pass the 390px check. The same ten `ml_models_docs_tests` fail locally under
  Python 3.13; outside /rml, not touched. Open gaps unchanged (no upstream change).
- 2026-12-13 — daily run. rml's origin/main unchanged at `b5c2fb9` (2026-11-11); no page
  changed, `analyzed_on` moved to today (`a4aa450`). rml and app tests pass (60); `/rml` and all 25 ready
  pages return 200 and pass the 390px check. The same ten `ml_models_docs_tests` fail locally under
  Python 3.13; outside /rml, not touched. Open gaps unchanged (no upstream change).
- 2026-12-14 — daily run. rml's origin/main moved `b5c2fb9` → `a9b6f38` (2026-12-14), five
  fast-CPU commits. `6ccb7f1`: every line-ranged link into `ops.cc`, `ops.h`, `executor.cc`,
  `executor_test.cc`, `gemm.cc`, `matmul.cc` and `progress.md` (≥ L173 +5) remapped by diff across
  `executor`, `graph-ir`, `linalg`, `lowering`, `runtime`, `kernels`, `stack`, `index`,
  `exporters`, `generation`, `models-memory`; `executor` describes shared packed weights, tap-major
  filters and `ConcatBlocks` (tests 29 → 32); `linalg` the batch-split rule, the 2^16 streaming
  floor and the new matmul test (10 → 11); `runtime`'s thread table both; `lowering` gains five
  gap-table rows, a tap-major paragraph and an "After the benchmark report" section with the
  A/B ratios (progress.md L173–177); `benchmarks` lists all six post-sweep changes. No SVG changed.
  rml and app tests pass (60); `/rml` and all 25 ready pages return 200 and pass the 390px check.
  The same ten `ml_models_docs_tests` fail locally (`/ml-models/numerical-stability` raises a math
  domain error); outside /rml, not touched. Open gaps re-checked; all still apply.
- 2026-12-15 — daily run. rml's origin/main unchanged at `a9b6f38` (2026-12-14); no page
  changed, `analyzed_on` moved to today (`22ab3e9`). rml and app tests pass (60); `/rml` and all 25
  ready pages return 200, every `/ml-models` link they carry (85) returns 200, and all pass the 390px
  check. The same ten `ml_models_docs_tests` still fail locally (`/ml-models/numerical-stability`
  math domain error); outside /rml, not touched. Open gaps unchanged (no upstream change).
- 2026-12-16 — daily run. rml's origin/main unchanged at `a9b6f38` (2026-12-14); no page
  changed, `analyzed_on` moved to today (`5a8a9ed`). rml and app tests pass (60); `/rml` and all 25
  ready pages return 200 and pass the 390px check. The same ten `ml_models_docs_tests` still fail
  locally (`/ml-models/numerical-stability` returns 500); outside /rml, not touched. Open gaps
  unchanged (no upstream change).
- 2026-12-17 — daily run. rml's origin/main unchanged at `a9b6f38` (2026-12-14); no page
  changed, `analyzed_on` moved to today (`92b1b54`). rml and app tests pass (60); `/rml` and all 25
  ready pages return 200 and pass the 390px check. The same ten `ml_models_docs_tests` still fail
  locally (`/ml-models/numerical-stability` returns 500); outside /rml, not touched. Open gaps
  unchanged (no upstream change).
- 2026-12-18 — daily run. rml's origin/main unchanged at `a9b6f38` (2026-12-14); no page
  changed, `analyzed_on` moved to today (`3f80872`). The full suite passes (1099), so the
  earlier `ml_models_docs_tests` failures are gone; `/rml` and all 25 ready pages return 200 and
  pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-12-19 — daily run. rml's origin/main unchanged at `a9b6f38` (2026-12-14); no page
  changed, `analyzed_on` moved to today (`543263c`). The full suite passes (1099); `/rml` and all
  25 ready pages return 200 and pass the 390px check. Open gaps unchanged (no upstream change).
- 2026-12-20 — daily run. `c7acdfd` follows rml from `a9b6f38` to `1aaea48` (2 commits, 9 files).
  `executor`: the reshape row now names `TryView` and when it copies, the concat row the 1 MB
  threshold; `lowering`: two new gap rows and two new "After the report" rows (L178–179), the
  concat grain 2^18, the SSM no longer "none yet"; `tensors`: `ViewStrides` and `TryView` rows,
  `shape_test` 8→10 and `tensor_test` 24→25; `benchmarks`: eight post-report changes, L173–179;
  `testing`: 845 `TEST`/`TEST_F`/`TEST_P` definitions (the page said 837, stale since October; 842
  at `a9b6f38`). About 90 line-ranged links into `tensor.h/.cc`, `ops.cc` and `docs/progress.md`
  shifted on 13 pages; a link check against the new commit finds every file and range. No new
  modules or examples. Full suite passes (1099); `/rml` and all 25 ready pages return 200 and pass
  the 390px check; no SVG changed.

- 2026-12-21 — daily run. rml's origin/main unchanged at `1aaea48` (2026-12-19); no page
  changed, `analyzed_on` moved to today (`4ec4e31`). The full suite passes (1099); `/rml` and all 25 ready
  pages return 200 and pass the 390px check. Moved the 2026-12-19 entry, which had landed under
  open gaps, back into the log. Open gaps unchanged (no upstream change).

- 2026-12-22 — daily run. Followed rml from `1aaea48` to `9048b37` (`89d517f`): `lowering`
  describes row-based grouping (`SameRows`, layouts per node's own output shape), adds the item to
  the plan and after-report tables (now eight after the report), and counts six `fusion_test`
  tests; `stack` and `executor` say "share their rows"; every `fusion.cc` (+9/+11 lines),
  `fusion.h` (+1 from L20) and `fusion_test.cc` link re-lined; `docs/progress.md` links at L180
  and later moved down one on 7 pages; `testing` now 846 `TEST` definitions (its prose had still
  said 837). `e39e86d` `benchmarks` counts nine post-report changes, L173–180. No new modules or
  examples. Full suite passes (1099); `/rml` and all 25 ready pages return 200 and pass the 390px
  check; no SVG changed. Open gaps re-checked: none touched by this commit.

- 2026-12-23 — daily run. `776598b` follows rml from `9048b37` to `70b426f` (2 commits, 5
  files). `executor`: the binary row describes `ColumnSplit`/`SplitLayout`, `executor_test` 32→34
  with the per-channel sweep; `lowering`: a gap row and a ninth "between the sweeps" row (the
  section is renamed from "After the benchmark report", same anchor), the tests paragraph, the
  threads paragraph and "Where it stands" on the new sweep; `benchmarks`: summary, per-model
  corners, wins, the four trailing models, the LSTM worked example, thread scaling (27 of 171) and
  the StableHLO outliers all re-read from the 2026-12-22 report, and the "nine changes after the
  report" paragraph dropped since the sweep includes them; `stack`: status section. `ops.cc` links
  past L1077 (+26), `executor_test.cc` past L153 (+25) and `docs/progress.md` past L180 (+1/+2)
  re-lined on 10 pages; a link check against the new commit finds every file and range. No new
  modules or examples. Full suite passes (1099); `/rml` and all 25 ready pages return 200 and pass
  the 390px check; no SVG changed.

- 2026-12-25 — daily run. `6feec55` follows rml from `70b426f` to `6e49ee7` (28 commits, 53
  files; rml pushed `6e49ee7` mid-run, so the pin moved twice before the commit). `lowering`: gap
  table rebuilt against progress.md L157–208 (im2col, shifted and tap-major convs marked
  replaced), new sections `#pipeline` (new SVG), `#hoist`, `#matmul-fusion`, `#cells`,
  `#simplify`, `#conv` (was `#conv-bias`), GEMM table, results on the 2026-12-24 sweep;
  `executor`: Create/Compile split, new `#batch-split`, `#split-proof`, `#split-size`,
  `#split-run` (new SVG), last-use moves, `batch_split_test`; `benchmarks`, `stack`, `index`
  rewritten from the 2026-12-24 report (108 of 114, 1.75; 12 PyTorch cells re-timed; 26 of 171
  cells slower on four threads); `linalg` (dispatch SVG redrawn with `AInPlace`, new `#packed-a`),
  `kernels` (`#recurrence` replaces the negative-result section), `quantization`, `runtime`
  (`ParallelForPinned`, `available_threads`), `testing` (`macos-15`, `--keep_going`),
  `exporters` (`flatten_slice_concats`, StableHLO JAX node counts), `generation` (`ParseNumber`),
  `graph-ir`; line ranges re-mapped by diff on 18 pages and checked against the new commit.
  `MODULES` gains `batch_split`, `cell_fusion`, `matmul_fusion`, `simplify`, `winograd`
  (claimed by `executor` and `lowering`); no new examples, so no queue row. Full suite passes
  (1099); `/rml` and all 25 ready pages return 200 and pass the 390px check; new and changed
  diagrams screenshotted (an accent box in the new `lowering` SVG was black-filled and fixed).

- 2026-12-26 — daily run. `f9384fa` follows rml from `6e49ee7` to `6f18fb0` (9 commits, 22 files).
  `quantization`: new `#x86` and `#panels` (new SVG); `kernels`: new `#llama-cpp`, planned table and
  map SVG updated; `decoder`: `BlockDots`, 60-token chunks, AVX2 attention; `testing`: `#ci` now
  leads with the local runs, workflow SVG relabelled, counts redone (129 test files, 881
  definitions; the old 125 and 846 were already stale at the last pin); `benchmarks`, `lowering`,
  `stack`: the 2026-12-25 JAX re-timing; `models-memory`, `index`: the Linux-first target and the
  Qwen3 8B result; `tensors` (`FloatToHalf`, link labels), `runtime`, `linalg`, `generation`,
  `examples`; line ranges re-mapped on 16 pages. `6ca5cae` then follows `d4573da`, pushed
  mid-run: AVX2 panels (`quantization`), the AVX2-only llama.cpp table (`kernels`), `RML_X86_ISA`,
  882 test definitions. `MODULES` gains `dot_x86`; `docs/bench/llm.md` is
  claimed by `kernels` and `models-memory`. No new modules or examples, so no queue row. Full suite
  passes (1099); `/rml` and all 25 ready pages return 200 and pass the 390px check; all 2097 source
  links resolve at the pin; the three changed diagrams were screenshotted.
- 2026-12-27 — daily run. rml's origin/main unchanged at `d4573da` (2026-12-26); no page
  changed, `analyzed_on` moved to today (`fd18780`). Full suite passes (1099); `/rml` and all 25
  ready pages return 200 and pass the 390px check. Open gaps unchanged (no upstream change).

## Deliberate deviations

- **Commit-message numbers are not quoted.** Several upstream commits carry timings in their
  messages (for example the small-ops grain change); pages quote only `docs/progress.md`,
  `docs/kernels.md`, `docs/bench/frameworks.md` and `docs/bench/llm.md`.

- 2026-12-24 — daily run. rml's origin/main unchanged at `70b426f` (2026-12-22); no page
  changed, `analyzed_on` moved to today. The full suite passes (1099); `/rml` and all 25 ready
  pages return 200 and pass the 390px check. Open gaps unchanged (no upstream change).

## Open gaps / questions for the owner

- **`docs/models.md` L44 rounds the int8 KV cache to half of f16.** It gives 0.54 GB for Llama
  3.1 8B at 8K tokens, but `KvCache`'s int8 rows carry one f32 scale per 32 channels
  (`kv_cache.h` L13–18, 1.125 bytes per entry), which is about 0.60 GB. `models-memory` gives both.
- **Two `docs/models.md` assumptions are ahead of the code.** The prefill-scratch row assumes
  512-token chunks (chunked prefill is not implemented; see the `architecture.md` gap below), and
  L41–43 describe dropping layer pages with `madvise(MADV_DONTNEED)`, which no code at the pin
  calls. `models-memory` marks both planned.
- **The README's model table lags `docs/progress.md`.** README L249–256 lists OLMoE as the only
  golden-tested model; Qwen3-0.6B and gemma-3-1b-it have goldens and pass (progress.md L59) but
  are not in the table, and TinyLlama is listed only as a test model.

- **`docs/progress.md` disagrees with itself on Gemma 3.** At `13234ae`, L59 reports a real
  Gemma 3 1B golden run in the container (worst logit error 1.7e-4, and
  `rml/llm/testdata/goldens/gemma-3-1b-it.json` exists), while L79 still says real Gemma 3
  weights, tokenizer and chat template are untested. `decoder` follows L59 and the golden file.
- **`config.h` L13–20 lists seven families.** The header comment leaves out OLMoE, which
  `ParseHfConfig` and the golden tests support; `decoder` notes it.
- **`docs/architecture.md`'s decode loop is ahead of the code.** L92–101 describe chunked prefill
  (up to 512 tokens) and a step arena; `Session::Generate` runs the whole unmatched prompt in one
  `Forward` and `DecoderLM` grows a vector workspace. `generation` marks chunked prefill planned.
- **`docs/kernels.md` has no section for `rml/graph/kernels.h`.** The graph's fast kernels follow
  the reference-plus-test rule but are documented only in their header; `kernels` links to
  `lowering` for them.

- **`WeightSource::Raw` can keep a span of a freed copy.** At `13234ae`,
  `rml/llm/weight_source.cc` L143–148 takes `raw_data()` of a local `Tensor` from
  `SafetensorsModel::Get`; for a misaligned tensor `Get` returns a heap copy rather than a view
  of the mapping, and that copy is destroyed when `Raw` returns, leaving the `WeightMatrix`
  span dangling. Aligned files (rml's writer, usual Hugging Face files) take the view path.
  `model-files` notes it; the owner may want an upstream fix.
- **`make_quant_fixtures.py` misses its d = 0 case.** L58 zeroes `x[40:72]` with the comment
  "An all-zero block has d = 0", but elements 40–71 straddle blocks 1 and 2, so no Q8_0/Q4_0
  quantize fixture block is all zero. `quantization` says so.
- **`tokenizer.h` L92–93 overstates `Create`.** It says byte-level vocabularies are checked to
  cover all 256 bytes; `tokenizer.cc` L153–155 deliberately allows gaps (SmolLM2). The page
  describes the code.

- **`docs/graph_ir.md` lags the executor.** At `2b04eb6` its Execution section still says ops
  call `rml/nn`'s conv and pool and that the loader rejects unknown ops; the pages describe the
  code (direct conv, op checks in `Executor::Create`). (The checklist lag logged earlier is
  resolved: L163 and L170 are now checked and L169 quotes the report's 38 of 171.)
- **Spec §3.6 lists landed work as planned.** It names the StableHLO route, the kernel-level
  IR and the fast-CPU items as planned at spec v2; all have landed. The section follows
  §3.6's rule (flip when landed); the owner may want to refresh that sentence.
- **`rml/nn/attention.h` names a module that does not exist.** Its L9–10 say the inference
  engine's fused attention kernel in `rml/backend` is tested against the readable version;
  there is no `rml/backend` at the pin and `rml/llm` includes nothing from `rml/nn`. The `nn`
  page marks it planned. Likewise `conv.h` describes Conv2d as unfold plus a product while the
  code builds patch rows (`PatchRowsFunction`); the page describes the code.
- **Spec §5 says "all 11 classical models".** `rml/classical` has fifteen public estimator
  classes in ten model headers (eleven headers counting `common.h`). The page and the registry
  summary say fifteen; the owner may want to update the spec row.
- **`gradient_boosting.h` and its code differ by a factor.** Its L13–15 give the split gain "up
  to a factor 1/2", and `Score` leaves the ½ out; the best split is the same. The `classical` page
  notes it. Random forest, gradient boosting and the decision-tree classifier have no
  scikit-learn fixture, and the k-means test checks only inertia.
- **`rml/data` preprocessing and splits and all of `rml/metrics` have no callers outside their
  tests.** Only `TensorDataset` and `DataLoader` are used (by 13 examples); `data-metrics` says so.
- **Arena is unused outside `rml/core`.** `docs/architecture.md` says per-step scratch
  comes from an arena reset each step, but no code outside `rml/core` uses `Arena` at the
  pin (re-checked at `a948ac7`; the graph executor uses a `BufferPool` instead). The
  `runtime` page presents it as available, not wired into decoding.

- **`docs/progress.md` L186 and `frameworks.md` disagree on thread scaling.** At `d4573da` the
  open checklist item says four threads is slower than one in 32 of 171 cells; the 2026-12-24
  report (frameworks.md L386) says 26. `benchmarks` and `lowering` quote 26 from the report.
- **`docs/kernels.md` L98 lags the packing rule.** It says a constant weight is packed when more
  than 32 rows sit on the other side; `PackedBPays` (gemm.cc L1155–1158), which the graph uses,
  packs from 12 rows (1 on AVX-512). `kernels` notes it and follows the code.
- **`docs/progress.md` L251–253 is stale on CI.** It still says CI fails before any job starts,
  while L214–216 and `ci.yml` say the workflow is manual-only. `stack` and `testing` follow the latter.
- **`docs/kernels.md` L135–178 lags the x86 kernels.** It describes only the `sdot` and SSE2 loops,
  an `EXPECT_FLOAT_EQ` comparison and row grains of 16 with one `VecDot` each, and its attention and
  dot timings predate AVX2, VNNI and F16C. `kernels` says so and follows the code.
- **`dot_x86.cc` L420 overstates the panel size.** The comment says every input reuses "the unpacked
  16 KiB"; `PanelBlock::q` is 64 × 64 bytes, 4 KiB. `quantization` gives 4096 bytes.
- **`docs/models.md` is still written for a 16 GB Mac,** while AGENTS.md, the README and progress.md
  now target Linux x86-64. `models-memory` notes both.
