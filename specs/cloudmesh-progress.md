# rayaq.ca/cloudmesh — build progress

The contract is `specs/cloudmesh.md`; this file records where the build stands.

**Last updated:** 2026-12-28. Every page is built. Nothing is queued.

## Upstream pins

Held in `cloudmesh_docs.UPSTREAMS`, analyzed 2026-12-28. None of the repositories has a license file.

| Repository | Commit | Committed |
|---|---|---|
| CloudMesh | `c37240cb04ed33210b8c31ea56407db1293f8999` | 2025-09-25 |
| DistributedML | `45c1de8d9d7bde34c0c8f31b90a9f51df544b009` | 2025-03-02 |
| PeerToPeer | `0467bb8ef0d60ec676c0018b4d5ca045b6669282` | 2024-10-22 |

## Acceptance

- [x] Every page in the spec is ready and linked.
- [x] The homepage panel opens `/cloudmesh` and keeps its GitHub link.
- [x] Tests pass, and no page scrolls sideways at 390px.

## Where the documents and the code disagree

- **Leader:** the poster says it is chosen at random. The code takes the first entry of a hash map.
- **Averaging:** the poster and report describe asynchronous averaging. The code waits for everyone.
- **Bootstrap nodes:** the report describes two tiers. The code has one node.
- **Starting Python:** the report says providers do it. The code prints commands for a person to run.
- **CloudMesh's F1:** 0.7357 in the report, 0.7416 on the poster. The site uses the report.

## Gaps

- No saved output exists for the CloudMesh run, so 8.8 minutes and 73.7% rest on the report and poster.
- The report doesn't say which computers were used, or which model the 73.7% was measured on.
- The 81% run is saved under ResNet-18 and the baseline is a smaller network, so they aren't comparable.
