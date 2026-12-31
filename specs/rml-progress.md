# rayaq.ca/rml — build progress

Running log for the rml build loop and the daily Routine. Read this first, update it last.
The contract is `specs/rml.md` (spec v2); this file records where the build actually stands.

**Last updated:** 2026-12-29 (daily run). rml build complete; maintaining daily. The pin moved to `821fe6f` and the affected pages were re-checked. The next run follows upstream: when rml's origin/main moves, re-check every affected page and move the pin.

## Rebuild

- **Phase: 1, Following** (spec §9 "During the rebuild"). Started 2026-12-29, expected to end by
  2027-06-30: one full-parity Python library over a C++ backend and a Blood backend. Only the C++ code exists so
  far; `rml_docs.PLAN` pins the design.
- Pages behind the section pin: none. (List each slug and its commit here.)
- Settled modules: not assessed yet. Pages waiting on a module still being rewritten: none.
- The notice is `rml/_notice.html`. It comes off in phase 3, not on a date.

## Upstream pin

`rayaq-siddiqui/rml@821fe6f0e2aba449608341b4f513539eb99c6fb9` (committed 2026-12-28,
"docs: time every model against the frameworks again"), rml 0.1.0, Apache-2.0, analyzed 2026-12-29. Moved
on 2026-12-29 from `7c1698e` (1 commit, docs only): a full framework sweep dated 2026-12-28. Held in `rml_docs.UPSTREAM`. The repository is
public since 2026-12-29, so pinned links work.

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

The queue is empty. New modules or examples upstream get a row here (spec §5 "New code upstream").

## Daily Routine

"rayaq.ca/rml — architecture reference agent" (`trig_013XRvvZHP2ya9Z56nrmi7B1`), daily
at 08:44 Toronto time, fresh session per run. Each
run follows rml upstream first (re-checks ready pages, moves the pin), then builds up to
three queued pages; once the queue is empty it keeps following upstream daily. The
session-only `/loop` jobs that built pages earlier are retired.

## Log

Keep only the latest runs here; the history is in `jj log -p specs/rml-progress.md`.

- 2026-12-28 — daily run. `5a65d8f` follows rml from `d4573da` to `7c1698e` (8 commits, 43 files).
  `quantization`: new `#rows` and `#amx` (new SVG), Q8_0 and Q4_0 panels flipped from planned; `kernels`:
  `#isa-cap`, `#q8-q4` (rml loses Q8_0 replies on AVX-512, 0.85x), prompt attention, map SVG;
  `decoder`: `#attend-prompt`, 64-input chunks; `generation`: `#ask-file`; `data-metrics`: `#tabular`;
  `examples`: 34 programs, 166 tests; `testing`: 132 test files, 896 definitions; `models-memory`:
  `#will-it-fit`, README statuses; `runtime`, `lowering`, `model-files`, `classical`, `executor`,
  `benchmarks`, `index`. `MODULES` gains `fast_exp`, `EXAMPLES` gains `ask_file` and `tabular`, both
  claimed by existing pages, so no queue row. `HIGHLIGHTS` unchanged: the framework sweep and the 8B
  timings were not re-run. Full suite passes (2455); `/rml` and all 25 ready pages return 200 and pass the
  390px check; all 2210 source links resolve at the pin and match their labels.

- 2026-12-29 — daily run. `c79e467` follows rml from `7c1698e` to `821fe6f` (1 commit, 2 docs files). The new
  sweep moves the headline to 104 of 114 cells and 1.69× (108 and 1.75× before): `HIGHLIGHTS`, `benchmarks`,
  `stack` and `lowering` updated, and the report's summary recomputed from its own tables (it agrees).
  "Every model beats PyTorch on average" is gone: `lstm` (0.85×) and `tiny_gpt` (0.96×) average below 1 in this
  sweep. `models-memory`, `generation` and `kernels` had progress.md line numbers moved. Full suite passes
  (3010); `/rml` and all 25 ready pages return 200 and pass the mobile check; all source links resolve.

## Deliberate deviations

- **Commit-message numbers are not quoted.** Several upstream commits carry timings in their
  messages (for example the small-ops grain change); pages quote only `docs/progress.md`,
  `docs/kernels.md`, `docs/bench/frameworks.md` and `docs/bench/llm.md`.

## Open gaps / questions for the owner

- **`docs/models.md` L44 rounds the int8 KV cache to half of f16.** It gives 0.54 GB for Llama
  3.1 8B at 8K tokens, but `KvCache`'s int8 rows carry one f32 scale per 32 channels
  (`kv_cache.h` L13–18, 1.125 bytes per entry), which is about 0.60 GB. `models-memory` gives both.
- **Two `docs/models.md` assumptions are ahead of the code.** The prefill-scratch row assumes
  512-token chunks (chunked prefill is not implemented; see the `architecture.md` gap below), and
  L41–43 describe dropping layer pages with `madvise(MADV_DONTNEED)`, which no code at the pin
  calls. `models-memory` marks both planned.
- **The README's model table lags `docs/progress.md`.** README L303–310 lists OLMoE as the only
  golden-tested model; Qwen3-0.6B and gemma-3-1b-it have goldens and pass (progress.md L59) but
  are not in the table, and TinyLlama is listed only as a test model.

- **`docs/progress.md` disagrees with itself on Gemma 3.** At `7c1698e`, L59 reports a real
  Gemma 3 1B golden run in the container (worst logit error 1.7e-4, and
  `rml/llm/testdata/goldens/gemma-3-1b-it.json` exists), while L86 still says real Gemma 3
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
- **Arena is unused outside `rml/core`.** `docs/architecture.md` says per-step scratch
  comes from an arena reset each step, but no code outside `rml/core` uses `Arena` at the
  pin (re-checked at `7c1698e`; the graph executor uses a `BufferPool` instead). The
  `runtime` page presents it as available, not wired into decoding.

- **`docs/progress.md` L189 and `frameworks.md` disagree on thread scaling.** At `821fe6f` the
  open checklist item says four threads is slower than one in 32 of 171 cells; the 2026-12-28
  report (frameworks.md L375) says 21. `benchmarks`, `stack` and `lowering` quote 21 from the report.
- **`docs/kernels.md` L97 lags the packing rule.** It says a constant weight is packed when more
  than 32 rows sit on the other side; `PackedBPays` (gemm.cc L1155–1158), which the graph uses,
  packs from 12 rows (1 on AVX-512). `kernels` notes it and follows the code.
- **`docs/progress.md` L254–256 is stale on CI.** It still says CI fails before any job starts,
  while L217–219 and `ci.yml` say the workflow is manual-only. `stack` and `testing` follow the latter.
- **`docs/kernels.md` L134–169 still lags the x86 kernels in part.** A new section (L179–200) covers them,
  but L152–158 describe an `EXPECT_FLOAT_EQ` comparison, and the dot and attention timings predate AVX2,
  VNNI and F16C. `kernels` says so and follows the code.
- **`rml/llm/attention.h` describes only the one-query path.** L12–16 and L39–41 say each key is read once
  per query group and that `Attend` never allocates; from four queries on, `AttendQueries` works in blocks
  and grows a per-thread scratch on a thread's first prompt. `decoder` describes both.
- **`dot_x86.cc` L467 overstates the panel size.** The comment says every input reuses "the unpacked
  16 KiB"; `PanelBlock::q` is 64 × 64 bytes, 4 KiB. `quantization` gives 4096 bytes.
