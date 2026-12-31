# rayaq.ca

A personal website, live at [rayaq.ca](https://rayaq.ca). Flask and server-rendered HTML, plain CSS and a few
small scripts, with no JavaScript libraries and no build step. It runs on one small GCP VM behind Caddy, and
GitHub Actions tests and deploys every push to `main`.

## Pages

| Path | What it is |
|---|---|
| `/` | A chalkboard homepage: who I am, the blog, projects and useful references |
| `/resume` | The resume, as a road of stops with a printable full version |
| `/blog` | Posts, with an Atom feed. They are written in a password-protected admin and stored on the server |
| `/weather` | A world map of the weather now in 100 cities, with a page for each |
| `/rml` | How [rml](https://github.com/rayaq-siddiqui/rml), a C++ machine learning library and LLM runtime, works |
| `/cloudmesh` | How [CloudMesh](https://github.com/DCP-CloudMesh/CloudMesh), a capstone that trains one model across several computers, works |
| `/ml-models` | Machine learning from the math to the systems that train and serve models |
| `/leetcode` | Every algorithmic pattern behind coding interviews, one page each |
| `/jj` | How [Jujutsu](https://github.com/jj-vcs/jj) works inside, with a page for each command |
| `/jj-dojo`, `/jj-vfs`, `/jj-server` | The same for its [VS Code extension](https://github.com/jj-vcs/jj-dojo), [file system](https://github.com/jj-vcs/jj-vfs-poc) and [server](https://github.com/jj-vcs/jj-server) |
| `/family-clock-app` | Still, a photo clock for an old iPad. Linked only from the homepage; it installs from here and then runs from the iPad |

## Layout

```
backend/     Flask app and its tests
frontend/    Templates and static files
deploy/      Caddyfile and systemd unit, mirrored from the VM
docs/        Design guide, decisions, reference section guide, cost log
specs/       What each reference section must do, and where it stands
tools/       Setup, checks and one-time generators
```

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

No test touches the network.

## Automation

Scheduled Claude Code agents keep the reference sections in step with their upstream projects and look for
savings in the application code each week. They push to `main`, and record their work in `specs/*-progress.md` and
[`docs/COST_OPTIMIZATION.md`](docs/COST_OPTIMIZATION.md).

## Contributing

Start with [AGENTS.md](AGENTS.md), then [`docs/DESIGN.md`](docs/DESIGN.md) for anything visual and
[`docs/REFERENCE_SECTIONS.md`](docs/REFERENCE_SECTIONS.md) for the reference sections.
