# Cost optimization log

Maintained by the weekly "rayaq.ca — weekly server cost optimization" Routine. Rewritten
each run; **Considered and rejected** carries forward. Scope is application code only —
server configuration (Caddy, gunicorn, systemd, the VM) is out of scope by the owner's choice.

## 2026-12-13

**Verdict:** nothing landed. Since 2026-12-06 the code changes are pin and link moves in
`/jj`, `/jj-dojo`, `/rml` and `/ml-models` (scikit-learn 1.10.0) and two `/leetcode` text
fixes; none adds a per-request cost. `/assembly-agents` and `showcase.json` still don't exist
in the app.

### Landed

Nothing. Measured in a fresh process across all 339 routes (all 200, `/weather` stubbed):

- Rendering every page cold takes 17.1 s in total (15.9 s last run; same code paths, the
  difference is machine noise). The slowest are still the `/ml-models` simulation pages
  (item 3 below): random-forests 1388 ms, distillation 1188 ms, vector-indexes 1014 ms,
  diffusion-models 790 ms, online-learning 656 ms.
- Warm requests: `/` 0.21 ms, `/resume` 0.42 ms, `/weather` 0.21 ms (stubbed), `/health`
  0.13 ms; all 339 cached pages re-served in 75 ms. Peak RSS after the warm pass: 41 MB.
- `import app` is 160 ms, mostly Flask, in line with earlier runs.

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
   simulations at render time: random-forests 1388 ms, distillation 1188 ms,
   vector-indexes 1014 ms, diffusion-models 790 ms, measured 2026-12-13 (about 1M
   `random.gauss` calls); online-learning is next at 656 ms. Each costs that once per worker start. Making them faster means precomputing their figures offline
   into committed data, the way torch figures already are, or changing the simulations,
   and either risks float-level changes to the pages. That is the ml-models Routine's call.

### Considered and rejected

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
