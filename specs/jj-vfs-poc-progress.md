# rayaq.ca/jj-vfs-poc — build progress

Running log for the daily jj-vfs-poc architecture Routine. Read this first, update it last.
The contract is `specs/jj-vfs-poc.md` (spec v1); this file records where the build actually stands.

**Last updated:** 2026-12-28 (fifteenth run, weekly maintenance). Upstream moved 47 commits;
the affected pages were updated and the pin moved to `d5dfe24`.
Every §5 page is live; the Routine is maintenance only.

## Upstream pin

`jj-vcs/jj-vfs-poc@d5dfe24935af9a879ff35de2ec76052bdb7d43b4` (committed 2026-12-23; the pages
describe the prototype crate `crates/jjfsd-prototype`; `jj-lib` 0.48.0), analyzed 2026-12-28. Held in `jj_vfs_docs.UPSTREAM`.
jj-lib links point at the `v0.48.0` tag of `jj-vcs/jj`.

## §10 acceptance criteria

- [x] `/jj-vfs-poc` renders the §6 diagram and links to every page in §5 (boxes for unbuilt
      pages link to pinned source until the page exists).
- [x] Every §5 page exists, meets its "Must cover" column, and is registered (all seven
      ready as of the fourth run).
- [x] `namespace` meets all six §8 items with at least two SVG diagrams; `fuse` has its sequence
      diagram.
- [x] Every source link is pinned (`UPSTREAM.commit` or `v<jj_lib_version>`; tested).
- [x] §7.5 tests exist and pass (142 tests in the suite, all sections).
- [x] Homepage card links to `/jj-vfs-poc`.
- [x] Mobile at 390px: no horizontal page scroll on `/jj-vfs-poc` and every ready page (checked
      in headless Chromium this run).
- [x] The Routine has run in maintenance mode (second, third, fifth to tenth runs: no upstream
      change; eleventh run: header-only change, links remapped; twelfth run: new module, new page;
      thirteenth run: workspace split, every page re-pointed; fourteenth run: jj-lib 0.48;
      fifteenth run: reads can fetch outside the lock).

## Fifteenth run (2026-12-28)

- Upstream moved `6559d10..d5dfe24` (47 commits, 49 files, 2026-12-23). The prototype crate's
  code is unchanged, so `FUSE_OPS` and jj-lib (0.48.0) hold.
- `e1f15a6`: `core-vfs` gains `read_fetch`/`read_fetched` and how a fetch runs outside the
  store lock, with its line ranges remapped; `testing` gets current counts (32 unit, 3
  integration, 5 CI jobs) and the new `ci/fuse-mounts.sh` and `ci/jj-fork-rev` checks; one
  `Cargo.toml` range each on the index and `inodes`. Pin bumped in the same commit.
- Suite green (1,366 tests); `/health`, `/`, `/jj`, `/jj-vfs-poc` and all 8 pages returned 200;
  no overflow at 390px on the changed pages.

## Older runs

Keep only the latest run here; the history is in `jj log -p specs/jj-vfs-poc-progress.md`.

The commit-ID errors on `namespace` were checked by running the pinned code. With a Git-backed
repository a prefix fails with `InvalidHashLength` and an unknown full ID with `ObjectNotFound` (both
`EIO`); non-hex or odd-length names give `NotFound` (`ENOENT`). The upstream test helper uses the local
backend (128-hex IDs), where a prefix gives `ObjectNotFound`.

## Queue

The queue is empty. `core-vfs` is not in spec §5; it was added under "New code upstream". Later runs diff upstream against the pin and update affected pages.

## Deliberate deviations

- **Worked example IDs.** §8 item 5 asks for "the exact paths that appear". The page uses
  placeholders (`<A>`, `<B>`, `<C>`) for the three commits' 40-digit IDs, since any real
  example's IDs depend on author, time and content. The root's all-zero ID is shown exactly.
- **Diagram colours.** As on `/jj`, diagrams use the `--jj-*` variables from `jj.css` (site
  tokens, so both themes work).
- **fuser links.** Claims about `fuser`'s default methods link to docs.rs at the exact crate
  version (0.18.0), since `fuser` isn't covered by either pinned helper.

## Open gaps / questions for the owner

- **`InvalidPath` reports `EIO`.** The errno mapping's fallback arm sends `InvalidPath` (a
  non-UTF-8 name in `lookup`) to `EIO`, not `ENOENT` or `EINVAL`, and discards a wrapped
  `io::Error`'s own errno. The `fuse` page states this as the code does. It may be unintended.
- **`readdir` re-lists every batch.** Each `readdir` call lists the whole directory and then skips
  to the offset, so a large directory read in several batches is listed several times. The page
  states this. It wasn't measured.

- **Commits created after mounting.** Lookup by ID goes straight to the store, so hidden
  commits that existed at mount time resolve. Whether a commit written *after* mounting resolves
  depends on the Git backend's caches (its extras table and object lookup). The page doesn't
  claim either way.
- **Misnamed upstream test.** `test_all_commit_trees_mapper_invalid_commit_id` exercises the
  unknown-top-level-name path, not commit-ID parsing. `namespace` and `testing` say so.
- **Conflicted tree root gives `EIO` (derived).** `commit-trees` derives this from the code
  path rather than from a run with a conflicted commit.
- **Entry types in conflicted directories.** How listing types a path whose value is
  conflicted was read from the code, not exercised. The page keeps to what the code shows.
- **Executable bit dropped.** Files never report an executable mode. The page states it as a
  PoC limitation.
- **Submodules give `EISDIR`.** A git submodule entry is not readable as a file or directory.
  The page states it as the code does.
- **`load_at_head` can write an operation.** If the op heads have diverged, jj-lib merges them
  and writes the merged operation without publishing it, so starting `jjfsd` is not strictly
  read-only on the repo store. `mounting` says so.
- **Mounted test on CI unverified.** `ci.yml` now installs `fuse3` and sets
  `JJ_VFS_REQUIRE_E2E=1`, so mounted tests must run there; whether they pass on hosted runners
  wasn't checked.
- **CI only on PRs and merge groups.** `ci.yml` has no `push` trigger, so direct pushes to the
  default branch are never checked. `testing` states it.
- **`core-vfs` is outside spec §5.** It was added under "New code upstream"; fold it into §5
  (and the §6 diagram, which doesn't show it) if you want it kept.
- **New crates not covered (§5 proposal, owner's call).** `core-vfs` lists layers 2–5 of
  `core_vfs_reimpl` (inodes, the 4-rule lock hierarchy and 7 rename topologies, file handles,
  hydrating directories, the FUSE adapter) with links but doesn't cover them in depth. The new
  `crates/jjfsd` daemon, `jjfsd-proto`, the independent `crates/core_vfs` (its Cargo.toml pins
  it as in jj-vcs/jj-vfs#117) and the CI conformance job have no page. Each is too large for a
  maintenance run; say which you want and whether the section should move from the prototype
  to the new daemon.
- **New `core_vfs_reimpl` features not covered in depth (fourteenth run).** `core-vfs` has a
  short passthrough note only. Readdirplus and throughput options, the `jjfsd` overlay, hard
  links, `fsync` durability, `--no-passthrough` and OTel have no coverage, and
  `DirectoryBackend`'s new methods (`remove_child_to_move`, `restore_child`, `link_child`,
  `check_move_in`, `fsyncdir`) aren't tabled. Part of the §5 proposal above.
- **More uncovered features (fifteenth run).** jjfsd range reads with a 4 MiB window, content
  descriptors through `ReadFile`, `--fuse-threads` (8 by default on Linux), fetch deadlines and
  the Nix dev shell have no coverage. Part of the same proposal.
- **README mentions hydrating from jj-server.** Nothing in source does this; no page claims it.
