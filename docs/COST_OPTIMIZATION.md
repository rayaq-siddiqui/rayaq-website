# Cost optimization log

Maintained by the weekly "rayaq.ca — weekly server cost optimization" Routine. Rewritten
each run; **Considered and rejected** carries forward. Scope is application code only —
server configuration (Caddy, gunicorn, systemd, the VM) is out of scope by the owner's choice.

## 2026-12-28

**Verdict:** the weather redesign (100 cities instead of 4) landed with a fixed ceiling on calls to
Open-Meteo, and a view can no longer block the worker. The weekly figures for the other pages are
from 2026-12-27: 339 routes, 26.9 s to render them all cold, 73 ms warm, 17.3 MB of cached pages.

### Landed

`/weather` and `/weather/<slug>`, measured with a stubbed upstream in a fresh process, 300 views each:

| | Before | After |
|---|---|---|
| Cities | 4 | 100 |
| Requests to Open-Meteo, busiest day | 96 | 48 |
| Calls as Open-Meteo counts them, busiest day | 96 | 4,800 of the 10,000 allowed |
| While Open-Meteo is down | up to 4 requests on every view, 20 s of the only worker | at most 14 requests a day, no view waits |
| `/weather` HTML, gzipped | 2.0 KB | 10.0 KB |
| First visit, everything weather-specific, gzipped | 79.8 KB (76.5 KB is Chart.js from a CDN) | 33.6 KB (map 16.0 KB) |
| City page HTML, gzipped | none | 4.5 KB |
| Render p50 | 1.3 ms | `/weather` 6.3 ms, city page 2.5 ms |
| Memory after 600 views | 44.4 MB | 53.7 MB |

- One request covers every city, at most every 30 minutes and only after a visit. It asks for ten
  variables and seven days, which Open-Meteo counts as one call per city. Hovering makes no requests.
- The answer is saved to a 128 KB file that threads and processes share, so a restart doesn't refetch.
- Failures wait 30 minutes, then 1 hour, then 2, including when there has never been an answer.
- The extra memory is mostly the parsed forecasts and the largest answer while it is being read.

### Needs the owner

1. **Stray screenshots in `backend/`.** `tf_arch.png`, `tf_attn.png`, `tf_calc.png` and
   `tf_tier.png` (231 KB) came in with `e476f70`. Nothing references them and Flask doesn't
   serve `backend/`, so they cost nothing at runtime, only clone and pull size. They came
   from another Routine's commit, so they're left for the owner to delete.
2. **Slow first renders of simulation pages in `/ml-models`.** The slowest pages run real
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
- **Caching the rendered `/weather` page** (2026-12-28). It would save about 6 ms per view, but local
  times change every minute, so it needs its own expiry. Not worth it at this site's traffic.
- **A JSON endpoint for the map's previews** (2026-12-28). They are part of the page, about 2.5 KB
  gzipped, so a separate request would cost more than it saves.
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

Versioned static assets with year-long caching, the shared 30-minute weather file, and the
reference page cache (bytes, bounded by the number of ready pages and section indexes,
335 today).
