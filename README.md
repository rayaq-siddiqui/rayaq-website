# rayaq.ca

Personal website, live at [rayaq.ca](https://rayaq.ca). Flask backend, server-rendered HTML, no JS framework. Deployed on a single GCP VM behind Caddy, with GitHub Actions handling tests and deploys.

## Pages

- `/`: homepage: a chalkboard avatar and links, a carousel of the latest blog posts, then projects (CloudMesh, rml) and useful references
- `/blog`: blog posts, with an Atom feed at `/blog/feed.xml`. Posts are written in a password-protected admin and stored on the server, not in this repo.
- `/rml`: a source-linked reference to [rml](https://github.com/rayaq-siddiqui/rml), a C++ machine learning library and LLM runtime, with deep-dive pages at `/rml/<page>`
- `/cloudmesh`: how [CloudMesh](https://github.com/DCP-CloudMesh/CloudMesh), a capstone that trains one model across several computers, works and what it measured, with deep-dive pages at `/cloudmesh/<page>`, one of them for [DistributedML](https://github.com/DCP-CloudMesh/DistributedML)
- `/weather`: a chalk world map of the weather now in 100 cities, with a page per city at `/weather/<city>` for the hours and week ahead
- `/jj`: a detailed, source-linked reference to the internal architecture of [Jujutsu (jj)](https://github.com/jj-vcs/jj), with an architecture diagram on the overview page
- `/jj/<page>`: deep-dive pages, either architecture topics (e.g. `/jj/operations`, `/jj/protobufs`) or individual commands (e.g. `/jj/fix`). Pages still being written return 404 and show as "In progress" on `/jj`.
- `/jj-dojo`: the same kind of reference for [Jujutsu Dojo](https://github.com/jj-vcs/jj-dojo), Google's VS Code extension for jj, starting with its commit graph layout (`/jj-dojo/graph-layout`)
- `/jj-vfs-poc`: the same for [jj-vfs-poc](https://github.com/jj-vcs/jj-vfs-poc), a read-only FUSE file system over a jj repository, starting with its namespace (`/jj-vfs-poc/namespace`)
- `/jj-commit-cloud-poc`: the same for [jj-commit-cloud-poc](https://github.com/jj-vcs/jj-commit-cloud-poc), a gRPC commit cloud for jj, starting with its protobuf schemas (`/jj-commit-cloud-poc/protobufs`)
- `/ml-models`: a reference for learning or refreshing anything in machine learning, from the math through classical models, neural networks, Transformers and language models to the systems that train and serve them. It has a seven-step learning path for beginners, 100 pages in 12 areas, each marked intro, core or advanced, and a tiered list of notable models. Every code link is pinned to one release of PyTorch, scikit-learn or XGBoost.
- `/ml-models/<page>`: deep-dive pages, starting with an interactive walk through the Transformer (`/ml-models/transformer`): a clickable architecture diagram, a live attention table and a parameter calculator.
- `/leetcode`: every algorithmic pattern behind coding interviews, one page per pattern, organized by the [NeetCode roadmap](https://neetcode.io/roadmap) and measured against Blind 75, Grind 169, NeetCode 150 and NeetCode 250. Each page covers the signals that point to the pattern, why it works, a traced example, a Python template and the list problems it unlocks. All 58 pages in 20 topics are written, and every problem on the four lists has a home page; a progress meter on `/leetcode` shows each list's coverage.
- `/leetcode/<page>`: pattern pages (e.g. `/leetcode/two-pointers`), each with its level, prerequisites and the list problems it is home to.
- `/resume`: the resume
- `/search`: search over page titles and summaries
- `/health`: health check endpoint

## Stack

- **Backend**: Flask (Python), served by gunicorn
- **Frontend**: Jinja2 templates, plain CSS and small vanilla JS files, with no JavaScript libraries. The weather map and chart are inline SVG; the diagrams in the `/jj*`, `/ml-models`, `/leetcode`, `/rml` and `/cloudmesh` sections are hand-written inline SVG. `/ml-models` adds a small vanilla JS file for its interactive figures; every page reads in full without it.
- **Infra**: GCP `e2-micro` VM, Caddy (reverse proxy and auto-HTTPS), systemd
- **CI/CD**: GitHub Actions. Tests run on every push and PR; pushes to `main` that pass deploy to the VM.

## Automation

Several scheduled Claude Code routines push straight to `main`, which deploys through the normal CI/CD path:

| Routine | Schedule | What it does |
|---|---|---|
| rayaq.ca/jj architecture reference agent | Daily | The `/jj` build is complete; keeps every page in sync with upstream jj, tracked in [`specs/jj-progress.md`](specs/jj-progress.md) |
| rayaq.ca/jj-dojo architecture reference agent | Weekly (Thursday) | The same maintenance for `/jj-dojo`, tracked in [`specs/jj-dojo-progress.md`](specs/jj-dojo-progress.md) |
| rayaq.ca/jj-vfs-poc architecture reference agent | Weekly (Monday) | The same for `/jj-vfs-poc`, tracked in [`specs/jj-vfs-poc-progress.md`](specs/jj-vfs-poc-progress.md) |
| rayaq.ca/jj-commit-cloud-poc architecture reference agent | Weekly (Wednesday) | The same for `/jj-commit-cloud-poc`, tracked in [`specs/jj-commit-cloud-poc-progress.md`](specs/jj-commit-cloud-poc-progress.md) |
| rayaq.ca/ml-models build run | Daily | Builds the next `/ml-models` page from the queue in [`specs/ml-models-progress.md`](specs/ml-models-progress.md), then keeps pages in step with new PyTorch, scikit-learn and XGBoost releases |
| rayaq.ca/leetcode pattern reference agent | Every 5 hours, weekly once complete | Researches the four problem lists, then builds three `/leetcode` pages per run from the queue in [`specs/leetcode-progress.md`](specs/leetcode-progress.md) until every list problem has a finished home page, then audits weekly |
| rayaq.ca/rml architecture reference agent | Daily | Keeps `/rml` in sync with upstream rml, tracked in [`specs/rml-progress.md`](specs/rml-progress.md) |
| Weekly server cost optimization | Weekly (Sunday) | Looks for measurable savings in the application code and logs each run in [`docs/COST_OPTIMIZATION.md`](docs/COST_OPTIMIZATION.md) |

## Repository layout

```
backend/     Flask app, business logic, and the test suite (backend/tests/)
frontend/    Jinja2 templates and static assets
deploy/      Caddyfile and systemd unit mirrored from the VM
specs/       Product and technical specs (jj.md, jj-dojo.md, jj-vfs-poc.md,
             jj-commit-cloud-poc.md, ml-models.md, leetcode.md, rml.md), each
             with a build-progress file
docs/        Design guide (DESIGN.md) and run logs (cost optimization)
```

## Design

The chalkboard theme, tokens, icon rules, page patterns and the decisions behind them are in [`docs/DESIGN.md`](docs/DESIGN.md). Read it before changing how anything looks.

## Getting started

```bash
cd backend
python3 -m venv venv
./venv/bin/pip install -r requirements-dev.txt
./venv/bin/python3 app.py          # http://127.0.0.1:8000
```

## Testing

```bash
cd backend
./venv/bin/pytest -v
```

Test files use the `*_tests.py` naming convention (configured in `pytest.ini`), and no test touches the network.

## Contributing

See [AGENTS.md](AGENTS.md) (which [CLAUDE.md](CLAUDE.md) points to) for architecture details, conventions, and the deploy process, and the matching spec in [`specs/`](specs/) before changing anything under `/jj`, `/jj-dojo`, `/jj-vfs-poc`, `/jj-commit-cloud-poc`, `/ml-models`, `/leetcode`, `/rml` or `/cloudmesh`.
