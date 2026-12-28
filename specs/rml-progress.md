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

The queue is empty. New modules or examples upstream get a row here (spec §5 "New code upstream").

## Daily Routine

"rayaq.ca/rml — architecture reference agent" (`trig_013XRvvZHP2ya9Z56nrmi7B1`), daily
12:44 UTC on Opus 5.5, fresh session per run (weekly on Saturdays until 2026-10-24). Each
run follows rml upstream first (re-checks ready pages, moves the pin), then builds up to
three queued pages; once the queue is empty it keeps following upstream daily. The
session-only `/loop` jobs that built pages earlier are retired.

## Log

Keep only the latest runs here; the history is in `jj log -p specs/rml-progress.md`.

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
