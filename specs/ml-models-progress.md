# rayaq.ca/ml-models — build progress

This is the running log for the daily ml-models Routine. Read it first and update it last.
The contract is `specs/ml-models.md` (spec v2, read-only without the owner's say-so). This file
records where the build actually stands.

**Last updated:** 2026-12-24 (tenth weekly audit: the XGBoost pin moved to v3.5.0, and three
open models joined the upcoming list). Spec
v2 widens the section from model architectures to all of machine learning: 12 areas, 100
pages, a seven-step learning path and a fixed page format. Every queue item is ready (1-100;
audits added `matrix-decompositions`, `iterative-solvers`, `numerical-stability`,
`speculative-decoding`, `model-comparison`, `linear-attention` and `contrastive-learning`).
Nothing is queued, so the next run is the next weekly audit (spec §8.1).

## Pins

| Key | Library | Tag | Commit | Committed | License (file) | Analyzed |
|---|---|---|---|---|---|---|
| `pytorch` | PyTorch | `v2.16.0` | `27e20e8715c941909a0fabc8d9efb408936a04b1` | 2026-12-11 | BSD-3-Clause (`LICENSE`) | 2026-12-17 |
| `sklearn` | scikit-learn | `1.10.0` | `6bc0bbcca5e0d30fec68ec4be8363e5a1a787516` | 2026-12-09 | BSD-3-Clause (`COPYING`) | 2026-12-10 |
| `xgboost` | XGBoost | `v3.5.0` | `e7af83f73036892b4f82b08f73efe06b3904e392` | 2026-12-21 | Apache-2.0 (`LICENSE`) | 2026-12-24 |

The pins live in `ml_models_docs.PINS`. Each tag was the latest stable release on the analysis
date. PyTorch moved from `v2.14.1` to `v2.15.0` in the 2026-10-29 audit (`361aea4`); scikit-learn moved from `1.9.1` to `1.10.0` in the 2026-12-10 audit (`6f365a2`..`d6afb14`); PyTorch moved from `v2.15.0` to `v2.16.0` in the 2026-12-17 audit (see its row); XGBoost moved from `v3.4.2` to `v3.5.0` in the 2026-12-24 audit (`5a48713`). Every `pin:path` source in the spec's
page tables was checked to exist at its pin with `git cat-file -e`.

To verify line ranges, clone each pin shallow and sparse at its tag, in a scratch directory:

```bash
git clone --depth 1 --branch v2.16.0 --filter=blob:none --sparse https://github.com/pytorch/pytorch pt
git clone --depth 1 --branch 1.10.0 --filter=blob:none --sparse https://github.com/scikit-learn/scikit-learn skl
git clone --depth 1 --branch v3.5.0 --filter=blob:none --sparse https://github.com/dmlc/xgboost xgb
git -C pt sparse-checkout set --no-cone torch/nn torch/optim torch/amp   # plus what the page needs
```

Use `--no-cone` when the sparse-checkout list includes single files.

## The Routine

"rayaq.ca/ml-models — architecture reference agent" (`trig_01VAVRGkmCoUyweU2zQNd9m6`) runs
every 5 hours (at :44 America/Vancouver) while the queue has unbuilt pages. Once the queue is
empty it becomes the weekly audit in spec §8.1: pins, new open-weight models, and deeper
foundations such as linear algebra. Each firing starts a fresh session that follows spec §8:
pull, clone the pins, build the `← next` page to §6, maintain the pins, record here, check,
and push small commits to `main`. The phone check before each push is
`NODE_PATH=$(npm root -g) node tools/ml_models/check_mobile.js / /ml-models <ready pages>`.

No audit so far (2026-10-15 through 2026-12-17) had a tool to change a trigger's schedule, so
the trigger still fires every 5 hours. Until the owner switches it to weekly, a run that finds the last audit row less than
seven days old should record nothing and stop.

## §9 acceptance criteria

- [x] The index shows the framing, the learning path, the map, the vocabulary, the pins and
      every page grouped by area with its level (tested).
- [x] Every §5 page is ready and meets its "Must cover" column and §6 (97 of 97 ready, all
      in the §6 format).
- [x] Every link into a pinned repository uses that pin's commit (tested).
- [x] §7.5 tests exist and pass, including the §6 section order for every ready page.
- [x] No ML package in either requirements file (tested). There is no offline data yet.
- [x] Mobile at 390px: no horizontal page scroll on `/`, `/ml-models` or any ready page
      (`check_mobile.js` in headless Chromium, every run).
- [x] The Routine has run at least once in maintenance mode (the 2026-10-15 audit).

## Decisions

- **Spec v2 (2026-10-08).** At the owner's request `/ml-models` became the place to learn or
  refresh anything in ML: 12 areas, levels, the learning path, the §6 page format and a
  93-page inventory.
- **Multiple pins.** Code links go to pinned PyTorch, scikit-learn and XGBoost releases through
  `pinned_url` and the `src`/`skl`/`xgb`/`pinned` helpers; papers are cited for ideas no library
  implements. Reference repositories (nanoGPT, Hugging Face) are not linked.
- **Prerequisite-first queue**, checked by `test_progress_queue_lists_every_page_after_its_prerequisites`.
- **Connections** come from the registry via `ml_models/_connections.html` (`connections(slug)`).
- **Navigation** groups pages by area in collapsible groups; the breadcrumb names area and
  level; the footer credits every pin. `/` links to `/ml-models` after the jj internals card
  (owner's request, tested in `app_tests.py`).
- **Layout reuses `jj.css`**, linked and never edited; section styles live in `ml_models.css`.
  `ml_models.js` is progressive enhancement only (`data-ml-steps` sliders, the transformer
  page's live table and calculator).
- **`UPCOMING_MODELS`** on the index lists four tiers of notable models with their papers.
- **The transformer page's** numbers come from `attention_weights` and
  `transformer_param_count`, not torch.

## Offline data (`tools/ml_models/` → `frontend/static/ml_models/`)

None yet. Record each script here as script · command · output · seed · library version.

## Verified line ranges at the pins (for upcoming pages)

### PyTorch v2.14.1 (recheck at v2.16.0 before linking)

Ranges already cited by built pages live in their templates (and in `git log -p` on this
file); this list keeps ranges checked but not yet linked, for audits and new §5 rows.

- `torch/nn/utils/clip_grad.py`: `clip_grad_norm_` starts at 185.
- `torch/nn/attention/bias.py`: `CausalBias` 86-306, `causal_upper_left`/`causal_lower_right`
  308-376.
- `torch/nn/attention/flex_attention.py`: `BlockMask` 855-1694, `create_block_mask` 1967-2088,
  `flex_attention` starts at 2365.
- `torch/linalg/__init__.py`: `inv` 214-292, `vector_norm` 1491-1568; `matrix_norm` starts at 1570.
- `torch/_torch_docs.py` (from `add_docstr(` to `)`): `matmul` 7908-7990, `mm` 7831-7887,
  `bmm` 1706-1762, `addmm` 592-665, `baddbmm` 1512-1581.
- `torch/optim/optimizer.py`: `Optimizer` starts at 358; `state_dict` 700-791, `zero_grad`
  1048-1110.
- `torch/nn/modules/module.py`: `class Module` 407; `register_buffer` 528.
- Mixed precision, quantization, GPU execution and initialization: ranges live in their
  templates.

### scikit-learn 1.10.0 (start lines; check the end before linking a range)

Paths are under `sklearn/`. Every range the ready pages link was remapped from 1.9.1 by
diffing the two tags (difflib plus `ast` def/class spans), then checked: each path exists and
each range lies inside its file.

- Linear models, `neighbors/`, `cluster/`, similarity search, `metrics/_regression.py`,
  `impute/`, `ensemble/`, `svm/` and `inspection/`: ranges live in the templates.
- `tree/_classes.py`: `DecisionTreeClassifier` 914, `DecisionTreeRegressor` 1331;
  `categorical_features` documented at 1055-1078 (new in 1.10).
- `ensemble/_gb.py`: `GradientBoostingClassifier` 1121.
- `ensemble/_hist_gradient_boosting/gradient_boosting.py`: `HistGradientBoostingClassifier` 1878.
- `model_selection/_split.py`: `KFold` 437, `GroupKFold` 530, `StratifiedKFold` 681,
  `TimeSeriesSplit` 1104, `train_test_split` 2771.
- `model_selection/_validation.py`: `cross_validate` 102, `cross_val_score` 501,
  `learning_curve` 1780, `validation_curve` 2282.
- `preprocessing/_data.py`: `StandardScaler` 730, `MinMaxScaler` 313, `RobustScaler` 1552.
- `preprocessing/_encoders.py`: `OneHotEncoder` 476, `OrdinalEncoder` 1254.
- `pipeline.py`: `Pipeline` 93.
- `calibration.py`: `CalibratedClassifierCV` 179 (`method` docstring 219-252),
  `calibration_curve` 1333.
- `metrics/_ranking.py`: `roc_auc_score` 520, `precision_recall_curve` 1099.
- `metrics/_classification.py`: `f1_score` 1453, `log_loss` 3320, `brier_score_loss` 3710.
- `linear_model/_logistic.py`: `_check_solver` 97-140, `LogisticRegression` docstring
  1152-1338, `__init__` 1462-1491.

### XGBoost v3.5.0 (start lines)

- `python-package/xgboost/training.py`: `train` 53-212.
- `python-package/xgboost/sklearn.py`: `XGBModel` 902, `XGBClassifier` 1793.
- `src/tree/split_gain.h` (new in 3.5): `CalcWeight` 89-102, `CalcGain` 105-120.
- `src/tree/hist/evaluate_splits.h`: `EnumerateSplitImpl` 47-135.
- `src/tree/tree_model.cc`: `RegTree::FinalizeLeaves` 951-963.

## Known gaps and deviations

- Where a list above gives only a start line, the end line is unverified. Check the end
  before linking a range. A naive "next top-level line" scan gets fooled by unindented
  docstrings and comments; it gave a wrong end for `RMSNorm`, which was corrected by hand.
- Every index map box links to its page.
- The index map still covers only the architecture area. Widen it to all 12 areas once a
  page in each of the first few areas is ready.
- From Python 3.12 the built-in `sum()` compensates float rounding, which broke ten
  `numerical-stability` tests and made `/ml-models/numerical-stability` return 500 (a
  `log10` of an exact zero). Since the 2026-12-17 audit `ml_models_docs.py` defines its own
  left-to-right `sum`, so the suite and every page render identically on 3.11 and 3.13. CI
  runs 3.11; the production VM's Python version is not recorded here, so whether the live page
  was failing before that fix is unknown.

## First to forty-third runs (2026-10-08 to 2026-10-15) — condensed

Runs 1-3 wrote the spec (v1, then v2), the registry, `LEARNING_PATH`, the §6 and queue tests,
`check_mobile.js` and the Routine. Every run since adds, per page, a tested-helpers commit, a
page commit (page, `ready`, queue ✓) and a `docs:` commit, building queue items 1-84 in order
(three per run from run 28 to run 42, which built preference-optimization,
retrieval-augmented-generation and checkpointing; run 43 built reproducibility,
state-space-models and profiling and emptied the queue). `6f0803f` fixed 13 templates that read a missing `pins.X.version` key.
Pins never moved. The ranges each page links live in its template (grep `src(`, `skl(`,
`xgb(`); `git log -p` on this file has every old commit table, range list and run detail.

Findings worth keeping:

- sklearn's `Entropy` criterion is in bits; XGBoost's `loss_chg` has no ½. `AdamW` is `Adam`
  with `decoupled_weight_decay=True`. `nn.Linear` uses `kaiming_uniform_(a=math.sqrt(5))`,
  a bound of exactly 1/√fan_in. `_SigmoidCalibration` predicts `expit(-(a_*T + b_))`.
- Cross-checks ran in scratch venvs, never in requirements: scikit-learn 1.9.1, torch 2.14.1,
  XGBoost 3.2.0 (3.4.2 is not on the mirror; the formulas used are unchanged).
- Use the one-sided Jacobi SVD (eigenvalues of AᵀA squared the condition number).
- `.jj-diagram svg text { fill: var(--jj-text) }` beats an SVG `fill=` attribute, so coloured
  diagram text must use `style="fill: ..."`.
- `ml_models_docs.py` is one ~10,000-line namespace: grep for a helper name before adding it,
  and read the pytest result before committing (run 34 pushed one red commit, `b333b79`, when
  a new `pack_sequences` shadowed the RNN page's helper; `a6aae02` renamed it).
- Jinja: a context dict key named `values`, `items` or `keys` resolves to the dict method;
  macros return Markup, so do arithmetic before calling them, never on their output.
- Chinchilla's Approach 3 constants give about 32B params / 3.0T tokens at its budget, not
  70B; the 20-tokens rule recovers 70B / 1.4T. scikit-learn's `NMF` treats blanks as zeros.
  Decode at 2,048 context tops out near 49 FLOP/byte against a ridge of 295. ViT's counter
  matches torchvision exactly; split conformal coverage is marginal, not per-group.
- Counters that match published totals: SD v1 UNet 859,520,964, DiT-XL/2 674,834,720,
  Llama 2 7B 6,738,415,616, PEFT's LoRA r=8 on q,v 4,194,304.
- PCA's float `n_components` keeps the smallest k whose cumulative ratio is strictly above t
  (`searchsorted(..., side="right") + 1`). Mixtral 8x7B counts 46.70B total, 12.88B active.
  On ±1 data one flow-matching Euler step sends every sample to the data mean.
- Tabular DPO lands on the closed-form optimum π_ref·exp(r/β)/Z to 1.5e-6; on a unanimous
  pair DPO's margin keeps growing while IPO settles at 1/(2τ). A full checkpoint resume
  replays steps bit for bit, and forgetting any one piece (scheduler, optimizer, RNG, data
  position) gives a different run, often with a lower loss. Young's T* = √(2CM).
- DataLoader workers reseed `random`, torch and NumPy at the pin; the trap is a generator
  built in `Dataset.__init__`. A HiPPO-LegS SSM gives the same outputs as a recurrence and
  a convolution to 1e-16. A six-kernel step reads 7.0 ms synced, 0.03 ms unsynced.
- The CLIP logit gradient is (P_row + P_colᵀ − 2I)/(2N). `cross_entropy` ends at 3569 and
  `F.scaled_dot_product_attention` is 6493-6671 at v2.16.0.

Open gaps from these runs:

- Every paper reference so far was cited from memory (arxiv.org is unreachable through the
  proxy); pre-arXiv papers and the GPT-2 report have no link. Each page's references list
  is the full set to re-check once arxiv is reachable.
- Run 42's invented examples are labelled on their pages: the preference counts and "true"
  reward, the RAG manual and its trigram/soft-match stand-ins for trained encoders, and the
  checkpointing failure rate, save times and 7B size. KTO is prose only (exact loss not
  checked); selective activation checkpointing and stateful data loaders are not covered.
- Ideas no pin implements follow their papers: WordPiece training, BM25, GPTQ, LLM.int8(), RL,
  IVF/PQ/HNSW, GANs, R1, FID, ARIMA/STL/MASE, sequence packing, serving systems, ECE,
  propensity weighting, DiD, uplift, GNNs, diffusion samplers, MinHash, scaling-law fits, ALS,
  gradient caching, bandits, drift detectors and conformal prediction.
- Invented, labelled examples: `gpu-execution`'s GPU, `model-serving`'s model, the
  data-loading worker timeline and the latency page's round-number hardware (roofline bounds,
  not measurements). `mixed-precision`'s fp8 recipes, the SwiGLU "2/3 hidden size" remark,
  the H100 peak and Llama 3 8B's 15T tokens are general knowledge; Hinton–Vinyals–Dean's T²
  remark was confirmed only through secondary quotes.
- The end lines of the HistGradientBoosting regressor `__init__`, `_incremental_fit_estimator`
  and `Lasso` were inferred.
- Topic named in plain text with no page: `contrastive-learning` (run 37 pages); it got its
  page in the 2026-12-03 audit. `speculative-decoding` got its page in the 2026-11-12 audit.
- No pin implements a UNet, LoRA/PEFT, NF4, an ANN index or logQ correction; the two-tower
  serving numbers are an invented, labelled configuration.
- PSI's 0.1/0.25 thresholds are an industry convention; Whisper, EnCodec, Flamingo and LLaVA
  details follow the papers from memory, and the fusion model is invented and labelled.
- UMAP is in no pin. Since run 41 the PyTorch wheel download is blocked, so page snippets
  are checked against the stdlib helpers (and NumPy mirrors), not run under torch.
- Page commits exceed 400 lines because each template is one file.

## Weekly audits

| Date | Checked | Found | Added |
|---|---|---|---|
| 2026-12-24 | Pins (`git ls-remote --tags`), the XGBoost v3.5.0 release notes and a diff of every linked XGBoost file against v3.4.2; the Hugging Face models API (by 7-day likes) and papers API | XGBoost `v3.5.0` is final (2026-12-21); PyTorch v2.16.0 and scikit-learn 1.10.0 are still the latest stable. All 44 XGBoost links on 4 pages were remapped: `CalcWeight`/`CalcGain` moved to `split_gain.h`, `EnumerateSplit` became `EnumerateSplitImpl` (skips empty bins, reports missing values from the forward scan), leaves are now scaled by the learning rate in `RegTree::FinalizeLeaves`, `scale_pos_weight` applies only to logistic objectives, `XGBRanker.score` uses `best_iteration`. INTELLECT-4, Hydra-1-Flash and Nemotron-Labs Dory 2.0 (Elastic Latent Recurrence) qualified with arXiv reports; FLiTo and ActionMeshV2 (3D/4D generation) have reports but no page area to link; Muse-Glimmer-1.5, NemoChonk-Flash/Nano, Nemotron-Labs-Cascade-3, Relic-Y2K, Hy4.1-flash, SmolSwarm-9B and several speech models have no report of their own | `5a48713` the XGBoost pin and remapped templates; `459b35d` the three `UPCOMING_MODELS` entries; this record. No page added |
| 2026-12-17 | Pins (`git ls-remote --tags`) and a diff of every linked PyTorch file between v2.15.0 and v2.16.0; the Hugging Face models API (by 7-day likes) and model cards; the suite under Python 3.13 | PyTorch `v2.16.0` is final (2026-12-11); scikit-learn 1.10.0 and XGBoost v3.4.2 are still the latest stable. All 718 PyTorch ranges on 65 pages were remapped (340 moved, 58 of them with changed content, reviewed by hand). No open-weight release since 2026-12-10 qualified: DeepSeek-V4.1-Flash-1214 is a checkpoint refresh with no new report; NemoChonk-Nano-95B-A7B-Preview, ACE Music v1 Flash (a looped transformer for music), clef-2, Inkling-2-Mini-Base and realtime1-mini-thinker have no arXiv report. Under Python ≥ 3.12 the worked examples changed and `numerical-stability` returned 500 | `54eacb4` a version-independent `sum` for the helpers, with a test; the seven `remap pytorch links to v2.16.0` commits; the pin commit; this record. No page added (the remap was this audit's work) |
| 2026-12-10 | Pins (`git ls-remote --tags`); the scikit-learn 1.10.0 changelog and a diff of every linked file; the Hugging Face models API (by 7-day likes), model cards and the Hugging Face papers API | scikit-learn 1.10.0 is final (2026-12-09); PyTorch v2.15.0 and XGBoost v3.4.2 are still the latest stable. All 453 scikit-learn links on 38 pages were remapped and the 1.10 API changes written in. FLUNG 8B qualified (open weights and an arXiv paper): a language flow model trained with variational flow matching. Nanbeige4.3-3B and Qwen4-35B-A3B have no linkable arXiv report | `6f365a2`, `106bd5f`, `f83aaf1`, `39f188d` the remapped templates; `d6afb14` the pin; `a6f6797` the FLUNG 8B `UPCOMING_MODELS` entry; this record |
| 2026-12-03 | Pins (`git ls-remote --tags`); the Hugging Face models API (by likes, created since the last audit), model cards, `config.json` files and the Hugging Face papers API; the specialized area against topics pages name but do not cover | No pin moved: PyTorch v2.15.0 (v2.16.0-rc2 is the newest tag), scikit-learn 1.9.1 (1.10.0rc1 is the newest) and XGBoost v3.4.2 are still the latest stable. Xing4.1-Preview qualified (open weights and a technical report, arXiv 2611.22115): 285B total, about 17B active, 256 routed experts with 8 chosen plus one shared, MLA with DeepSeek Sparse Attention, a 1M-token YaRN context, one MTP layer, pretrained on 8,192 Ascend 910C cards. Ergo has no technical report. InfoNCE, MoCo and collapse were named on `loss-functions`, `multimodal-models` and `two-tower-models` with no page of their own (logged as a gap since spec v2) | `bd7fcaa` contrastive-learning helpers and tests; `e15bebb` the `contrastive-learning` page (§5 row, registry, queue 100) plus the Xing4.1-Preview `UPCOMING_MODELS` entry |
| 2026-11-26 | Pins (`git ls-remote --tags`); Hugging Face model cards and the Hugging Face papers API for recent open-weight releases; the architectures area against hybrid linear-attention models | No pin moved: PyTorch v2.15.0, scikit-learn 1.9.1 and XGBoost v3.4.2 are still the latest stable. GigaChat 4 (open weights and a technical report: 48 Gated DeltaNet and 16 MLA layers, DSA in the MLA layers, a 1M-token context) and Ternary Bonsai 2 27B (open weights and a whitepaper: ternary weights at about 1.71 bits per weight with a Walsh-Hadamard rotation) qualified. ERNIE 5.5 Flash Preview and Kimi K3.1 Pro have no report of their own; Raon-1 mini's report could not be confirmed; Kolibri-1.1's site was unreachable. No page covered linear attention, the delta rule or hybrid GDN stacks, though `state-space-models` and several models already relied on them | `09d8468` linear-attention helpers and tests; `5d52625` the `linear-attention` page (§5 row, registry, queue 99) plus the GigaChat 4 and Ternary Bonsai 2 27B `UPCOMING_MODELS` entries |
| 2026-11-19 | Pins (`git ls-remote --tags`); Hugging Face model cards for recent open-weight releases; the data-evaluation area for comparing models | No pin moved: PyTorch v2.15.0, scikit-learn 1.9.1 and XGBoost v3.4.2 are still the latest stable. No open-weight release qualified: Kimi K3.1 Pro, Inkling 2 Small, Ripple-65B Preview and Hy4 flash (open weights since 2026-11-17) have no paper or technical report. Data evaluation had no page on whether one model really beats another (paired tests, McNemar, bootstrap intervals, corrected CV tests, multiple comparisons) | `b00e98f` model comparison helpers and tests; `e1f82d3` the `model-comparison` page (§5 row, registry, queue 98) |
| 2026-11-12 | Pins (`git ls-remote --tags`); Hugging Face model cards and reports for recent open-weight releases; the inference area against topics pages name but do not cover | No pin moved: PyTorch v2.15.0, scikit-learn 1.9.1 and XGBoost v3.4.2 are still the latest stable. Mistral Large 4 qualified (open weights and a technical report): a 16× smaller KV cache that cost little perplexity but lost ground on SWE-bench Verified, then mid-pretraining surgery to DeepSeek Sparse Attention, and a DSpark speculator with block verification. Kimi K3.1 Pro has no report, Hy4 has no open weights, GLM-5.2 is not new. Speculative decoding was named on several pages with no page of its own | `eade8dc` an "agentic penalty" section on `kv-cache` plus the Mistral Large 4 `UPCOMING_MODELS` entry; `4d78fca` exact speculative-decoding helpers and tests; `9f30a4e` the `speculative-decoding` page (§5 row, registry, queue 97) |
| 2026-10-29 | Pins (`git ls-remote --tags`); Hugging Face model cards and reports for recent open-weight releases; the foundations area for floating point and conditioning | PyTorch `v2.15.0` is final (2026-10-27); scikit-learn 1.9.1 and XGBoost v3.4.2 are still the latest stable. No open-weight release qualified: Reflection Beam 1.0's report is still "coming", Muse Spark Open has only an evaluation-methodology note, Mistral Large 4 weights are due 2026-10-31, MiniMax M3.1-Flash could not be verified. Foundations had no page on rounding error, conditioning or stable rewrites | `361aea4` the PyTorch pin to v2.15.0 (every linked range rechecked); `bfc791c` the `numerical-stability` page (§5 row, registry, queue 96) |
| 2026-10-22 | Pins (`git ls-remote --tags`); Hugging Face model cards and reports for recent open-weight releases; the foundations area for numerical linear algebra beyond factorizations | No pin moved (PyTorch v2.15.0 is still rc7). DeepSeek-V4.1-Flash has weights and a report (cross-layer KV sharing, FP4 KV cache); Muse Spark Open, Reflection Beam and Mistral Large 4 have no report or open weights yet, so they were skipped. Foundations had no iterative solvers (CG, Krylov, preconditioning) | `15c05d9` a cross-layer sharing and FP4 section on `kv-cache` plus its `UPCOMING_MODELS` entry; `ab96a0f` the `iterative-solvers` page (§5 row, registry, queue 95) |
| 2026-10-15 | Pins (`git ls-remote --tags`); the Kimi K2, DeepSeek-V3.2-Exp and MiMo-V2-Flash reports; `torch/optim/_muon.py`; the foundations area against `torch.linalg` | No pin moved (PyTorch v2.15.0 is still rc only). Muon and QK-Clip had no coverage; foundations stopped at eigen/SVD with no LU, QR, Cholesky, least squares or matrix norms | `063d6ab` three `UPCOMING_MODELS` entries; `045a59f` a Muon/QK-Clip section on `optimizers`; `736023a` the `matrix-decompositions` page (§5 row, registry, queue 94) |

Notes from the 2026-10-15 to 2026-12-10 audits (condensed; `git log -p` on this file has
the full notes):

- Reports were read from Hugging Face or GitHub, pinned to commits where possible; arxiv.org
  and WebFetch were unreachable. Several classic references on audit pages are cited from
  memory without links. No PyTorch snippet ran (the wheel download is blocked).
- Candidates: NVFP4/MXFP4, ternary weights and Hadamard rotation on `quantization`;
  prefill–decode disaggregation and context parallelism on `model-serving`; GDN replay for MTP
  drafting and DSpark on `speculative-decoding`; Gated DSA, IndexPool and LatentMoE once
  reports exist; supervised contrastive loss, DINO-style self-distillation and masked image
  modelling.
- scikit-learn 1.10 (2026-12-10): `LogisticRegression` takes `alpha` (= 1/C), `solver="auto"`
  with `newton-cd`/`newton-cd-gram`, and deprecates liblinear, `dual` and
  `intercept_scaling`; trees split natively on categorical features; `IterativeImputer` is
  stable; `stable_cumsum` is gone. Not yet described: k-means++ probability accumulation,
  `n_bins="cube_root"` in `calibration_curve`, the new logistic solvers' internals.
  Missing-data's cross-checks still name scikit-learn 1.9.1, the version they ran under.
- Nanbeige4.3-3B (report only as a PDF on Hugging Face) and Qwen4-35B-A3B (cites an
  unpublished report) were not added: the `UPCOMING_MODELS` test requires an arXiv link.

Notes from the 2026-12-17 audit (condensed): the v2.16.0 remap went through difflib equal
blocks with hand remaps for `SDPBackend`, `nn.ModuleList` and `ProfilerAction`. Not yet
described from v2.16.0: `disallow_implicit_grad_accumulation`, `torch.load` no longer
dispatching TorchScript archives, `preserve_state_dtype_on_load`, `clip_grad` `dtype`,
uneven `fully_shard`, `.zst` chrome traces.

Notes from the 2026-12-24 audit:

- XGBoost v3.5.0 changes in linked code not yet described: `max_cat_to_onehot` now defaults to
  one-hot for every categorical split (UINT32_MAX); new `multi_projection_ratio`;
  `binary:logitraw` and `reg:squaredlogerror` deprecated (gblinear still deprecated);
  `base_weights` are serialized before the learning rate; the ranking intercept is zero;
  `ndcg`/`map` without a cutoff use the full list; `IsValidExpandEntry` tests
  `!(loss_chg > 0)` instead of `kRtEps`.
- Candidate page: looped / latent recurrent language models (ELR, ACE Music's looped
  transformer). Not built this week; the ELR abstract alone is not enough to write the
  mechanics to §6 depth.
- Gaps: there is still no tool to change the trigger's schedule, so it fires every 5 hours.
  arxiv.org returned 403 through the proxy; reports were read through the Hugging Face papers
  API, and WebSearch/WebFetch were not used. Foundations: no new gap found.

## Queue

1. `tensors-and-shapes` ✓
2. `vectors-and-dot-products` ✓
3. `matrix-multiplication` ✓
4. `derivatives-and-gradients` ✓
5. `chain-rule` ✓
6. `probability-and-distributions` ✓
7. `expectation-and-variance` ✓
8. `entropy-and-kl` ✓
9. `loss-functions` ✓
10. `linear-regression` ✓
11. `logistic-regression` ✓
12. `neurons-and-layers` ✓
13. `backpropagation` ✓
14. `optimizers` ✓
15. `embeddings` ✓
16. `attention` ✓
17. `layernorm-and-residuals` ✓
18. `transformer` ✓
19. `training-loop` ✓
20. `decoder-only-llm` ✓
21. `decoding` ✓
22. `kv-cache` ✓
23. `learning-paradigms` ✓
24. `generalization` ✓
25. `data-splits` ✓
26. `preprocessing` ✓
27. `data-leakage` ✓
28. `classification-metrics` ✓
29. `cross-validation` ✓
30. `decision-trees` ✓
31. `gradient-boosting` ✓
32. `overfitting` ✓
33. `bias-variance` ✓
34. `regularization` ✓
35. `activation-functions` ✓
36. `linear-algebra-toolkit` ✓
37. `missing-data` ✓
38. `computation-graphs` ✓
39. `cnns` ✓
40. `autoregressive-models` ✓
41. `tokenization` ✓
42. `nearest-neighbors` ✓
43. `similarity-search` ✓
44. `gpu-execution` ✓
45. `mixed-precision` ✓
46. `quantization` ✓
47. `reinforcement-learning` ✓
48. `bayes-rule` ✓
49. `class-imbalance` ✓
50. `random-forests` ✓
51. `initialization` ✓
52. `rnns-and-lstms` ✓
53. `autoencoders` ✓
54. `variational-autoencoders` ✓
55. `positional-encoding` ✓
56. `clustering` ✓
57. `vector-indexes` ✓
58. `distillation` ✓
59. `time-series` ✓
60. `regression-metrics` ✓
61. `support-vector-machines` ✓
62. `learning-rate-schedules` ✓
63. `gans` ✓
64. `encoder-only` ✓
65. `learning-to-rank` ✓
66. `data-loading-and-batching` ✓
67. `model-serving` ✓
68. `causal-inference` ✓
69. `calibration` ✓
70. `graph-neural-networks` ✓
71. `diffusion-models` ✓
72. `pretraining` ✓
73. `collaborative-filtering` ✓
74. `gradient-accumulation` ✓
75. `latency-and-throughput` ✓
76. `online-learning` ✓
77. `uncertainty` ✓
78. `vision-transformer` ✓
79. `diffusion-unet` ✓
80. `fine-tuning` ✓
81. `two-tower-models` ✓
82. `distributed-training` ✓
83. `monitoring-and-drift` ✓
84. `multimodal-models` ✓
85. `pca` ✓
86. `mixture-of-experts` ✓
87. `flow-matching` ✓
88. `preference-optimization` ✓
89. `retrieval-augmented-generation` ✓
90. `checkpointing` ✓
91. `reproducibility` ✓
92. `state-space-models` ✓
93. `profiling` ✓
94. `matrix-decompositions` ✓
95. `iterative-solvers` ✓
96. `numerical-stability` ✓
97. `speculative-decoding` ✓
98. `model-comparison` ✓
99. `linear-attention` ✓
100. `contrastive-learning` ✓

Nothing is queued. Each audit appends at most two pages here. From now on the Routine runs the weekly audit (spec §8.1): for each pin it checks for a newer stable release (never an rc, beta or dev tag). When one
exists, it diffs every file the ready pages link to between the pin and that tag, updates the
affected line ranges and claims, and moves the pin.
