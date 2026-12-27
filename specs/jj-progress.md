# rayaq.ca/jj — build progress

Running log for the daily jj architecture Routine. Read this first, update it last.
The contract is `specs/jj.md` (spec v2); this file records where the build actually stands.

**Last updated:** 2026-12-27 (126th run): pin moved `a673827..2fb9383` (0.48.0). **The
build is complete: every §8A.1 command and every §5 topic has a page.** Later runs are maintenance only.

## Upstream pin

`jj-vcs/jj@2fb9383f75ef8940e840bdf6f31823d07724308c` (committed 2026-12-27, version
0.48.0), analyzed 2026-12-27. Held in `jj_docs.UPSTREAM`. Previous pin: `a673827`.

## §10 acceptance criteria

- [x] `/jj` renders the §6 diagram and links to every page in §5 (boxes for unbuilt
      pages link to pinned source until the page exists).
- [x] Every §5 page exists and is registered: `protobufs`, `cli`, `commits`, `view`,
      `operations`, `transactions`, `working-copy`, `trees`, `conflicts`, `storage`, `index`,
      `revsets`, `backends`.
- [x] The `fix` page meets all ten §8 items, with three SVG diagrams.
- [x] The `protobufs` page covers all seven `.proto` files, every field.
- [x] Every source link is pinned to `UPSTREAM.commit` (tested).
- [x] §7.5 tests exist and pass (1099 tests in the suite, including the other sections').
- [x] Homepage card links to `/jj`.
- [x] Mobile at 390px: no horizontal page scroll on `/jj` and every ready page
      (checked in headless Chromium).
- [x] The `cli` lifecycle page exists.
- [x] Every §8A.1 command has a page that meets its tier's bar: 107 of 107. Tier A 67 of 67 (the
      spec's 65 plus `file delete`/`edit`), Tier B 27 of 27, Tier C 13 of 13 (`help`, `version`,
      `util completion`/`config-schema`/`exec`/`gc`/`install-man-pages`/`markdown-help`/`snapshot`/
      `diff`/`backend`, `debug`, `bench`). Per-command lists are in the registry and `git log`.
- [x] The daily Routine has run in maintenance mode (second and third runs: no change; fourth
      run: pin bumped; fiftieth to 122nd runs: pin bumped or re-checked).

## Sixty-fourth to 126th runs (2026-10-20 to 2026-12-27)

- `a8e4293` `a673827..2fb9383`: legacy in-repo config files are only warned about, not migrated
  (config-path); `nvim` merge tool (resolve); link shifts on 16 pages. No command or proto changes;
  no new gaps.
- `30789fd` `7a99cd5..a673827`: template engine passes its context by argument; no page covers it, one
  link shift (workspace-list). No command or proto changes; no new gaps.
- `69eafcc` `4bdf736..7a99cd5`: git init/clone load the new workspace's settings before reading
  `git.colocate`/`git.object-hash`, so conditional config applies to both (git-init, git-clone prose,
  diagrams, links); COMMANDS `git init` line 69. No proto changes.
- `7615234`, `7cb3b98` `cfad040..4bdf736`: conflicts covers `SimplificationMapping`; revsets moves
  `MAX_TREE_DEPTH` to `dsl_util.rs` and notes the depth check during alias expansion; git-export and
  git-import note unparsable stored refs are skipped; COMMANDS `config list` line 45; line shifts on 17
  pages. Templater `if()` change is on no page. No proto changes; no new gaps.
- `4910b25` `49e88bb..cfad040`: `jj config gc [PATHS]...` filters collected configs (config-gc);
  `jj new --editor` opens the draft description (new); COMMANDS `new` 55, `config gc` 33.
- `366b76e` `afa1119..49e88bb`: `WorkspaceOperationRunner` bodies move to `frontend/src/runner.rs`, messages
  become `RunnerEvent`s printed by cli_util (89 link groups moved, workspace-update-stale prose); 12 pages'
  "Nothing changed."/`tx.finish` links fixed to `finish_transaction`. Templater changes touch no page.
- `cd81331` `3b1106c..afa1119`: templater list methods moved to an abstract `List<T>` table
  (`AnyList` gone, `List.map()` chains); `stacked_table` rejects truncated or overflowing index
  data. No page describes either, so 29 links on 9 pages only moved. No command or proto changes.
- `28e0173` `f3a1421..3b1106c`: `:builtin` shows binary conflicts as one binary section and skips them
  (resolve gains a paragraph, links 799-828); diffedit and workspace-list relinked. No proto changes.
- `627d114` `c92199d..f3a1421`: `file untrack` now keeps matched paths that aren't ignored tracked,
  warns, and succeeds (file-untrack rewritten: flow, algorithm, errors, worked example); diff_working_copies
  refactor relinks diffedit; file-track test links shifted; COMMANDS untrack line 32. No proto changes.
- `9f7f757` `fcc6673..c92199d`: interdiff help gains P/Q ASCII diagrams and `verbatim_doc_comment`
  (interdiff intro rewritten, links +18); revsets.md rewritten (bisect-run `bisect()` link 607-609);
  COMMANDS interdiff line 99. Install-doc tab sync leaves util-completion as is. No proto changes.
- Earlier: `8a4c280..fcc6673` (repo loading to `runner.rs`, update-stale refuses `--at-op`, fetch globs), `9892c67..3782907` (docs to Astro, workspace-add `..` row), `be86ed9..9892c67` (`diff_contains()` and `Operation.tags()` removed, graph cycles error), `3782907..8a4c280` (Email loses its boolean cast, resolve `:builtin`), `41f0db7..be86ed9` (templater List types unified), `8918d84..41f0db7` (commit backend type from `WorkspaceLoader`, util-backend/git-init/git-clone rewritten), `c4ed286..8918d84` (gix 0.91, placeholder `CopyId`), `6012eec..d089f65` (split `--no-editor`), `b402bb7..6012eec` (squash editor headings, Git timestamp range errors), `a270d18..b402bb7` (0.48.0, value-type `Template` refactor), `1cd62c9..c4ed286` (pin only), `f38d302..429cf81` (`git.confirm-before-push`, `revsets.workspace-add`), `24d853f..1cd62c9` (templater refactor, `jj arrange` terminal restore, per-reason push hints), `d089f65..24d853f` (`revsets.private-commits`, run slots honor `snapshot.max-new-file-size`, `jj next 0`), `ea9f774..c92c619` (`--when.commit-backends`, util-backend), `52ecf89..8054d1e` (log graph crossings, renderdag 0.4.0), `429cf81..5680d67` (`jj run --keep-changes`), `8054d1e..a270d18` (git clone trims `/` before `.git`, git init checks `HEAD`), `c92c619..52ecf89` (workspace-list relink), `5680d67..ea9f774` (gerrit upload signs `git-sign-on-push` commits), `63602f4..f38d302` (async `rewrite_commit`/`reparent`), `8f7518a..63602f4` (`jj-config`/working-copy crates split, two-pass revsets), `5b884f7..0f7f4ce` (templater refactors, `git_backend_initializer()`), `3f0353a..5b884f7` (`bookmark move`/`set` backwards warning, `-B` no-op), `52518a6..3f0353a` (`store_factories.rs` init/load, one-transaction Git export), `d822004` (`register_*_methods` tables), `684717f` (type-erased commit templater), `0f64e87` (simple backend/op store moves), `8b640c7` (gerrit upload range, object-format hint), `92a32a9`/`33737b0`/`4be801c` (interdiff revsets, object-format retry), `22fcce5` (tree rewriter dedup), `9bf7238` (`MergedTree::has_dir`, status collapse), `f52b294` (git error types), `83f2bf8` (`lower_bound_bytes`), `fe34bb6` (docs), `2f4d106` (`git-sign-on-push`, `store_factories.rs`), `2440230` (`jj-git-backend`, `jj-local-util` crates), `98975c9` (`jj-frontend` crate), `2c11591` (remote tags as known heads), `211755a` (`jj-default-index`), `ff87734` (converge/next/prev prompts), `ad45a9e`, `91b7044`, `fa45a4c`, `9d37e33`, `e65bbae`, `b70be32` (`CachedLoader`), `ad64adf`, `cdc336a`, `60897df`, `117f376`.

## Thirty-ninth to sixty-third runs (2026-10-05 to 2026-10-19)

- `5a850df` `..6bfd0a7` (async revset counts), `1a15c00` `..4eb41be` (`tree_rewriter.rs`), `826e666` `..8555dde` (`Backend::gc`), `b5d9fcd` (config gc), `ac97ee5` (modules to `core/src`), `970fe53` (sign-on-push), `ca92ab5` (concurrent diff walk), `148c9e1` (tree-read streams), `c3d8c40`/`b4bc7c5` (ranges; refactor wave), `937e560` `..0558176` (`resolve` `:editor`).
- `d7ebdbf` `320f7e6..3935c0f` (0.46.0; parsers to `jj-dsl`), `7eafa56`, `58584d3`; pages `file delete`/`edit` and Tier C (`437a375`..`901d340`); Tier B `72c938f` through `bb0eb21` (pin `4df5265`).

## Twenty-seventh to thirty-eighth runs (2026-10-04)

`d4fc639`: maintenance `03db8d1..4df5265` (shifted config-doc ranges on 5 pages; `git-push`: sign-on-
push signs only *your* commits). Topics `backends` `f862a0b`, `revsets` `7a715c9`, `index` `4c1e053`,
`storage` `3b6b9ff`, `conflicts` `0f9c64e`; `44cd877`/`4fbf569` linked "page planned" cells; `c805986`
added `.claude/settings.json` per the owner. Tier A pages `d12cd80` through `32f055e` (`git log`).

## First to twenty-sixth runs (2026-10-02 to 2026-10-04)

- Scaffold `1124529`, spec v2 `39751dc`, `fix` `98a7058`, `protobufs` `5ca3f93`, §6 diagram `46c7640`,
  `COMMANDS` `1d27034`. Topics: `cli` `0c1aa97`, `commits` `99b521c`, `view` `34ed812`, `operations`
  `8b6d256`, `transactions` `04f092e`, `working-copy` `5279499`, `trees` `a760e3f`.
- Maintenance: `0cb02a8..69abfbe` (`2cebd0f`), `69abfbe..55921f5` (`c9c1103`), `55921f5..c16d378`
  (`4ca0bdc`), `c16d378..03db8d1` (`197de77`).
- Command pages `new` through `revert` (see the criteria list); later commits are in `git log`.
- Core types (`CommitId`, `id_type!`, `Signer`, `create_or_reuse_dir`) live in `core/src/`, not
  `lib/src/`, so cite them there.

## How to maintain the command list

`python3 specs/jj-tools/gen_commands.py <jj checkout>` prints `COMMAND_CATEGORIES` and
`COMMANDS` for `backend/jj_docs.py`. It takes each summary verbatim from the command's
doc comment and pins its source line. It exits non-zero if upstream has a command its
`CATEGORIES` table doesn't list, or the table lists one upstream removed. Add new commands
to that table (category and tier per §8A.2), regenerate, and paste the output over the
existing block. On the fourth run it moved only the `undo` and `redo` source lines.

## Queue

**Build complete; maintenance mode.** Tier A, the topics, Tier B and Tier C are all done. Each run:
diff upstream against the pin, re-run `gen_commands.py`, and update affected pages (§9). A new
upstream command gets a page at its tier before the run records progress.

To mark a command page ready, add its slug to `COMMAND_PAGE_OVERRIDES` with
`"ready": True` and any extra `sources`.

## Deliberate deviations

- **Colours.** The site is dark-only with hard-coded colours and no CSS variables, so
  `jj.css` defines its own `--jj-*` variables from the site palette, and diagrams use those
  (§6 asks for "the site's colour variables").
- **Templates.** Page templates are fragments rendered into `jj/base.html` instead of
  extending it (§7.2), so `jj_docs.render` can build the on-page table of contents from
  the rendered headings.
- **Size of the maintenance commit.** `58584d3` touched 51 files, over the 10-file guideline,
  because one upstream bump shifted line ranges across 49 pages and the pin must move atomically.
- **Tiers for new commands.** Spec §8A.1 predates `file delete` and `file edit`; both mutate the
  working-copy commit, so they were built to Tier A.
- **Nested subcommands.** `git colocation`, `git remote` and `util backend` each get one
  page covering their own subcommands, and `debug`/`bench` are one group page each, while each `util` subcommand has its own page (§8A.2 allows
  shared pages for Tier C; the first three are a judgment call to keep slugs to two levels).
- **Tier B section 5.** §8A.2 renames item 5 for read-only commands, so Tier B pages use
  `<h2 id="reads">` ("What it reads, and snapshotting") instead of `transaction`, and need one SVG
  (the flow) rather than two; `test_ready_tier_b_command_pages_cover_every_section` checks this.
- **The `index` page's template.** The slug `index` would map to `jj/index.html`, the `/jj` landing
  page, so a registry entry can set `"template"` (read through `jj_docs.page_template`), and the
  `index` topic uses `jj/commit-index.html`. Its URL is still `/jj/index`, as §5 names it.

## Open gaps / questions for the owner

- **`jj-git-backend` and `jj-local-util` crates.** Since `e6a695a` the Git backend and the
  filesystem helpers are separate crates. Links follow the moves; the `backends` and `storage`
  pages don't describe the crate split itself yet.
- **`jj-frontend` crate.** Since `bdefa37`, snapshot, Git import/export and finishing transactions
  live in `frontend/src/` (`runner.rs`'s `RunnerEvent`, `RunnerOptions`, `WorkspaceEnvironment`).
  Links follow the moved code, but the `cli` page doesn't describe the new layer yet.
- **`tree_rewriter.rs` depth.** The trees page summarizes the shared rewriter (visitor, dedup,
  concurrency limit) but no page walks `rewrite_trees` step by step; add one only if asked.
- **`jj util diff --tool`.** `show_diff_bytes` has a TODO and prints nothing for a tool format; the
  page says so rather than describing tool output.
- **`jj debug object` help.** The enum's doc comment, "Show information about an operation and its
  view", covers commits, files, symlinks and trees too; the page quotes it as written.
- **`workspace_store/` location in spec §5.** The spec lists `workspace_store/` directly under `.jj/`,
  but `ReadonlyRepo::init` creates it at `.jj/repo/workspace_store/` (shared by all workspaces). The
  `storage` page describes the code; the spec may want updating.
- **`jj git init --git-repo` help text.** As of 0.46.0 it says the option "is mutually exclusive
  with `--collate`" (meant `--colocate`) and spells "Jujutsa". The page describes the clap
  `conflicts_with_all` list instead of quoting it.
- **`jj gerrit upload` help text vs code.** `--remote` says it "can be a full SSH URL", but only
  configured remote names work; `--merged` is parsed but never sent; `-r` help still says
  `mutable()::foo` though the code uploads everything not on the remote. The page describes the code.
- **`jj git remote` doc string.** `RemoteCommand`'s doc comment says "The Git repo will be a bare git
  repo stored inside the `.jj/` directory", which is only true for non-colocated workspaces (the
  default is colocated). The page says so.
- **`jj bisect run` help text vs code.** The `COMMAND` help says each revision "will be directly
  edited (will become the current working copy)", but `evaluate_commit` calls `tx.check_out`, which
  creates a new empty commit on top of the revision, as upstream's own test output shows. The page
  describes the code.
- **`jj file annotate` on conflicts and merges.** The page explains, from the code, why the
  conflict markers in `test_annotate_conflicted` are credited to the empty child commit: `files()`
  compares a merge with the merge of its parents, so the unresolved merge doesn't count as modifying
  the file. It also says that on a merge the first parent holding a line gets it. Both are read from
  `has_diff_from_parent` and `process_commit` and agree with upstream's snapshots, but weren't run here.
- **`jj file list`/`search`/`show` vs help text.** The positional help says "matching these prefixes",
  but each argument is a full fileset. `file show`'s single-path fast path returns before the
  unmatched-path check, so one missing path is an error but two give a warning. Pages state the code.
- **`jj file track` couldn't be run.** The page's claim that the working-copy commit changes only at
  the next command comes from the code (the command never rewrites `@`) and upstream's
  `test_track_ignored`, whose `Rebased … onto updated working copy` appears on the following
  `jj file list`. No jj binary could be built or downloaded here to confirm it in an op log.
- **`jj converge` base-commit comment.** A source comment in `lib/src/converge.rs` says the tree
  merge base F is "any of those producer commits (we pick the first one)", but
  `get_value_producer` picks by change offset, then input order, then committer time, then ID. The
  page describes the code.
- **`jj arrange` worked example.** The interactive UI can't be driven from upstream's CLI tests, so
  the page's example is a unit test of the plan executor (`test_execute_plan_abandon`), not a
  user-level session. A recorded TUI session would be a better example if upstream adds one.
- **`jj next 0`.** Without `--edit`, `next` computes `descendants_at(offset - 1)` on a `u64`, so an
  offset of 0 would underflow. No upstream test covers it and it couldn't be run here (toolchain), so
  the page doesn't describe it.
- **`jj git push` help text vs code.** The command's help says "There is no option to push to
  multiple remotes", but `--remote` is repeatable, takes patterns, and the code pushes to every
  matching remote (and `git.push` accepts a list). The page describes the code.
- **`jj split` help text vs code.** The help text says splitting an empty commit "is not supported",
  but the code has no such check, and upstream's `test_split_empty` splits one. The page states both.
- **Worked example for `undo`.** No commits change, so the page draws the *operation log* from
  `test_jump_over_old_undo_stack` instead (§8A.3 item 8). Same for `redo` and the `op` commands.
- **`jj undo` with unrecorded edits.** From the code, the snapshot taken on load is committed as its
  own operation before `undo` reads the current operation, so that snapshot is what gets undone.
  The page states only this. It couldn't be run, because the pinned jj needs rustc 1.97.1 and the
  sandbox has an older toolchain.
- **Monospace text in diagrams.** Several `/jj` diagrams set `font-family="monospace"` on SVG
  text, but `jj.css`'s `.jj-diagram svg text` rule overrides presentation attributes, so that
  text renders in the sans font. It's cosmetic only. A small `jj.css` class (as `/jj-commit-cloud-poc`
  now uses) would fix it in a later run.
- **`jj commit` and immutability.** `cmd_commit` makes no `check_rewritable` call of its own,
  unlike `describe`. The page states only that, without claiming what happens if `@` is
  immutable, since that wasn't traced.
- On `/jj/fix`, I left out that `fix_files`' `paths.extend(...)` lookup of base commits in
  `commit_paths` appears unable to match (bases are outside the fixed set). The page explains the
  cumulative-diff carry-forward instead. Worth a closer read before stating it publicly.
