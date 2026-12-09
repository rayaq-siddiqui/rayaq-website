# rayaq.ca/jj-commit-cloud-poc — build progress

Running log for the daily jj-commit-cloud-poc architecture Routine. Read this first, update it last.
The contract is `specs/jj-commit-cloud-poc.md` (spec v1); this file records where the build actually stands.

**Last updated:** 2026-12-09 (fourteenth run). Upstream moved 47 more commits to `389e1b7` and
renamed the project to jj-server. The pin is still **held** at `0428ba5` while the owner question
below is open. The pages stay correct for that commit.

## Upstream pin

`jj-vcs/jj-commit-cloud-poc@0428ba53c97d3f5de9ecb9e16a6df941d298ffa1` (committed 2026-11-25,
`jj-lib`/`jj-cli` 0.43.0), analyzed 2026-11-25. Held in `jj_cloud_docs.UPSTREAM`. jj links point
at the `v0.43.0` tag of `jj-vcs/jj`.

## §10 acceptance criteria

- [x] `/jj-commit-cloud-poc` renders the §6 diagram and links to every page in §5.
- [x] Every §5 page exists, meets its "Must cover" column, and is registered: all eight are
      `ready: True`.
- [x] `object-ids` meets all seven §8 items with at least two SVG diagrams (three); `cli` has its
      sequence diagram of `jj cc init`'s local and gRPC writes.
- [x] `protobufs` covers both `.proto` files, every RPC and every field.
- [x] Every source link is pinned (`UPSTREAM.commit` or `v<jj_lib_version>`; tested).
- [x] §7.5 tests exist and pass (144 tests in the suite, all sections).
- [x] Homepage card links to `/jj-commit-cloud-poc`.
- [x] Mobile at 390px: no horizontal page scroll on the index and every ready page (headless
      Chromium, fourth run; no page changed since).
- [x] The daily Routine has run in maintenance mode (runs two to eleven: no upstream
      change; run twelve followed upstream to `0428ba5`).

## Fourteenth run (2026-12-09): upstream kept moving, pin held

Upstream `HEAD` is `389e1b74b3159a14c52274db68a60a9cbd86b6e1` (2026-12-07). That is 47 commits past
`f8a96f9` and 121 past the pin: 263 files, about 102k lines added since `f8a96f9`. `jj-lib`/`jj-cli`
are still 0.47.1. Highlights, taken from commit subjects and the file list (not read in depth):

- `49bca4b` renamed jj-commit-cloud to **jj-server**. The crates are now `jj-server`,
  `jj-server-lib`, `jj-server-common` and `jj-server-daemon`.
- New `jj_server.v1` protos: `workspaces.proto` (8 RPCs, 29 messages) and `admin.proto` (4 RPCs,
  8 messages, served on `--metrics-listen`). `backend.proto` now has 17 RPCs (new `WriteFiles` and
  `BatchWrite`) and 45 messages, and `TreeEntry` gains `raw_git_mode`/`raw_git_order`.
  `op_store.proto` has 9 RPCs and 25 messages. The old `workspace.proto` has 5 RPCs and 11 messages.
- New crate `thin` (`jj-server-thin`), a standalone client for `Workspaces`, with edit, squash,
  abandon, restore and bookmark commands.
- Server: a `ServerIndex` revset engine, `workspace_actions/`, `RepoCache`, `/readyz`, `/perfz`,
  and native multi-row batch writes on Postgres, Spanner, SQLite and memory.
- Auth: per-project service-account allowlist and commit-scoped read tokens.
- `docs/decisions/`, a roadmap, and a note that the repo now accepts external pull requests.

The rename makes the rebuild bigger: page titles, the section's framing, and possibly its
slug. This run changed no page and kept `UPSTREAM`. The suite is green (1098 tests). Only this
file changed.

## Thirteenth run (2026-12-02): upstream outgrew the pages, pin held

Upstream `HEAD` is `f8a96f9000102a7ffb8065767ecc46e6d849f321` (2026-12-02), 70 commits past the pin:
258 files, about 215k lines added. `jj-lib`/`jj-cli` went 0.43.0 → 0.47.1 (`e1f04c7`). Highlights,
from the commit subjects and file list (not yet read in depth):

- New crates `daemon` (binary `jj-cc-daemon`: L1/L2 cache, upstream pool, UDS proxies) and
  `xtask` (local, GKE and k8s deploy, bench, smoke); `deploy/`, `Dockerfile`, `compose.yaml`.
- Protos: a third file, `workspace.proto` (`WorkspaceService`, 5 RPCs); `BackendService` now has
  15 RPCs (projects, `DeleteRepository`, prefix resolution, streaming files, symlinks) and
  `OpStoreService` 9 (`GetOpHeads`, `ReconcileOpHeads`, `PublishOperation`, …); 72 messages.
- Server: `Store` split into `MetadataStore` and `BlobStore`. Metadata engines: memory, SQLite
  (WAL), PostgreSQL, Spanner. Blob engines: local, GCS, S3 (SigV4), replicated. Also `auth/`
  (bearer, OIDC, TokenReview, ServiceAccount allowlist), `reconcile_op_heads/` (with a kill
  switch), `jj_lib_adapters/`, `workspace/`, `resilience/`, `metrics.rs`, `--migrate-only`.
- Client: `cc_backend/` and `cc_op_store/` became directories, plus `cc_index_store`,
  `cc_working_copy`, `daemon_client` and `git_bridge` (import and export). The CLI adds
  `clone`, `workspace`, `daemon`, `import-git` and `export-git`.
- `hash_utils.rs` became `hash_utils/` (740 lines); `compute_git_commit_hash` now follows
  `GitBackend` (`0d3939c`). The `object-ids` worked example and collisions need redoing.

Every §5 source set changed, so all eight pages are stale against `HEAD`, and every line link
would move. Rebuilding them to the spec's bar (for example, every field of 72 messages) plus the
new code is many runs of work. §9.3 forbids bumping the pin while a page is half-built, and
moving it without re-checking every page would make the live pages wrong. So this run changed
no page and kept `UPSTREAM`. Suite green (1092 tests). Only this file changed.

## Twelfth run (2026-11-25)

Upstream moved `4b1c77b` → `0428ba5` (five commits): `gix` 0.68.0 → 0.85.0, `compute_hash` now
returns a `Result` (unwrapped with `expect`; a `FIXME` on the blob hash), `common/build.rs` falls
back to a vendored `protoc`, `testutils/build.rs` reworked (release profile, clippy wrappers,
`JJ_CC_SERVER_BIN`, Cargo 1.98+ layout), `uuid` dropped from `cc-lib`, clippy allows shifted lines,
plus `rust-toolchain.toml`, `.cargo/config.toml`, AGENTS.md and three `docs/` design notes.
`e3cdcf2` remapped every line link and visible line number and updated index, object-ids,
protobufs and testing (plus line-only fixes on server, storage, client-backend, client-op-store).
Suite green (1087 tests); all 12 routes 200.

## First to eleventh runs (2026-10-03 to 2026-11-18)

Runs one to four built everything: scaffold `a0dd969`, `protobufs` `c6a34cf` (field tables from a
scratch parser), index diagram `7204579`, `object-ids` `d67c1dd` (IDs from a scratch crate making
`hash_utils.rs`'s `gix` calls, checked with `git hash-object`; collisions from a Python
reimplementation of `hash_operation`/`hash_view`), `client-backend` `0ae8f60`, `client-op-store`
`0961f99`, `server` `018cc4e`, `storage` `2aadf6b`, `cli` `55fb695`, `testing` `522c4ba`, fix
`48ed847`. The fourth run ran `cargo test --workspace` at `4b1c77b` with `protoc` (Rust 1.97.0).
Runs five to eleven found no upstream change.

## Queue

**Rebuild against a fixed target** (now proposed `389e1b7`; pick a newer one if upstream keeps
moving). Rewrite the eight pages in scratch against the target, then switch the pin to it and
publish them together in one run's commits, so no page is ever live against the wrong commit.
Order: `protobufs`, index (diagram and crate map with `daemon`, `xtask`), `object-ids`,
`client-backend`, `client-op-store`, `server`, `storage`, `cli`, `testing`.

**Proposed additions** (§5 "New code upstream"; deliberate until the owner folds them into §5):

| Slug | Title | Source set |
|---|---|---|
| `daemon` | The caching daemon | `daemon/*`, `lib/src/daemon_client/*`, `cli/src/commands/daemon.rs` |
| `workspaces` | Workspaces and the cloud working copy | `common/proto/workspace.proto`, `server/src/workspace/*`, `lib/src/cc_working_copy/*`, `cli/src/commands/{workspace,clone}.rs` |
| `op-head-reconciliation` | Reconciling op heads | `server/src/reconcile_op_heads/*`, `server/src/jj_lib_adapters/*` |
| `index-store` | The client index store | `lib/src/cc_index_store/*`, `server/src/jj_lib_adapters/index.rs` |
| `git-bridge` | Importing and exporting Git | `lib/src/git_bridge/*`, `cli/src/commands/{import,export}_git.rs` |
| `auth` | Authentication and authorization | `server/src/auth/*` |
| `operations` | Resilience, metrics and deployment | `server/src/{resilience,metrics}*`, `xtask/*`, `deploy/*`, `Dockerfile`, `compose.yaml` |

`storage` may need to split into metadata stores and blob stores once read in depth.

Maintenance per §9: each run, compare upstream `HEAD` with the pin. If it moved, diff the
`sources` of each registry entry, update the affected pages, then bump `UPSTREAM`. If
`hash_utils.rs` or `testutils` changed, redo the object-ids checks or the cargo run above.

## Deliberate deviations

- **Diagram colours.** As on `/jj`, diagrams use the `--jj-*` variables from `jj.css` (the site
  is dark-only).
- **Table column for services.** The two service tables use RPC · Request · Response · Client
  caller · Server handler instead of §7.2's field columns.
- **"Why that encoding avoids ambiguity" (§8 item 3).** It only partly does. The page explains
  what the length prefixes prevent, then shows verified collisions they don't prevent.
- **`/jj` links.** `/jj` pages that aren't built yet (`backends`, `cli`, …) fall back to `/jj`
  through `jj_ready_slugs` until they are marked ready.

## Open gaps / questions for the owner

- **Rebuild scope and cadence.** The project grew from a small PoC into a multi-backend system
  in a week. At one weekly run this rebuild would take months, during which the live pages
  describe `0428ba5` (they say so, and every link is pinned). Options: run this Routine daily
  until the rebuild lands; approve, trim or reject the additions above; or revise the spec
  (v1 lists eight pages). Nothing is rebuilt until the owner decides; until then each weekly
  run re-checks upstream and refreshes this section.
- **Rename to jj-server.** Upstream is now "jj-server" (`49bca4b`), with a thin client and
  `jj_server.v1` APIs. Should `/jj-commit-cloud-poc` keep its name and slug, or move (with a
  redirect)? Spec v1 names the old project, so this is the owner's call.
- **The gaps below describe the pin.** Many look addressed upstream (authentication, SQLite,
  `DeleteWorkspace`, shared repositories via projects), but that is unverified until the
  rebuild re-reads the code.

Each is stated on the relevant page from the code.

- **Concurrent operations are lost silently.** If a head was already replaced, the server neither
  removes nor adds; the client ignores the returned heads, and the command succeeds
  (`client-op-store`). Reasoned from the code and a reimplementation of the rule; not reproduced
  live, since it needs two commands to interleave.
- **Views drop data.** Tags, Git refs and Git HEAD aren't on the wire; remote names containing `@`
  don't round-trip.
- **Operation metadata loses the timezone.** Timestamps come back with offset 0.
- **Operation ID prefix resolution** works only for the root operation.
- **`NotFound` isn't mapped to `ObjectNotFound`** in the clients, so jj sees a generic error.
- **Health service.** Only `""` and `OpStoreService` are registered as serving; `BackendService`
  isn't.
- **`--sqlite-path` is unused**, and `--store-type=sqlite` exits at startup.
- **Client-supplied commit IDs are trusted.** `WriteCommit` stores under the request's ID when one
  is present. There's no authentication.
- **Registrations are lost on restart** (memory store only), and a failed `cc init` can leave an
  orphan registration.
- **`jj cc init --create` is unused**; every init registers a new repository, so two workspaces
  can't share one remote repository.
- **`jj cc init` ignores the user's config** (`StackedConfig::with_defaults()`).
- **`test_cc_init_fails_on_invalid_server_addr` passes regardless of the server**: its destination's
  parent doesn't exist. Confirmed by hand.
- **`test_sqlite_store_init_and_snapshot_succeeds` is `should_panic`**: it passes because the server
  exits; its body never runs.
- **A new connection per object.** Every client call spawns a thread, builds a runtime and opens a
  connection, with no timeouts. Cost not measured.
- **Signatures and `write_commit`'s return value.** Signatures are sent but read back as `None`;
  `write_commit` returns the commit as passed, not as stored.
- **Commit IDs ignore jj-only fields** (later tree terms, predecessors, conflict labels,
  signatures, sub-second time). Two jj commits can share an ID, and the memory store's insert
  silently replaces the first. `GitBackend` detects this; the cloud doesn't.
- **`change-id` header differs from `GitBackend`** (reversed plain hex vs jj's `z`–`k` alphabet).
  Possibly unintended.
- **Operation and view encodings aren't injective.** Two verified collisions, both with unusual
  inputs.
- **Worked-example IDs not recomputed under `gix` 0.85.0.** They are plain Git object hashes, so
  they shouldn't change, but upstream's `cargo test` wasn't run this run to re-confirm.
- **`docs/design.md`, `data-model.md`, `spanner-and-gcs-design.md`** (added at `0428ba5`) describe
  a proposed Spanner/GCS design, not code. No page covers them; add one only if the owner wants
  proposals shown, marked *planned*.
- **`JJ_CC_SERVER_BIN` is exported but unused**: `testutils` still finds the server next to the
  test executable, which relies on the best-effort copy.
- Resolved earlier: the note that the binary can't open ordinary repositories was wrong.
  jj-cli merges the added factories into its defaults.
