# Cost optimization log

Maintained by the weekly "rayaq.ca — weekly server cost optimization" Routine. Rewritten
each run; **Considered and rejected** carries forward. Scope is application code only —
server configuration (Caddy, gunicorn, systemd, the VM) is out of scope by the owner's choice.

## 2026-12-27

**Verdict:** nothing landed. Since 2026-12-20 the app code changed only in pins, registry
entries and source links (`/jj`, `/jj-dojo`, `/jj-vfs-poc`, `/rml`, `/ml-models`); no rendering,
weather or static-asset code changed. `/assembly-agents` and `showcase.json` still don't exist.

### Landed

Nothing. Measured in a fresh process across all 339 routes (all 200, weather fetch stubbed):

- Rendering every page cold took 26.9 s (21.3 s last run). The machine was slower this time and
  the rendering code is unchanged. The slowest are still the `/ml-models` simulation pages
  (item 3 below).
- Warm: all 339 re-served in 73 ms; the 335 cached pages hold 17.3 MB. `import app` is 191 ms.
  p50: `/` 0.30 ms, `/weather` 0.76 ms, `/resume` 0.61 ms.

### Needs the owner

1. **Weather outage behaviour** (carried from 2026-10-02, unchanged). A failed Open-Meteo
   fetch isn't cached, so while the API is down every `/weather` view makes 4 sequential
   calls with 5 s timeouts. That can block the only sync worker for up to 20 s per view.
   Options: cache failures for ~30 s, and/or fetch all four cities in one Open-Meteo
   request (it accepts comma-separated coordinates), cutting outbound calls per refresh
   from 4 to 1. Either changes what visitors see during an outage, and the second changes
   the `_fetch_weather` test seam.
2. **Stray screenshots in `backend/`.** `tf_arch.png`, `tf_attn.png`, `tf_calc.png` and
   `tf_tier.png` (231 KB) came in with `e476f70`. Nothing references them and Flask doesn't
   serve `backend/`, so they cost nothing at runtime, only clone and pull size. They came
   from another Routine's commit, so they're left for the owner to delete.
3. **Slow first renders of simulation pages in `/ml-models`.** The slowest pages run real
   simulations at render time: random-forests 1737 ms, distillation 1550 ms,
   vector-indexes 1413 ms, diffusion-models 1017 ms, measured 2026-12-20 (about 1M
   `random.gauss` calls); overfitting (~850 ms of CPU, measured 2026-12-27) and
   online-learning (736 ms) are next. Each costs that once per worker start. Making them faster means precomputing their figures offline
   into committed data, the way torch figures already are, or changing the simulations,
   and either risks float-level changes to the pages. That is the ml-models Routine's call.

### Considered and rejected

- **Memoizing the worked-example helpers** (2026-12-27). Pages such as overfitting call the
  same helper several times per render, so every helper averaging over 4 ms per call was
  checked for repeated identical arguments across all `/ml-models` and `/leetcode` pages. Only
  two repeats exist (`lasso_coefficients` 23 ms, `repeated_cv_means` 7 ms), 30 ms in total per
  worker start. Not worth a cache that holds results for the life of the process.
- **Dead CSS** (2026-12-27). Only `.cc-life` (`jj_cloud.css`) and `.vfs-group` (`jj_vfs.css`)
  match nothing, about 200 bytes in year-cached files that belong to other Routines.
- **Faster `sum()` in `ml_models_docs.py`** (2026-12-20). It is called ~1.3M times while
  the slowest pages render. `functools.reduce(operator.add, ...)` keeps the same
  left-to-right rounding and identical output, but it is slower than the loop on 3.11
  (0.15 vs 0.10 µs for 2 items, 3.07 vs 2.71 µs for 200). Using the builtin when
  `sys.version_info < (3, 12)` saved ≤0.2 s of CPU across the seven slowest pages, within
  noise, paid once per worker start, and adds version branching to another Routine's file.
- **Caching the formatted weather rows.** On a warm cache, `get_weather_for_cities`
  re-parses and re-formats 4 × 24 hourly timestamps on every view: 125 µs of `/weather`'s
  0.44 ms p50. Caching the rows next to the raw fetch would save ~0.12 ms per view, but it
  adds state that has to expire with the 1-hour TTL. At this site's traffic it isn't worth
  it (same call as caching `/` and `/resume`).
- **Minifying the reference pages' HTML.** It would save whitespace, but the routine
  requires their output to stay byte-identical, and compression in transit is server
  config (out of scope).
- **Pre-rendering every reference page at startup.** Bytes caching already makes a cold
  page a one-off cost of ~1–2 ms. Warming all 240 pages at boot would lengthen restarts and
  hold pages that nobody requests.
- **Caching `/` and `/resume` output.** They already render in 0.2–0.5 ms. Not worth the
  extra state.
- **Import time / module memory.** `import app` is ~150 ms of wall time, mostly
  Flask/Werkzeug, paid once per worker start. The app's own modules account for ~2 MB
  (largest: `leetcode_docs` 0.19 MB, `ml_models_docs` 0.18 MB, `jj_docs` 0.1 MB). Nothing
  worth trimming.
- **Unused dependencies:** `requirements.txt` is flask, gunicorn, requests, all used
  (`requests` by `weather.py`).

### Already optimal

Versioned static assets with year-long caching, the per-city weather TTL cache, and the
reference page cache (bytes, bounded by the number of ready pages and section indexes,
335 today).
