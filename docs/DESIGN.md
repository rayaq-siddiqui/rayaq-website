# Design guide

How rayaq.ca looks and why. Read this before changing any page, template, stylesheet or icon, and
update it in the same commit when a decision here changes. The specs in `specs/` decide what each
section says; this file decides how it looks.

## The idea

A personal site that feels like a chalkboard hung in a code search tool. It should be fun, calm and
quick to read. Someone landing on `/` should know who this is from the first screen.

- **Chalkboard**: the avatar is a chalk cartoon on a green board. Its colors, wobbly badge shape and
  hand-drawn look carry through every icon, the topbar, the browser-tab icon and the link preview.
- **Code search**: mono `//section` labels in the topbar and one search box. This is the engineering
  nod. Never use Google's name, logo or brand colors as branding.

When the two pull apart, the chalkboard wins on `/`, and readability wins on reference pages.

## Owner's decisions

Don't reverse these without asking the owner.

- The homepage is minimal and icon-led: a few words per item, no paragraphs, no stat grids.
- The order is hero, blog, Projects, Useful references.
- The blog section always shows, even with no posts. It is a carousel with 2.5 cards in view on a
  laptop, ten posts at most, and an arrow to `/blog` as the last item.
- Projects are CloudMesh, then rml, each a full-width panel with one drawn, moving scene. rml
  goes on the dark board with the race, so it stays the most striking one. DistributedML belongs inside CloudMesh, as
  one page of `/cloudmesh`. Weather and the family clock are two small cards below rml.
- Useful references are the reference sections, as round icon tiles in the same carousel as the blog (its arrows hide on phones so Chip has room):
  3.5 in view on a laptop, 2.3 on a phone. The title and an arrow at the end open `/references`.
- The resume is linked from the hero, never inlined. The phone number is not published.
- The blog admin is not linked from any public page.
- `/blog/admin/visits` shows page views by day, section and page. It counts views, not people: no cookies,
  no addresses and nothing about the reader. Signed-in views and known bots are left out.

## Tokens

Every color, radius and font is a custom property on `:root` in `frontend/static/style.css`, redefined
once for dark mode. Never write a raw color in another stylesheet.

| Tokens | Use |
|---|---|
| `--site-*` | Page background, surfaces, borders, text, accent. Keep them 6-digit hex; the tests parse them |
| `--blue`, `--green`, `--amber`, `--red` | Hue text; `-soft` is the fill, `--on-*-soft` is text on it, `-vivid` is for illustration only |
| `--board*`, `--on-board*`, `--chalk` | Chalkboard panels and what is drawn on them |
| `--wx-*` | Temperature marks, night and coast on the weather board |
| `--board-avatar`, `--on-badge`, `--runner*` | Avatar backdrop, badge text and the race |
| `--radius-s/m/l`, `--ease`, `--shape-9` | Corners, motion curve and the wobbly badge mask |

Onest is the text font and JetBrains Mono is for labels, code and numbers. Both are served from
`static/fonts/`. A reference section picks one hue with `data-hue` on `<body>`.

## Icons

Icons do most of the work, so each new section or project needs its own, drawn by hand to match.

- One SVG at `static/icons/<path>.svg`, `viewBox="0 0 100 100"`, used through `<img alt="">` beside
  visible text.
- Start from the wobbly badge path the other icons share, filled with one flat color.
- Draw one clear object with thick dark outlines, rounded joins and two or three vivid fills. Many have
  a small face. No gradients, shadows, text or stock icon sets.
- Check it at 40px and 240px, on light and dark.

The browser-tab icon is the chalk avatar: `chalk-icon.svg`, `chalk-icon.png` and
`chalk-touch-icon.png`, linked from `templates/_icons.html`. Every page must include that file, directly
or through `_meta.html`. The names are deliberate: Safari caches icons for a long time, and an earlier
blue "R" lived at `favicon.*`. If the drawing changes, rename the files again. `app.py` still answers
`/favicon.ico` and `/apple-touch-icon.png` with the current icon. Regenerate the PNGs and `og.png` with
`node tools/site/render_images.js`.

## Page patterns

- **Every page**: `_meta.html`, `_topbar.html` and `_footer.html`. The footer is one line and stays at the
  bottom of short pages.
- **Weather**: a chalkboard world map, then every city as a plain list. A city is a small mark whose shape
  and color both give the temperature band, so color is never the only sign. Pointing at one, focusing it
  in the list or tapping it raises a pin with a card; on a phone the card sits under the map. A city page is a
  board with the weather now and the next hours, then paper tiles, then the week beside nearby cities.
  A day's icon is its most common daytime weather, not its worst hour.
- **Simple pages** (search, 404, blog): `.page-title`, an icon next to the `h1`.
- **References** (`/references`): the same tiles, each with links to its main pages under it. CloudMesh and rml
  are projects, so they aren't there. A reference keeps its short address (`/jj/storage`, not `/references/jj/storage`).
- **Reference sections**: a short `base.html` that extends `_reference.html`, with the section icon in the sidebar
  title and the breadcrumb. The overview shows it larger with `.jj-cover`. Layout comes from `jj.css`.
  The breadcrumb is `References / jj / On-disk layout`, each part a link, and the data for search engines has the same path.
  An overview gets to its diagram and page list quickly: longer background goes in a closed `.jj-about`.
  A `.jj-note` is a colored line beside plain text, not a filled box. While rml is being rebuilt, its pages open
  with `.rml-notice`, a small amber box; `specs/rml.md` §9 says when it comes off. The on-page contents are a small
  closed pill until the screen is wide enough for a side rail.
- **Resume**: a chalkboard with one road, newest first, ending in a shelf of projects, honors and
  certificates. Each stop is an icon from `static/icons/resume/`, a name, a year and one short fact. The
  avatar walks to the stop you open. Show the details only when asked, and keep the full version on the
  page so that it prints on two sheets and reads without JavaScript.
- **Homepage project**: a `.project` panel with an icon, a name, one short line and at most one number.
  The number must be true and traceable to its source. CloudMesh opens `/cloudmesh`, with a small
  GitHub button beside the panel link; it has no tile under Useful references.
- **Homepage reference**: an entry in `REFERENCES` in `site_index.py`, which `/references` and the breadcrumb also read.

The CloudMesh scene (`_mesh.html`) plays one real training round: data out, peers train, the leader
averages, the model comes back. Both scenes run once in view and again on hover through `play.js`,
and each must make sense standing still. The race in the rml panel reads its distances from `rml_docs.HIGHLIGHTS[0]`. Don't hard-code them.

## Behavior

- Every page works without JavaScript. Scripts only add to it, and there are no JS libraries.
- Motion is short and answers something the visitor did or scrolled to. It is off under
  `prefers-reduced-motion`, and the still frame must make sense by itself.
- Chip (`_chip.html`, `chip.js`) is the one exception: he lives on the homepage and stays on screen all the
  way down. When a chalk line (`.ledge`, in the hero or beside a section heading) scrolls into view he
  somersaults onto it and strolls; when it leaves he jumps to the bottom right corner and hops until the
  next one. He pauses when hovered or focused and says one short line when tapped. Under reduced motion he
  still follows, without the jumping. One character is enough; don't add more.
- Text meets WCAG AA contrast in both themes. Focus is always visible.
- Carousel buttons use `aria-disabled` at the ends rather than `disabled`, so focus is not lost.
- Nothing scrolls sideways at 390px except the carousel, wide tables and code, inside their own boxes.
- Width breakpoints are in `em`, not `px`, so a reader with larger default text gets the narrow layout before
  anything collides (16px is `1em`). A breakpoint repeated in a script uses the same `em` value.
- iPhones: text fields are at least `1rem` (Safari zooms in on anything smaller), full-height panels use `dvh`,
  and nothing depends on hover, which sticks after a tap. Check 375px too: it is tighter than 390px.

## Words

Short, plain and specific. Labels say what something is ("How Jujutsu works"), not how good it is. Use
they/them for anyone whose pronouns are not known.

## Being found

Search engines and link previews read the same page a visitor does. Nothing is written for them alone: no
keyword lists, hidden text or `llms.txt`, which
[Google says it doesn't use](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide).

- Every page has its own title and description, set before `_meta.html` is included. That file adds the
  canonical link, the preview tags and the feed link.
- A title must make sense in a list of results from other sites. When a section's heading is too short for that,
  its `base.html` sets `section_search_title`, which changes only the title. Don't pad it with keywords.
- `www.rayaq.ca` redirects to `rayaq.ca`, so each page has one address. A slash at the end or a
  capital (`/Resume/`) redirects to the page, `/cv` to the resume and `/projects` to that part of the homepage.
- Structured data comes from `backend/structured_data.py`: the site and its owner on `/`, the authors and dates
  on a post, and the place in the site on reference and weather city pages. It only repeats what the page shows.
  An AI author is `SoftwareApplication`, never `Person`. Reference pages don't name an author.
- A shared link shows `og.png`, or the section's own `previews/<section>.png`. `tools/site/render_images.js` draws
  each one from the section's icon and homepage words: run it again when either changes. A new section needs an
  entry there and in `PAGES_WITH_PREVIEWS`.
- The sitemap gives `<lastmod>` only for a post edited after it was published, the one date known to be true.
  Don't fill in the others with a deploy or commit date: Google ignores dates that prove wrong.

## Adding things

- **Reference section**: `site_index.py` entry, icon, `base.html` with a `data-hue`, a
  `REFERENCES` entry in `site_index.py`, and its path in `PROJECT_LINKS` in `tests/app_tests.py`. `docs/REFERENCE_SECTIONS.md` has the rest.
- **Project**: icon, a `.project` panel in `home.html` and its size in `home.css`.
- **Blog post**: write it at `/blog/admin`. `backend/bundled_posts/` is only for posts that ship with
  the code.

## Before pushing

1. Run the test suite. It covers contrast, icons, links and the homepage order.
2. Look at the page at 1280px and 390px, in light and dark. Look at each part, not only for overflow:
   the race once collapsed to 8px wide on phones while every automated check passed.
3. Check it with reduced motion on.
