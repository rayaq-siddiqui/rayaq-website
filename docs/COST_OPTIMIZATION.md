# Cost optimization log

Maintained by the weekly "rayaq.ca — weekly server cost optimization" Routine. Rewritten
each run; **Considered and rejected** carries forward. Scope is application code only —
server configuration (Caddy, gunicorn, systemd, the VM) is out of scope by the owner's choice.

## 2026-12-20

**Verdict:** nothing landed. Since 2026-12-13 the code changes are pin and link moves in
`/jj`, `/jj-dojo`, `/jj-vfs-poc` and `/rml`, plus one new helper: `ml_models_docs.py` now
shadows `sum()` with a left-to-right Python loop so worked examples keep 3.11 rounding on
newer Pythons.
`/assembly-agents` and `showcase.json` still don't exist in the app.

### Landed

Nothing. Measured in a fresh process across all 339 routes (all 200, `/weather` stubbed):

- Rendering every page cold takes 21.3 s in total (17.1 s last run). The slowest are still
  the `/ml-models` simulation pages (item 3 below): random-forests 1737 ms, distillation
  1550 ms, vector-indexes 1413 ms, diffusion-models 1017 ms, online-learning 736 ms.
  Repeated runs of `/ml-models` alone ranged 16.7–20.1 s on unchanged code, so most of the
  rise is machine noise; the new `sum()` adds at most ~0.2 s of CPU (see rejected list).
- Warm: all 339 cached pages re-served in 81 ms. `import app` is 169 ms, mostly Flask.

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
   `random.gauss` calls); online-learning is next at 736 ms. Each costs that once per
   worker start. Making them faster means precomputing their figures offline
   into committed data, the way torch figures already are, or changing the simulations,
   and either risks float-level changes to the pages. That is the ml-models Routine's call.

### Considered and rejected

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
339 today).
