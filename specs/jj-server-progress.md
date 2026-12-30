# rayaq.ca/jj-server — build progress

Running log for the weekly jj-server architecture Routine. Read this first, update it last.
The contract is `specs/jj-server.md` (spec v2); this file records where the section stands.

**Last updated:** 2026-12-30. First maintenance run since the rebuild: pin moved `20dcc70..8cf94b1` in
`f93180a`. `server` gained token routing, refused public issuers, service-account-only Kubernetes sign-in
and the `--metrics-listen` rule. `client-op-store` gained publish deadlines. Links and schemas were
refreshed. Hashing didn't change, so the example IDs stand. No page was added.

## Upstream pin

`jj-vcs/jj-server@8cf94b16ab1fc4d59b311fa5c22d10eb4ffef73a` (jj-lib 0.48.0), analyzed 2026-12-30.
Held in `jj_server_docs.UPSTREAM`. jj links point at the `v0.48.0` tag of `jj-vcs/jj`.

## §10 acceptance criteria

- [x] `/jj-server` renders the §6 diagram and links to every page in §5.
- [x] Every §5 page exists, meets its "Must cover" column, and is registered.
- [x] `object-ids` meets all seven §8 items with at least two SVG diagrams; `cli` has its
      sequence diagram.
- [x] `protobufs` covers every `.proto` file, every RPC and every field (generated).
- [x] Every source link is pinned (tested).
- [x] §7.5 tests exist and pass.
- [x] Homepage tile links to `/jj-server`.
- [x] No horizontal page scroll from 320px to 1920px (`tools/check_mobile.js`, also run in CI).
- [x] The Routine has run in maintenance mode (latest: 2026-12-30).

## Queue

The rebuild is done. Next is maintenance, then the additions below, which stay deliberate until the
owner folds them into §5. The current pages cover each topic only as far as they need it.

| Slug | Title | Source set |
|---|---|---|
| `daemon` | The caching daemon | `daemon/*`, `lib/src/daemon_client/*`, `cli/src/commands/daemon.rs` |
| `workspaces` | Workspaces and the cloud working copy | `common/proto/workspace.proto`, `server/src/workspace/*`, `lib/src/working_copy/*`, `cli/src/commands/{workspace,clone}.rs` |
| `op-head-reconciliation` | Reconciling op heads | `server/src/reconcile_op_heads/*`, `server/src/jj_lib_adapters/*` |
| `index-store` | The client index store | `lib/src/index_store/*`, `server/src/jj_lib_adapters/index.rs` |
| `git-bridge` | Importing and exporting Git | `lib/src/git_bridge/*`, `cli/src/commands/{import,export}_git.rs` |
| `auth` | Authentication and authorization | `server/src/auth/*` (new: `admission.rs`, `issuer.rs`, `registry.rs`) |
| `operations` | Resilience, metrics and deployment | `server/src/{resilience,metrics}*`, `xtask/*`, `deploy/*`, `Dockerfile`, `compose.yaml` |

Maintenance per §9: each run, compare upstream `HEAD` with the pin. If it moved, diff the
`sources` of each registry entry, update the affected pages, then bump `UPSTREAM`. If anything in
`common/proto/` changed, rerun `python3 specs/jj-server-tools/gen_schemas.py <jj-server clone>`. If
`server/src/hash_utils/` or `common/src/` hashing changed, recompute the worked example's IDs with
`git hash-object`.

Keep only the latest run in this file; the history is in `jj log -p specs/jj-server-progress.md`.

## Deliberate deviations

- **Diagram colours.** As on `/jj`, diagrams use the `--jj-*` variables from `jj.css` (site
  tokens, so both themes work).
- **Service tables** use RPC · Request → response · Served by · Description instead of §7.2's
  field columns.
- **Long upstream comments** show their first line and open in place, so the tables stay readable.
- **`/jj` links.** `/jj` pages that aren't ready fall back to `/jj` through `jj_ready_slugs`.

## Open gaps

- **Roles aren't enforced yet.** The proto comment says `DeleteRepository` needs an admin, but the code
  doesn't check. The pages don't mention roles; revisit when upstream enforces them.
- **New design documents** for Google sign-in and access control are plans only, so no page covers them.
- **Upstream's own test suite was not run at this pin.** The `testing` page describes the tests from
  their source, not from a run.
- **Operation metadata loses the time zone**, and **commit IDs ignore some jj-only fields**
  (predecessors and milliseconds among them). Both are upstream behaviour, stated on the pages.
