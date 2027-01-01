# AGENTS.md

Shared guidance for Claude Code, Codex and other coding agents working in this repository.

## What this is

`rayaq.ca`, a personal website. Flask backend, server-rendered HTML, no JavaScript framework and no build
step. It runs on one GCP VM behind Caddy. **Pushing to `main` is the release**: GitHub Actions tests it and
deploys it.

Read the guide that fits the change first, and keep it current:

- `docs/DESIGN.md`: how the site looks and behaves, and the owner's decisions about it
- `docs/DECISIONS.md`: why it is built, released and secured this way, and how to rename a section
- `docs/REFERENCE_SECTIONS.md`: how the eight reference sections work
- `specs/<section>.md` and `specs/<section>-progress.md`: what one section must do, and where it stands

## Architecture

```
backend/              Flask app, all server-side logic
  app.py              Routes only. Keep business logic out of here.
  site_index.py       Every public page's path, title and summary; the sitemap, search and 404 read it
  site_search.py      Ranks those entries against a query
  structured_data.py  Schema.org data for search engines. See "Being found" in docs/DESIGN.md
  resume_data.py      All resume content, as plain data. Edit this, not the templates
  weather*.py         weather.py fetches and saves the forecast, weather_cities.py holds the 100 cities and
                      the map projection, weather_sun.py the sun times, weather_view.py what templates show
  blog*.py            blog.py stores posts in SQLite; also Markdown, sign-in and the /blog routes
  visits.py           Counts page views per day in visits.db, beside the blog's. Never store who the reader is
  blog_backup.py, set_blog_password.py, seed_blog_posts.py, bundled_posts/   See "Blog" below
  reference_docs.py   Shared by every reference section; <section>_docs.py holds each one's data
  family_clock.py     Serves /family-clock-app/ from frontend/family-clock-app/. See "Family clock" below
  static_assets.py, rendered_pages.py, compression.py   ?v=<mtime> URLs, page cache, gzip
  security_headers.py Sent on every response. Its policy blocks inline and third-party scripts
  tests/              *_tests.py; conftest.py blocks the network and gives each test an empty blog
frontend/templates/   One template per route. _meta, _topbar, _footer and _search are on every page;
                      _reference.html is the layout of the reference sections, one folder each
frontend/static/      style.css (tokens and shared styles), then one CSS file per surface, small optional
                      scripts, fonts/ with their licences, and icons/
deploy/               Caddyfile and systemd unit, mirrored from the VM
docs/, specs/         See above
tools/                install_jj.sh, backup_blog.sh, check_uptime.sh, check_mobile.js (every page, 320-1920px),
                      weather/ (rebuilds the map's land), ml_models/ (offline figures), site/ (renders the icon
                      PNGs and link previews)
vmrun.sh              ./vmrun.sh '<command>' runs one command on the production VM
```

Routes that aren't obvious from `site_index.py`: `/blog/feed.xml`, `/blog/admin…` (404 until a password is
set), `/search.json`, `/sitemap.xml`, `/robots.txt` and `/health`, which the deploy polls.

## Local development and testing

```bash
cd backend
python3 -m venv venv
./venv/bin/pip install -r requirements-dev.txt
./venv/bin/python3 app.py          # http://127.0.0.1:8000
./venv/bin/pytest -v
```

- Test files are named `*_tests.py`, set in `pytest.ini`. Don't "fix" it to pytest's default.
- No test may reach the real network.
- Test every new route and every new piece of logic. The suite is the safety net: there is no manual QA.
- After a visual change, run `BASE_URL=http://127.0.0.1:8000 node tools/check_mobile.js /path…` and look at
  the page at 1280px and 390px in both themes.

## Conventions

- No code comments unless they explain a non-obvious "why".
- Keep logic testable without starting Flask.
- A new page needs a route, a template, a `site_index.py` entry and a test.
- `| safe` is only for content written in this repo, such as `resume_data.py`, never for user input.
- The phone number stays off the public site. Ask the owner before adding it back.

## Feature notes

**Homepage.** Minimal and icon-led: a few words, no paragraphs or stat grids. The order is the owner's: who
this is, Blog (always shown), Projects (CloudMesh, then rml, then small cards for weather and the family
clock), Useful references. Details are in `docs/DESIGN.md`.

**Resume.** The page is a road of stops (`_resume_map.html`); the full version (`_resume.html`) is also the
print and no-JavaScript version. An entry's `map` and `used` may only repeat what the entry already says. A
new entry needs an icon in `static/icons/resume/`; a new job also needs a place in `stops` and on both roads.

**Weather.** The server is small and Open-Meteo's free plan is limited:

- One request covers all 100 cities, at most every 30 minutes and only after a visit. Never fetch per
  visitor, per hover or on a timer, and never make a view wait for it.
- The request asks for exactly ten variables, which Open-Meteo counts as one call per city. Adding one costs more.
- Failures keep the last answer, show its age and wait longer each time. A lock keeps it to one refresh at once.
- Keep exactly 100 cities, and the credit and links on both pages: the plan requires them and is for
  non-commercial sites. City positions use the map's projection, `weather_cities.project`.

**Blog.** The owner writes at `/blog/admin`. No public page links there.

- Posts live in `~/.rayaq-website/blog.db` on the VM (or `BLOG_DATA_DIR`), outside the git tree.
  `blog-backup.yml` saves them encrypted on the `blog-backups` branch each day. `docs/DECISIONS.md` has the restore.
- The password is set by running `set_blog_password.py` on the VM as `rayaq`. Only its hash is stored. Never
  commit a password or put one in a command line.
- A file in `bundled_posts/` is published by the first deploy that ships it. Later changes to the file
  reach the live post only until the owner first saves it in the admin; after that, edit it there.
- `authors` lists the author first, then the co-authors.

**Family clock.** `/family-clock-app/` installs Still, a clock for the owner's old iPad (iOS 9).

- Its files are an exact copy of `public/` in the `ipad-clock-app` repo. Change them there, run its
  tests, then copy the folder here. Don't edit them here or apply this site's design to them.
- Never remove or rename the address: iOS deletes the saved app when its manifest is "not found".
- `weather.json` in that folder's address is made by `family_clock.py` from the saved Cambridge forecast, for the
  clock's corner. The clock asks every 30 minutes while it is on, which keeps the forecast fresh all day.
- Only the homepage links to it. It has no `site_index.py` entry on purpose, so it isn't in the sitemap or search.

**Reference sections.** Shared rules are in `docs/REFERENCE_SECTIONS.md`. Every section is static, links to
pinned upstream code and is maintained by its own scheduled agent, except CloudMesh.

| Section | Data and templates | What to know |
|---|---|---|
| `/rml` | `rml_docs.py`, `rml/` | `HIGHLIGHTS` holds the headline numbers, each with the page text that proves it; change both together. rml is being rebuilt until about June 2027: see `specs/rml.md` §9. Mark anything only upstream's docs describe as *planned* |
| `/cloudmesh` | `cloudmesh_docs.py`, `cloudmesh/` | No spec or agent. Pins three repositories. Where the poster or report and the code disagree, say so. DistributedML stays one page here |
| `/ml-models` | `ml_models_docs.py`, `ml_models/` | Never add an ML package to the requirements, CI or a request. Figures that need one come from `tools/ml_models/`, with the output committed |
| `/leetcode` | `leetcode_docs.py`, `leetcode/` | Teach patterns, not problems: link to LeetCode, and never copy its statements or NeetCode's explanations or code. `PROBLEMS` gives each problem one home page |
| `/jj` | `jj_docs.py`, `jj/` | `COMMANDS` is generated from upstream by `specs/jj-tools/gen_commands.py`. `jj.css` is the layout of every section |
| `/jj-dojo` | `jj_dojo_docs.py`, `jj_dojo/` | Mark what upstream only describes in `docs/intro.md` as *planned* |
| `/jj-vfs` | `jj_vfs_docs.py`, `jj_vfs/` | jj-lib links are pinned to the crate's own jj-lib version, which can differ from `/jj` |
| `/jj-server` | `jj_server_docs.py`, `jj_server/` | The same jj-lib rule. Its schemas are generated by `specs/jj-server-tools/gen_schemas.py` |

The specs were written for `/<section>` paths, so `/jj-vfs` is `specs/jj-vfs.md`, and so on. Don't
loosen a spec without the owner's say-so.

## CI/CD and production

`.github/workflows/ci-cd.yml` runs the tests and `check_mobile.js` on every push and pull request. On `main`, if
both pass, it connects to the VM, pulls, installs `requirements.txt`, restarts the service, waits for `/health`, then
publishes any new or changed bundled post.

- `main` needs a pull request, an approval and passing tests from everyone except the owner, who can push.
- CI deploys with its own SSH key (`VM_SSH_KEY`, `VM_HOST` and `VM_USER` secrets). To revoke it, remove its line
  from `authorized_keys` on the VM and delete the secret.
- The VM is a GCP `e2-micro`: project `rayaq-website`, zone `us-central1-a`, instance `rayaq-server`. gunicorn
  listens on `127.0.0.1:8000` under systemd (`rayaq-website.service`). Caddy provides HTTPS. DNS is at GoDaddy.
- `uptime.yml` checks the live `/health` about every 10 minutes. An outage opens an `outage` issue assigned to the
  owner, so GitHub emails them, and recovery closes it.
- Files in `deploy/` are not deployed automatically: after changing one, copy it to the VM and restart its service.
- Use `./vmrun.sh` for VM access, one auditable command at a time, and only for what CI can't do.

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
