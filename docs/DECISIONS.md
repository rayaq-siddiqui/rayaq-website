# Decisions

Why the site is built the way it is, so nobody has to rediscover it or undo it by accident. How the site
looks is in [`DESIGN.md`](DESIGN.md), how the reference sections work is in
[`REFERENCE_SECTIONS.md`](REFERENCE_SECTIONS.md), and what was tried to save money is in
[`COST_OPTIMIZATION.md`](COST_OPTIMIZATION.md).

Add an entry when a choice would surprise the next person. Change the entry in the same commit as the
code, and delete it when it stops being true. Don't log ordinary changes here: `jj log` does that.

## How it is built

- **Flask, templates and plain CSS, with no build step.** What is in the repo is what runs, so an agent or
  a person can change a page with no toolchain. Scripts are small and optional: every page works without them.
- **Page lists have one source.** `site_index.py` feeds the sitemap, search, the 404 page and the visit
  counter. A page missing from it can't be found and isn't counted.
- **Shared layout, separate content.** The reference sections share one layout and one set of tests, so a
  fix reaches all of them. Each section's facts stay in its own files, so several agents can work at once.
- **Facts are pinned.** Reference pages describe one upstream commit and link to it. A page may be behind
  upstream, but it is never wrong about the commit it names. Move the pin and the text together.
- **Generated data is committed, with its generator.** Nothing is generated during a deploy or a request.
  Rerun the generator instead of editing its output: `specs/jj-tools/`, `specs/jj-server-tools/`,
  `tools/ml_models/`, `tools/weather/` and `tools/site/`.

## How it is released

- **A push to `main` is the release.** The tests and the layout check on every page must both pass before
  the deploy runs. There is no staging site, so those two checks are the review.
- **The layout check runs on every push**, not only after design changes, because a long word in a reference
  page can widen a phone screen as easily as a stylesheet can.
- **The deploy proves itself** by waiting for `/health`. The uptime check is separate, because it watches the
  hours between deploys. It retries for longer than a deploy's restart takes, so a deploy never raises an alert.
- **An outage is a GitHub issue**, because that costs nothing and needs no new account or secret. GitHub can
  start the check late, so it finds outages in minutes, not seconds.
- **Files in `deploy/` are copied to the VM by hand.** CI can't change the web server or systemd.

## Security and privacy

- **Scripts only come from this site.** The policy in `security_headers.py` blocks inline and third-party
  scripts, so put new ones in `static/`. Inline styles are allowed because the diagrams use them, and images
  from other sites because blog posts may embed them.
- **The family clock has its own image policy.** Importing a photo there opens it from a `blob:` address, which
  no other page needs. `family_clock.py` allows it for `/family-clock-app/` only.
- **HTTPS is promised for a year at a time.** Browsers that have visited will refuse plain HTTP, so the site
  can't go back to it. The promise leaves out subdomains, which nobody has checked.
- **The repository is public.** Passwords, keys and the phone number never go in it. The blog password exists
  only as a hash on the VM.
- **Visits are counts, nothing more.** One number per page per day, with no cookies, addresses or browser
  names stored, so there is nothing to leak and no consent banner to show. The price is that it can't say how
  many different people came. Don't add an analytics service without asking the owner.

## Data on the server

- **The blog and visit counts are the only data that isn't in the repo.** They are two SQLite files in
  `~/.rayaq-website/` on the VM. The posts are backed up as below. The visit counts are not.
- **The blog is backed up in this repo, encrypted.** `blog-backup.yml` copies every post, drafts included, off
  the VM each day and saves it as `blog.json.gpg` on the `blog-backups` branch when something changed. It is
  free and needs no other account. The repo is public, so anyone can download the file: only the passphrase
  protects the drafts, and it has to be long. It is the `BLOG_BACKUP_PASSPHRASE` secret, which GitHub never
  shows again, so the owner keeps a copy in a password manager. Losing it makes the backups useless. Changing
  it protects later backups only, because the old ones stay in the branch's history.
- **To restore the blog:** on the VM as `rayaq`, in `/opt/rayaq-website`, run `git fetch origin blog-backups`,
  then `git show FETCH_HEAD:blog.json.gpg > /tmp/blog.json.gpg`, then
  `gpg -d /tmp/blog.json.gpg | (cd backend && ./venv/bin/python3 blog_backup.py restore)`. It keeps the newer
  copy of each post and deletes nothing. The blog password is not in the backup, so set it again on a new VM.
- **Weather is one saved answer, shared by everyone.** That keeps it inside Open-Meteo's free plan however
  many people visit, and lets a page load when Open-Meteo is down.

## Renaming a section

Links from other sites must keep working. When `/jj-commit-cloud-poc` became `/jj-server`, and
`/jj-vfs-poc` became `/jj-vfs`, this is everything that had to change:

1. The path and title in `site_index.py`, and a permanent redirect from the old path and its pages in `app.py`.
2. The `<section>_docs.py` module, its templates folder, its stylesheet (named after the folder), its icon and its tests.
3. Its `REFERENCES` entry in `site_index.py`, `README.md`, `AGENTS.md`, `docs/`, and the spec and progress file.
4. The section's scheduled task, and any other task or section that names the old path.

Keep the redirect for good. `test_every_static_file_a_page_asks_for_exists` catches a missed stylesheet.

## Agents

- **Scheduled agents share this repo and all push to `main`.** Each one pulls first, owns only its own
  section's files, and makes small commits. That is how they avoid undoing each other's work.
- **A section's spec says what it must do; its progress file says where it stands.** Agents may update
  progress. Only the owner loosens a spec.
- **An agent never changes the VM, DNS or anything that costs money without asking the owner.**
