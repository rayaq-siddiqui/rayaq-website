import jj_docs
import reference_docs

UPSTREAM = {
    "repo": "https://github.com/jj-vcs/jj-commit-cloud-poc",
    "commit": "0428ba53c97d3f5de9ecb9e16a6df941d298ffa1",
    "commit_date": "2026-11-25",
    "jj_lib_version": "0.43.0",
    "analyzed_on": "2026-11-25",
}

JJ_REPO = "https://github.com/jj-vcs/jj"

PAGES = [
    {
        "slug": "protobufs",
        "title": "Every schema",
        "summary": "Both .proto files: every service, RPC, message and field, the jj-lib type each converts to and from, and how the Rust code is generated.",
        "sources": ["common/proto/", "common/build.rs", "common/src/lib.rs"],
        "ready": True,
    },
    {
        "slug": "client-backend",
        "title": "The client Backend",
        "summary": "The commit-cloud implementation of jj-lib's Backend trait, method by method: which RPC each calls, IDs, the root commit, and the sync/async bridge.",
        "sources": ["lib/src/cc_backend.rs", "lib/src/util.rs", "lib/src/lib.rs"],
        "ready": True,
    },
    {
        "slug": "client-op-store",
        "title": "The client OpStore and OpHeadsStore",
        "summary": "How operations, views and op heads are read and written over gRPC, whether op-head updates are atomic, and what is unimplemented.",
        "sources": ["lib/src/cc_op_store.rs", "lib/src/cc_op_heads_store.rs"],
        "ready": True,
    },
    {
        "slug": "cli",
        "title": "The custom jj binary",
        "summary": "How the jj binary is customised with commit-cloud stores and a cc subcommand, what jj cc init does, and how stock commands run on top.",
        "sources": ["cli/src/", "cli/src/commands/", "lib/src/repo.rs"],
        "ready": True,
    },
    {
        "slug": "server",
        "title": "The server",
        "summary": "jj-cc-server's arguments, storage selection and tonic setup, and its backend and op-store services RPC by RPC.",
        "sources": [
            "server/src/main.rs",
            "server/src/backend.rs",
            "server/src/op_store.rs",
            "server/src/error_util.rs",
        ],
        "ready": True,
    },
    {
        "slug": "storage",
        "title": "Server storage engines",
        "summary": "The server's Store trait, the in-memory engine, and which other engines are declared but not implemented.",
        "sources": ["server/src/store/"],
        "ready": True,
    },
    {
        "slug": "object-ids",
        "title": "Object IDs and hashing",
        "summary": "Which IDs exist and who computes them, the exact bytes hashed for commits, trees, files, operations and views, and how they compare with jj's Git backend.",
        "sources": ["server/src/hash_utils.rs"],
        "ready": True,
    },
    {
        "slug": "testing",
        "title": "Tests",
        "summary": "The test utilities, every integration test and what it asserts, and which tests are expected to fail.",
        "sources": ["testutils/", "cli/tests/", "server/tests/"],
        "ready": True,
    },
]

PROTO_ITEMS = [
    "BackendService",
    "RegisterRepository",
    "ReadCommit",
    "WriteCommit",
    "ReadTree",
    "WriteTree",
    "ReadFile",
    "WriteFile",
    "ReadSymlink",
    "WriteSymlink",
    "RegisterRepositoryRequest",
    "RegisterRepositoryResponse",
    "Timestamp",
    "Signature",
    "Commit",
    "ReadCommitRequest",
    "ReadCommitResponse",
    "WriteCommitRequest",
    "WriteCommitResponse",
    "File",
    "TreeValue",
    "TreeEntry",
    "ReadTreeRequest",
    "ReadTreeResponse",
    "WriteTreeRequest",
    "WriteTreeResponse",
    "ReadFileRequest",
    "ReadFileResponse",
    "WriteFileRequest",
    "WriteFileResponse",
    "ReadSymlinkRequest",
    "ReadSymlinkResponse",
    "WriteSymlinkRequest",
    "WriteSymlinkResponse",
    "OpStoreService",
    "ReadOperation",
    "WriteOperation",
    "ReadView",
    "WriteView",
    "GetOpHeads",
    "UpdateOpHeads",
    "ReadOperationRequest",
    "ReadOperationResponse",
    "WriteOperationRequest",
    "WriteOperationResponse",
    "ReadViewRequest",
    "ReadViewResponse",
    "WriteViewRequest",
    "WriteViewResponse",
    "GetOpHeadsRequest",
    "GetOpHeadsResponse",
    "UpdateOpHeadsRequest",
    "UpdateOpHeadsResponse",
    "OperationMetadata",
    "CommitPredecessors",
    "Operation",
    "RefTargetTerm",
    "RefTarget",
    "RemoteRef",
    "View",
]

def source_url(path, start=None, end=None):
    return reference_docs.pinned(f"{UPSTREAM['repo']}/blob/{UPSTREAM['commit']}/{path}", start, end)


def jj_lib_url(path, start=None, end=None):
    return reference_docs.pinned(f"{JJ_REPO}/blob/v{UPSTREAM['jj_lib_version']}/{path}", start, end)


def ready_pages():
    return reference_docs.ready(PAGES)


def find_page(slug):
    return reference_docs.find(PAGES, slug)


def render(slug, render_template):
    return reference_docs.render(
        "jj_cloud",
        PAGES,
        slug,
        render_template,
        upstream=UPSTREAM,
        src=source_url,
        jj_lib=jj_lib_url,
        proto_items=PROTO_ITEMS,
        jj_ready_slugs={entry["slug"] for entry in jj_docs.ready_pages()},
    )
