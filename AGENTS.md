# AGENTS.md

This file provides shared guidance to Claude Code, Codex, and other coding agents when working with code in this repository.

## What this is

`rayaq.ca` — a personal website. Flask backend, server-rendered HTML frontend (no JS framework, no build step). Deployed on a single GCP VM behind Caddy, with GitHub Actions handling CI (tests) and CD (deploy).

## Architecture

```
backend/            Flask app (Python) — all server-side logic
  app.py            Route definitions only. Keep business logic out of here.
  weather.py        Open-Meteo client: one request for every city, at most every 30 minutes, with the
                     answer saved to a file that all threads and processes share
  weather_cities.py The 100 cities, their regions, the map projection and the city search
  weather_sun.py    Sunrise, sunset and the map's night shading
  weather_view.py   Turns the saved weather into what the two weather templates show
  resume_data.py    Plain Python data (dicts/lists) that _resume.html renders — this
                     is the single source of truth for resume content, not the template
  static_assets.py  Appends ?v=<mtime> to static URLs so they can be cached for a year
  rendered_pages.py Keeps each /jj* reference page's HTML after its first render; pages only
                     change on a deploy, which restarts the process
  jj_docs.py        The /jj section: upstream pin, page registry, pinned source-link
                     helper, protobuf message list, and page rendering (see "jj" below)
  jj_dojo_docs.py   The /jj-dojo section: the same shape for the Jujutsu Dojo VS Code
                     extension (see "jj-dojo" below)
  jj_vfs_docs.py    The /jj-vfs-poc section: the same shape for the jj-vfs-poc FUSE file
                     system, plus a jj-lib link helper and the FUSE op list (see "jj-vfs-poc" below)
  jj_cloud_docs.py  The /jj-commit-cloud-poc section: the same shape for the commit cloud,
                     with the protobuf item list (see "jj-commit-cloud-poc" below)
  ml_models_docs.py The /ml-models section: PyTorch/scikit-learn/XGBoost release pins, areas,
                     page registry, learning path, pinned source-link helpers, and page
                     rendering (see "ml-models" below)
  leetcode_docs.py  The /leetcode section: problem lists, areas, page registry, learning path,
                     the PROBLEMS table (every Blind 75 / Grind 169 / NeetCode 150 / NeetCode 250 problem and
                     its home page), coverage, and page rendering (see "leetcode" below)
  rml_docs.py       The /rml section: rml upstream pin, page registry, MODULES and EXAMPLES,
                     pinned source/tree link helpers, and page rendering (see "rml" below)
  cloudmesh_docs.py The /cloudmesh section: pins for its three upstream repositories, page registry,
                     the published results and shuffle runs, and page rendering (see "cloudmesh" below)
  site_index.py     SECTIONS and ENTRIES: every public page's path, title and summary. The
                     sitemap, search and 404 page all read it; a new section goes here
  site_search.py    Ranks site_index.ENTRIES against a query (titles and summaries only)
  blog.py           Blog posts, settings and sign-in state in SQLite, outside the git tree
  blog_markdown.py  Small stdlib Markdown renderer; escapes raw HTML and unsafe links
  blog_auth.py      Admin sign-in: password check, lockout, sessions and CSRF
  blog_routes.py    Blueprint for /blog, its Atom feed and /blog/admin
  set_blog_password.py  Run on the VM to set or change the admin password
  bundled_posts/    Posts shipped in the repo, one <slug>.md each in the admin's export format
  seed_blog_posts.py  Publishes each bundled post once; the deploy job runs it
  compression.py    Gzips text responses; reference pages are stored already gzipped
  requirements.txt       Runtime deps
  requirements-dev.txt   Runtime + pytest, for local dev / CI
  pytest.ini         Configures pytest to discover *_tests.py (not the pytest default
                     test_*.py — this project intentionally uses the *_tests.py suffix)
  tests/
    conftest.py      Adds backend/ to sys.path so tests can `import app`, `import weather`, and
                     keeps every test away from Open-Meteo
    app_tests.py     Route-level tests (Flask test client)
    weather_tests.py Refresh limit, locking, failures and malformed answers, with requests
                     monkeypatched. No test touches the real network
    weather_cities_tests.py, weather_pages_tests.py  The city list and sun times; the map and city pages
    weather_samples.py  Made-up forecasts in Open-Meteo's shape, for tests only
    rendered_pages_tests.py Tests the page cache and that each /jj* page renders once
    jj_docs_tests.py Tests the jj registry, pin, pinned links, and every /jj page
    jj_dojo_docs_tests.py Same checks for /jj-dojo
    jj_vfs_docs_tests.py  Same checks for /jj-vfs-poc, plus jj-lib link pinning
    jj_cloud_docs_tests.py Same checks for /jj-commit-cloud-poc
    ml_models_docs_tests.py Same checks for /ml-models, plus the spec inventory, learning
                     path, page format, build-queue order, and that no ML package
                     becomes a server dependency
    leetcode_docs_tests.py Same checks for /leetcode, plus the PROBLEMS table, list sizes,
                     build-queue order and marks, and the page format
    cloudmesh_docs_tests.py Same checks for /cloudmesh, plus the evidence behind its highlights
    rml_docs_tests.py Same checks for /rml, plus module/example coverage and the
                     decoder page's sections

    blog_tests.py    Posts, admin sign-in, lockout, CSRF, feed and export
    blog_markdown_tests.py  Markdown output and escaping

    site_tests.py    Sitemap, robots, link previews, icons, search, 404, gzip, and the
                     evidence behind rml_docs.HIGHLIGHTS

specs/
  jj.md               The rayaq.ca/jj product & technical spec — the contract the
                      section is held to. Don't edit without the owner's say-so.
  jj-progress.md      Running status of that build: queue, pin, deviations, gaps.
  jj-dojo.md / jj-dojo-progress.md   The same pair for /jj-dojo.
  jj-vfs-poc.md / jj-vfs-poc-progress.md   The same pair for /jj-vfs-poc.
  jj-commit-cloud-poc.md / jj-commit-cloud-poc-progress.md   The same pair for
                      /jj-commit-cloud-poc.
  ml-models.md / ml-models-progress.md   The same pair for /ml-models.
  leetcode.md / leetcode-progress.md   The same pair for /leetcode.
  rml.md / rml-progress.md   The same pair for /rml.
  cloudmesh.md / cloudmesh-progress.md   The same pair for /cloudmesh.

frontend/
  templates/         _meta.html (canonical link and link-preview tags, plus _icons.html) and _search.html
                     (search box) are included by every page; search.html, 404.html,
                     sitemap.xml and robots.txt are site-wide.
                     Jinja2 templates. One per route: home.html, weather.html
                     (with weather_city.html), resume.html; _resume.html holds the resume sections that
                     resume.html includes; jj/ holds the /jj layout
                     (base.html), index.html, and one fragment per /jj/<slug> page;
                     jj_dojo/, jj_vfs/ and jj_cloud/ are the same for /jj-dojo,
                     /jj-vfs-poc and /jj-commit-cloud-poc; ml_models/, leetcode/,
                     rml/ and cloudmesh/ are the same for /ml-models, /leetcode, /rml
                     and /cloudmesh
                     _topbar.html, _footer.html and _sections.html (icon list of sections)
                     are shared by every page; blog/ holds the blog and its admin pages
  static/            style.css (tokens and everything shared), then one file per surface:
                     home.css, resume.css, blog.css, weather.css, jj.css (layout, tables, code and
                     diagrams for all reference sections), jj_dojo.css, jj_vfs.css,
                     jj_cloud.css, ml_models.css, leetcode.css, rml.css,
                     cloudmesh.css.
                     Scripts are all optional enhancement: site.js (navigation and on-page contents),
                     search.js, home.js, resume.js, blog_admin.js, ml_models.js and
                     weather.js. weather-map.svg is the world map's land. fonts/ (Onest and JetBrains Mono, with
                     their licence), icons/ (one hand-drawn SVG per section and
                     per GitHub project on the homepage), avatar.webp,
                     chalk-icon.svg/png, chalk-touch-icon.png and og.png (regenerate with
                     `node tools/site/render_images.js [file ...]`)

deploy/
  Caddyfile           Reverse proxy config — proxies rayaq.ca/www.rayaq.ca to
                      localhost:8000, auto-provisions HTTPS via Let's Encrypt
  rayaq-website.service   systemd unit that runs gunicorn from backend/venv

.github/workflows/ci-cd.yml   GitHub Actions: test job (every push/PR) + deploy job
                               (push to main only, after tests pass)
.github/CODEOWNERS            Makes the owner the required reviewer for every path

tools/weather/build_world_map.py  Rebuilds weather-map.svg from Natural Earth files
tools/install_jj.sh  Installs jj and sets up the clone (see "Commit and push preferences")

vmrun.sh            Convenience wrapper: `./vmrun.sh '<command>'` runs a single command
                    on the production VM over SSH. Use this instead of writing raw
                    `gcloud compute ssh` invocations — keeps commands short and auditable.
```

### Routes

| Route | Purpose |
|---|---|
| `/` | Homepage — avatar, name, one line and icon links (Resume first), then a carousel of the ten latest blog posts, then "Projects", then "Useful references" |
| `/weather` | World map and list of the weather now in 100 cities; `?q=` searches the list without JavaScript |
| `/weather/<slug>` | One city in `weather_cities.CITIES`: now, the next hours, the week and the sun; 404 otherwise |
| `/resume` | Resume page, linked from the top of the homepage |
| `/jj` | jj architecture reference: overview, big diagram, index of deep-dive pages |
| `/jj/<slug>` | One deep-dive page per topic in `jj_docs.PAGES` that is marked ready; 404 otherwise |
| `/jj-dojo` | jj-dojo (VS Code extension) architecture reference: overview and page index |
| `/jj-dojo/<slug>` | One deep-dive page per topic in `jj_dojo_docs.PAGES` that is marked ready; 404 otherwise |
| `/jj-vfs-poc` | jj-vfs-poc (FUSE file system) architecture reference: overview and page index |
| `/jj-vfs-poc/<slug>` | One deep-dive page per topic in `jj_vfs_docs.PAGES` that is marked ready; 404 otherwise |
| `/jj-commit-cloud-poc` | jj-commit-cloud-poc (gRPC commit cloud) architecture reference: overview and page index |
| `/jj-commit-cloud-poc/<slug>` | One deep-dive page per topic in `jj_cloud_docs.PAGES` that is marked ready; 404 otherwise |
| `/ml-models` | Machine learning reference (math to systems, beginner to expert): learning path, area map, vocabulary, pages by area |
| `/ml-models/<slug>` | One deep-dive page per topic in `ml_models_docs.PAGES` that is marked ready; 404 otherwise |
| `/leetcode` | LeetCode interview patterns reference: list coverage, learning path, pages by NeetCode roadmap topic |
| `/leetcode/<slug>` | One pattern page per topic in `leetcode_docs.PAGES` that is marked ready; 404 otherwise |
| `/rml` | rml (the owner's C++ ML library) architecture reference: goals, module-layering diagram, module map, pages by group |
| `/rml/<slug>` | One deep-dive page per topic in `rml_docs.PAGES` that is marked ready; 404 otherwise |
| `/cloudmesh` | CloudMesh (the owner's capstone) reference: GitHub link, results, system diagram, page index |
| `/cloudmesh/<slug>` | One deep-dive page per topic in `cloudmesh_docs.PAGES` that is marked ready, DistributedML among them; 404 otherwise |
| `/blog`, `/blog/<slug>`, `/blog/feed.xml` | Published posts, one post, and the Atom feed; drafts are 404 |
| `/blog/admin…` | Write, preview, publish, delete and export posts; 404 until a password is set |
| `/search`, `/search.json` | Search over page titles and summaries (HTML page, and JSON for the search box) |
| `/sitemap.xml`, `/robots.txt` | Generated from `site_index.ENTRIES` |
| `/health` | Returns `{"status": "ok"}`, 200. Used to verify a deploy actually succeeded. |

## Local development

```bash
cd backend
python3 -m venv venv
./venv/bin/pip install -r requirements-dev.txt
./venv/bin/python3 app.py          # serves on http://127.0.0.1:8000
```

Kill anything already bound to port 8000 before starting: `lsof -ti:8000 | xargs -r kill -9`.

## Testing

```bash
cd backend
./venv/bin/pytest -v
```

- Test files are named `*_tests.py` (not `test_*.py`) — this is configured in `pytest.ini`, don't "fix" it to match pytest's default.
- Never let a test hit the real network. `tests/conftest.py` blocks `weather.py`'s requests in every test; follow that pattern for any new external calls.
- Write a test for every new route and every new piece of logic in `weather.py`/`resume_data.py`-adjacent code before considering a feature done. This project treats the test suite as the regression safety net for a site with no manual QA process.

## CI/CD

Single workflow: `.github/workflows/ci-cd.yml`.

- **`test` job** — runs on every push and PR to `main`. Installs `requirements-dev.txt`, runs `pytest -v` from `backend/`.
- **`deploy` job** — runs only on `push` to `main`, and only `needs: test` (won't run if tests fail). SSHs into the VM using the `VM_HOST`/`VM_USER`/`VM_SSH_KEY` repo secrets, then: `git pull`, reinstall `backend/requirements.txt`, `sudo systemctl restart rayaq-website`, then poll `/health` and fail the job if the site doesn't answer, then publish any new bundled post.

**In practice: pushing to `main` *is* the release process.** No manual deploy steps needed for a normal change.

### Branch protection

`main` requires a PR + 1 approval + passing `test` check — for everyone except the repo admin (owner), who can still push directly (`enforce_admins: false`). This is intentional: it protects against accidental force-pushes/bad merges from any future collaborator while keeping the owner's fast workflow.

### Deploy credentials

CI deploys using a **dedicated SSH keypair** (not the owner's personal key), scoped only to this purpose:
- Private key lives only in the `VM_SSH_KEY` GitHub Actions secret.
- Public key is appended to `~/.ssh/authorized_keys` on the VM for user `rayaq`.
- To revoke CI's deploy access without touching the owner's own SSH access: remove that line from `authorized_keys` on the VM and delete the `VM_SSH_KEY` secret.

## Production infrastructure

- **Host**: GCP `e2-micro` VM, project `rayaq-website`, zone `us-central1-a`, instance name `rayaq-server`, static IP reserved (not ephemeral).
- **App**: gunicorn running `app:app`, bound to `127.0.0.1:8000`, managed by systemd (`rayaq-website.service`) — auto-restarts on crash/reboot.
- **Reverse proxy**: Caddy, auto-HTTPS via Let's Encrypt, config at `/etc/caddy/Caddyfile` (mirrored in `deploy/Caddyfile` in this repo — if you edit the Caddyfile, copy it into place on the VM and `sudo systemctl restart caddy`, same pattern as the systemd unit).
- **DNS**: `rayaq.ca` and `www.rayaq.ca` A records point at the VM's static IP, managed at GoDaddy (outside this repo).

### Manual VM access (only needed for infra changes CI/CD doesn't cover, e.g. installing a new system package)

```bash
./vmrun.sh 'whatever single command you need'
```

Each call is one command over SSH — deliberately kept to single, auditable commands rather than chained scripts, so changes to the production VM stay reviewable.

## Feature-specific notes

- **Every page** includes `_meta.html` with a title and description. Section pages go through
  `reference_page` in `app.py`, which caches the gzipped HTML.
- **rml highlights**: `rml_docs.HIGHLIGHTS` holds the headline numbers shown on `/rml`; the homepage
  shows only the first. Each names the page and the text that proves it, and a test checks that the text is
  still there, so when a benchmark changes, update the page and the highlight together.

- **Cost optimization**: a weekly Routine looks for measurable savings in the application code (not server config) and logs each run in `docs/COST_OPTIMIZATION.md`.
- **Blog** (`blog*.py` + `templates/blog/` + `blog.css`): the owner writes posts at `/blog/admin`.
  - Posts live in `~/.rayaq-website/blog.db` on the VM (or `BLOG_DATA_DIR`), never in the git
    tree, so deploys don't touch them. Nothing backs them up automatically; the admin page can
    download every post as a zip.
  - Set the password by running `set_blog_password.py` on the VM as the `rayaq` user. Only its
    hash is stored. Never commit a password or put one in a command line.
  - Each post has an `authors` list: the first is the author, the rest are co-authors.
  - A file in `backend/bundled_posts/` is published once, on the deploy that first ships it. After
    that the post lives in the database: change or delete it in the admin, not in the file.
  - No public page links to the admin. Previewing never saves. Images are by URL only.
  - `tests/conftest.py` gives every test its own empty data folder.
- **Weather** (`weather.py`, `weather_view.py`, `weather_cities.py`, `weather_sun.py` + `weather.html`,
  `weather_city.html`, `weather.css`, `weather.js`): a map of 100 cities and one page each.
  - The server is small and Open-Meteo's free plan is limited, so one request covers all 100 cities, at
    most once every 30 minutes and only when someone visits. Never fetch per visitor, per hover or on a timer.
  - A view never waits for Open-Meteo. It renders the last saved answer and starts a refresh in a thread
    when one is due. Failures keep the old answer, show its age and wait 30 minutes, then 1 hour, then 2.
  - The answer is saved in `weather.json` beside the blog database (or in `BLOG_DATA_DIR`), and a lock on
    `weather.lock` keeps it to one refresh across threads and processes.
  - Open-Meteo counts up to ten variables and 14 days as one call per city. The request uses exactly ten,
    so a refresh is 100 calls and the most in a day is 4,800 of the 10,000 allowed. Adding a variable costs
    more. The free plan is for non-commercial sites and needs its credit and links on both pages.
  - Sunrise, sunset and the night shading are worked out in `weather_sun.py`, not requested.
  - Keep exactly 100 cities. The land is Natural Earth (public domain), built once with
    `tools/weather/build_world_map.py`. City positions use the same projection, `weather_cities.project`.
- **Design system** (read `docs/DESIGN.md` before changing how anything looks, and keep it current): the site looks like a monorepo open in code search (`//section` labels, a
  search omnibox), with chalkboard green as the accent moment.
  - Colors, radii and fonts are tokens on `:root` in `style.css`, redefined once for dark mode.
    Use tokens, never raw colors, so both themes work. Keep `--site-*` colors as 6-digit hex:
    the contrast tests parse them.
  - Each reference section sets `data-hue="green|amber|red|blue"` on `<body>`, which drives
    `--hue*`. The `--jj-*` tokens the page fragments use are aliases of the site tokens.
  - A new section needs an entry in `site_index.py`, an icon at `static/icons/<path>.svg`
    (use it through `<img>`), a `base.html` like the existing ones and a tile in `home.html`.
  - Put wide tables in `.jj-table-wrap`, and check 390px for sideways scrolling.
- **Homepage** (`home.html` + `home.css` + `home.js`): the owner wants it minimal: who this is on
  the first screen, icon tiles with a few words each, no paragraphs or stat grids. The chalkboard
  avatar sets the theme. Name, role, location and links come from `resume_data.py`;
  the resume is linked, not inlined. The order is the owner's: blog, Projects, Useful references.
  - Blog is a sideways-scrolling carousel: 2.5 cards wide on a laptop, ten posts at most, ending in an
    arrow to `/blog`. It always shows, with one short line when `posts` is empty.
  - Projects is only CloudMesh (the owner's capstone, with DistributedML as part of its story), then rml.
    The CloudMesh panel opens `/cloudmesh` and keeps a direct GitHub link; it gets no reference tile.
  - Useful references holds the reference sections, in the same carousel. When one ships, add its tile there and its path
    to `PROJECT_LINKS` in `tests/app_tests.py`.
  - The chalk under the links draws on a canvas over the hero (`home.js`). It is hidden until the
    script runs, nothing is saved, and its colors are `--chalk-a/b/c` in `home.css`.
  - The race in the rml panel (`rml/_race.html`, `play.js`) takes its distances from
    `rml_docs.HIGHLIGHTS[0]`, so it always matches the published benchmark.
  - The phone number stays off.
- **Resume** (`resume_data.py` + `_resume_map.html` + `_resume.html`, included by `resume.html`): all content lives in `resume_data.py` as plain data — edit that file, not the templates, to change resume content. The page is a chalk road of stops (`_resume_map.html`); opening one shows a copy of its story from the full version (`_resume.html`), which is also the no-JavaScript and print version. Each entry's `map` holds its slug and short facts and `used` its skills; both may only repeat what the entry already says. A new entry needs an icon at `static/icons/resume/<slug>.svg`, and a new job also needs a place in `stops` and on both roads. Bullets that need an inline link are pre-authored as HTML strings and rendered with Jinja's `| safe` filter — this is safe because the content is fully author-controlled, not user input; don't apply `| safe` to anything that isn't.
- **jj** (`jj_docs.py` + `templates/jj/` + `jj.css`): a static, source-linked reference to
  Jujutsu's internals at `/jj`. Read `specs/jj.md` before changing anything here, and
  `specs/jj-progress.md` for where the build stands.
  - Pages are static: no runtime network calls, no JS libraries. Diagrams are
    hand-authored inline SVG.
  - Everything describes exactly one upstream commit, `jj_docs.UPSTREAM`. Every source link
    goes through `jj_docs.source_url` so it is pinned to that commit; never link `blob/main`.
  - The registry is `TOPICS` (architecture pages) plus one page per entry in `COMMANDS`,
    which is generated from upstream's clap definitions (names, categories, tiers, and each
    command's own help summary). Command pages live at `/jj/<command>` with spaces turned
    into dashes (`/jj/git-fetch`); `COMMAND_PAGE_OVERRIDES` marks them ready.
  - Page templates are fragments rendered into `jj/base.html`; the on-page table of
    contents is built from their `<h2 id>`/`<h3 id>` headings. A page is routable only
    once its registry entry has `"ready": True`.
  - A Routine ("rayaq.ca/jj — architecture reference agent") runs daily: it builds the
    next queued page, and once the build is done, diffs upstream against the pin and
    updates affected pages. It pushes straight to `main` and keeps
    `specs/jj-progress.md` current, so keep that file accurate if you edit by hand.
- **jj-dojo** (`jj_dojo_docs.py` + `templates/jj_dojo/` + `jj_dojo.css`): a static,
  source-linked reference to Jujutsu Dojo, the VS Code extension for jj, at `/jj-dojo`. Read
  `specs/jj-dojo.md` before changing anything here, and `specs/jj-dojo-progress.md` for where
  the build stands. Same rules as `/jj`: static pages, every link pinned to
  `jj_dojo_docs.UPSTREAM` through `jj_dojo_docs.source_url`, inline SVG diagrams. Anything
  upstream only describes in `docs/intro.md` is marked *planned*, never shown as implemented.
  The section reuses `jj.css` for its layout but never edits `/jj` files. A daily Routine
  ("rayaq.ca/jj-dojo — architecture reference agent") builds and maintains it.
- **jj-vfs-poc** (`jj_vfs_docs.py` + `templates/jj_vfs/` + `jj_vfs.css`): the same kind of
  reference for jj-vfs-poc (crate `jjfsd`), a read-only FUSE file system over a jj repository,
  at `/jj-vfs-poc`. Read `specs/jj-vfs-poc.md` first and `specs/jj-vfs-poc-progress.md` for
  status. Links into the crate go through `jj_vfs_docs.source_url` (pinned commit); links into
  jj-lib go through `jj_vfs_docs.jj_lib_url`, pinned to the `v<jj_lib_version>` tag from the
  crate's `Cargo.toml`, which can differ from the jj version `/jj` describes. `FUSE_OPS` lists
  the `Filesystem` methods `src/fuse.rs` implements. A daily Routine
  ("rayaq.ca/jj-vfs-poc — architecture reference agent") builds and maintains it.
- **jj-commit-cloud-poc** (`jj_cloud_docs.py` + `templates/jj_cloud/` + `jj_cloud.css`): the
  same kind of reference for jj-commit-cloud-poc, a gRPC server storing a jj repository plus
  client store implementations and a custom `jj` binary, at `/jj-commit-cloud-poc`. Read
  `specs/jj-commit-cloud-poc.md` first and `specs/jj-commit-cloud-poc-progress.md` for status.
  Links go through `jj_cloud_docs.source_url` (pinned commit) and `jj_cloud_docs.jj_lib_url`
  (the `v<jj_lib_version>` tag). `PROTO_ITEMS` lists every service, RPC and message in
  `common/proto/*.proto`. A daily Routine ("rayaq.ca/jj-commit-cloud-poc — architecture
  reference agent") builds and maintains it.
- **ml-models** (`ml_models_docs.py` + `templates/ml_models/` + `ml_models.css`/`ml_models.js`):
  a static reference for learning or refreshing anything in machine learning, at `/ml-models`:
  12 areas (math foundations through classical ML, neural networks, architectures, generative
  models, language models, retrieval, training systems, inference and specialized learning),
  100 registered pages with levels and prerequisites, and a seven-step learning path. Read
  `specs/ml-models.md` first and `specs/ml-models-progress.md` for status and the build queue.
  Every page follows the spec's §6 format (problem, intuition, mechanics, worked example,
  implementation, tradeoffs, connections, references). Every code link goes through
  `ml_models_docs.pinned_url` (or its `source_url`/`sklearn_url`/`xgboost_url` shorthands),
  pinned to the commit of one stable release per library in `ml_models_docs.PINS`; ideas no
  library implements cite their papers. Diagrams are inline SVG; `ml_models.js`
  is optional progressive enhancement and every page reads fully without it. Torch-computed
  figures come from offline scripts in `tools/ml_models/` with output committed under
  `frontend/static/ml_models/` — never add `torch` (or scikit-learn, XGBoost or any other ML
  package) to the requirements files or run it in CI or at request time. A Routine
  ("rayaq.ca/ml-models — architecture reference agent", every 5 hours, fresh session per run)
  builds the next queued page and maintains the pins, then becomes a weekly audit (new
  releases, new open-weight models, deeper foundations) once the queue is empty (spec §8.1); before pushing it runs
  `tools/ml_models/check_mobile.js` for the 390px overflow check.
- **leetcode** (`leetcode_docs.py` + `templates/leetcode/` + `leetcode.css`): a static
  reference to every algorithmic pattern behind coding interviews, at `/leetcode`: 20 areas in
  NeetCode roadmap order (plus Foundations first and Beyond the interview last), 58 registered
  pattern pages with levels and prerequisites, and a seven-step learning path. Read
  `specs/leetcode.md` first and `specs/leetcode-progress.md` for status and the build queue.
  Coverage is measured against Blind 75, Grind 169, NeetCode 150 and NeetCode 250: `PROBLEMS` gives every
  problem on those lists exactly one home page, and the tests require each list to be either
  empty (before the research run) or exactly its size. Pages teach patterns, never problems:
  link to `leetcode.com/problems/<slug>/` and never copy LeetCode statements or NeetCode
  explanations or code (spec §3.2). Worked-example values come from stdlib helpers in
  `leetcode_docs.py`; never add a package for this section. A Routine
  ("rayaq.ca/leetcode — pattern reference agent", every 5 hours, fresh session per run, weekly audits once complete)
  researches the lists, then builds three queued pages per run; before pushing it runs
  `tools/leetcode/check_mobile.js` for the 390px overflow check.
- **rml** (`rml_docs.py` + `templates/rml/` + `rml.css`): a static, source-linked reference to
  rayaq-siddiqui/rml, the owner's C++20/Bazel machine learning library and LLM runtime, at
  `/rml`. Read `specs/rml.md` first and `specs/rml-progress.md` for status and the build queue.
  Every link goes through `rml_docs.source_url` or `rml_docs.tree_url`, pinned to
  `rml_docs.UPSTREAM`; links to `/ml-models` go through `rml_docs.ml_models_link`, which only
  links ready pages. Since spec v2 the section leads with the **Inference stack** group
  (exporters, the rml-graph IR, the executor, lowering and benchmarks against PyTorch, JAX and
  TensorFlow). Anything only rml's `docs/` describe (`backend`, `profile`, Metal, `smmla`) is
  marked *planned*; the StableHLO route, the fusion layer, the fast-CPU kernels and the x86 quantized kernels have landed. The section reuses `jj.css` and never edits other
  sections' files. A daily Routine ("rayaq.ca/rml — architecture reference agent", 12:44 UTC)
  clones rml, follows upstream changes, builds queued pages and moves the pin; before pushing it runs
  `tools/rml/check_mobile.js` for the 390px overflow check.
- **cloudmesh** (`cloudmesh_docs.py` + `templates/cloudmesh/` + `cloudmesh.css`): a small,
  source-linked reference to CloudMesh, the owner's capstone, at `/cloudmesh`. Read
  `specs/cloudmesh.md` first and `specs/cloudmesh-progress.md` for status. Links go through
  `cloudmesh_docs.source_url` or `tree_url`, pinned per repository in `UPSTREAMS`. Where the
  poster or report and the code disagree, the page says so. DistributedML stays one page here,
  never its own section. No Routine maintains it.
- Phone number is intentionally omitted from the public resume and homepage (privacy choice, since the repo is public). Don't add it back without checking with the site owner first.

## Conventions

- No code comments unless explaining a non-obvious "why" (matches the general house style this project was built under) — identifiers and structure should be self-explanatory otherwise.
- Keep `backend/` free of anything that touches the terminal/HTML rendering beyond Flask's own templating — business logic (like `weather.py`) should stay easily unit-testable without spinning up the Flask app.
- When adding a new page: add the route in `app.py`, the template in `frontend/templates/`, any new static assets in `frontend/static/`, and a test in `backend/tests/app_tests.py` — all four, every time.

## Commit and push preferences

- Keep commits small and focused on a single feature or coherent change.
- Use this commit message format: a relevant one-word label (for example,
  `docs`, `fix`, or `weather`), a colon and short description, a blank line,
  then a longer description explaining the change. Choose a label that relates
  to the short or long description; do not use the literal word `title`.

  ```text
  docs: short desc

  long desc...
  ```

- Push changes directly to `main` for this project. A pull request is not required
  for the owner's workflow. Successful pushes deploy through the existing CI/CD
  pipeline.

- **Use jj, not git.** GitHub, CI and the VM still speak Git, so the clone holds both. Start every
  session with `tools/install_jj.sh`: it installs jj if it's missing, sets this clone up, fetches
  the full history and sets the owner's identity. Use plain `git` only if jj can't be installed.

  ```bash
  jj git fetch && jj new main@origin          # start from the latest main, before any change
  jj st; jj diff                              # new files are tracked automatically, no staging
  jj commit -m "docs: short desc ..."         # add paths to commit only those files
  jj git fetch && jj rebase -o main@origin    # other agents push all day, so catch up
  jj log -r 'main@origin..@-'                 # check exactly what will be published
  jj bookmark set main -r @-                  # publish: your work is the parent of @
  jj git push --bookmark main
  ```

  - Fold a fix into the last unpushed commit with `jj squash`. Undo any mistake with `jj undo`.
  - If a push is rejected, fetch, rebase and push again. Never rewrite pushed commits or
    pass `--ignore-immutable`. A rebase can leave conflicts: look for them in `jj st` and
    resolve them before pushing.
  - jj leaves Git on a detached `HEAD`. That is normal; don't check out a branch to "fix" it.
  - If `main` looks diverged, the clone is probably shallow. Run `tools/install_jj.sh` again
    and look once more before changing anything.
  - Some scheduled task prompts and specs were written before the December 2026 redesign. Where one
    gives git commands, a `Co-Authored-By` line for the owner or a file that no longer exists,
    follow this file, `docs/DESIGN.md` and the current code instead.

- The owner is the author of every commit, and agents are only co-authors. Author and commit as
  `Rayaq Siddiqui <rayaq05@hotmail.com>`, never as the agent's own identity. Before pushing, check
  `jj log -r @- -T 'author ++ "\n" ++ description'`.

- Every commit you create and push must include a `Co-Authored-By` trailer naming
  the model that contributed to it, not just the tool name (Claude Code or Codex).
  Use the actual model name and version available in the session and the
  provider's attribution email. For example:

  ```text
  Co-Authored-By: GPT-6 <noreply@openai.com>
  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

  Include only models that contributed to the commit; the lines above are
  alternatives, not a list to copy wholesale. Preserve any existing human or
  model co-author trailers. Check the trailers before pushing.
