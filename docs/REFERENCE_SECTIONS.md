# How the reference sections work

`/jj`, `/jj-dojo`, `/jj-vfs-poc`, `/jj-commit-cloud-poc`, `/ml-models`, `/leetcode`, `/rml` and
`/cloudmesh` share one design. Each spec in `specs/` adds only what is particular to its section.

| Part | Where |
|---|---|
| Routes | The `add_section(path, docs)` loop in `backend/app.py` |
| Shared code | `backend/reference_docs.py`: the registry, pinned links, navigation and rendering |
| A section's data | `backend/<section>_docs.py`: the pin, `PAGES` and any inventories |
| Layout | `frontend/templates/_reference.html`, extended by each `<section>/base.html` |
| Pages | `frontend/templates/<section>/<slug>.html`, fragments that start with a `<header>`, plus `index.html` |
| Styles | `jj.css` for the shared layout, then `<section>.css`; check every other section after changing `jj.css` |
| Tests | `backend/tests/reference_sections_tests.py` for every section, then `<section>_docs_tests.py` |
| 390px check | `BASE_URL=http://127.0.0.1:8000 node tools/check_mobile.js /<section> /<section>/<slug>` |

- **Registry.** `PAGES` is ordered. The navigation, index and routes follow it. A page routes only with
  `"ready": True`; until then the index lists it as "In progress", without a link.
- **Lowercase names.** Page templates see the section module's UPPERCASE constants under lowercase names.
  Search `frontend/templates` for the lowercase name before removing a constant.
- **Pins.** Upstream links are pinned to a commit or release tag through the module's link helpers. Never
  link `blob/main`. Never let a page or test call the network.
- **Contents.** The on-page contents come from `<h2 id>` and `<h3 id>` headings.
- **Diagrams.** Inline SVG with `role="img"`, `<title>` and `<desc>`, drawn with tokens so both themes
  work. Code is plain `<pre><code>`. Wide tables go in `.jj-table-wrap`.
- **Shared tests** cover the pin, unique slugs and summaries, sources, ready pages at 200 and others at
  404, pinned links, internal links and the index diagram. A section's own tests cover its inventories.
