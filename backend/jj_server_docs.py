import json
import re
from pathlib import Path

from markupsafe import Markup, escape

import jj_docs
import reference_docs

UPSTREAM = {
    "repo": "https://github.com/jj-vcs/jj-server",
    "commit": "8cf94b16ab1fc4d59b311fa5c22d10eb4ffef73a",
    "commit_date": "2026-12-30",
    "jj_lib_version": "0.48.0",
    "analyzed_on": "2026-12-30",
}

JJ_REPO = "https://github.com/jj-vcs/jj"

PAGES = [
    {
        "slug": "protobufs",
        "title": "Every schema",
        "summary": "Every service, RPC, message and field in the five .proto files, with upstream's own comments and links to each definition.",
        "sources": ["common/proto/"],
        "ready": True,
    },
    {
        "slug": "client-backend",
        "title": "The client Backend",
        "summary": "jj-server's version of jj-lib's Backend trait, method by method: which RPC each calls, how IDs are checked, batching and connections.",
        "sources": ["lib/src/backend/", "lib/src/write_batcher.rs"],
        "ready": True,
    },
    {
        "slug": "client-op-store",
        "title": "The client OpStore, OpHeadsStore and IndexStore",
        "summary": "How operations, views and operation heads are read and published, how concurrent heads are merged, and how the local index catches up.",
        "sources": ["lib/src/op_store/", "lib/src/op_heads_store.rs", "lib/src/index_store/"],
        "ready": True,
    },
    {
        "slug": "cli",
        "title": "The custom jj binary",
        "summary": "How jj is built with jj-server's stores, the six jj server commands, the working copy, the local daemon, and Git import and export.",
        "sources": ["cli/src/", "lib/src/working_copy/", "lib/src/daemon_client/", "lib/src/git_bridge/", "daemon/src/"],
        "ready": True,
    },
    {
        "slug": "server",
        "title": "The server",
        "summary": "What happens to a request, each service, how object IDs are verified, how operation heads are merged, signing in, and the settings.",
        "sources": ["server/src/"],
        "ready": True,
    },
    {
        "slug": "storage",
        "title": "Server storage engines",
        "summary": "The metadata and blob stores behind the server, from memory and SQLite to PostgreSQL, Spanner and Cloud Storage, and their tables.",
        "sources": ["server/src/store/"],
        "ready": True,
    },
    {
        "slug": "object-ids",
        "title": "Object IDs and hashing",
        "summary": "Which IDs exist and who computes them, the exact bytes hashed for commits, trees, files, operations and views, and how they match Git.",
        "sources": ["common/src/"],
        "ready": True,
    },
    {
        "slug": "testing",
        "title": "Tests",
        "summary": "A map of upstream's tests: what each file covers, the helpers they share, and how to run them.",
        "sources": ["testutils/", "cli/tests/", "server/tests/", "xtask/"],
        "ready": True,
    },
]

# Written by specs/jj-server-tools/gen_schemas.py from the protos at UPSTREAM["commit"].
SCHEMAS = json.loads(Path(__file__).with_name("jj_server_schemas.json").read_text())
for _file in SCHEMAS:
    for _service in _file["services"]:
        _service["rpc_count"] = len(_service["rpcs"])

SCHEMA_COUNTS = {
    "services": sum(len(file["services"]) for file in SCHEMAS),
    "rpcs": sum(service["rpc_count"] for file in SCHEMAS for service in file["services"]),
    "messages": sum(len(file["messages"]) for file in SCHEMAS),
    "enums": sum(len(file["enums"]) for file in SCHEMAS),
}

# Two files can use one name, so the file is part of the key, and of the anchor on the page.
PROTO_ITEMS = [
    f"{file['slug']}-{name}"
    for file in SCHEMAS
    for name in [
        *(service["name"] for service in file["services"]),
        *(rpc["name"] for service in file["services"] for rpc in service["rpcs"]),
        *(entry["name"] for entry in file["messages"] + file["enums"]),
    ]
]


def comment(text):
    """An upstream comment as HTML: escaped, with `backticks` shown as code."""
    return Markup(re.sub(r"`([^`]+)`", r"<code>\1</code>", str(escape(text))))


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
        "jj_server",
        PAGES,
        slug,
        render_template,
        upstream=UPSTREAM,
        src=source_url,
        jj_lib=jj_lib_url,
        schemas=SCHEMAS,
        schema_counts=SCHEMA_COUNTS,
        comment=comment,
        jj_ready_slugs={entry["slug"] for entry in jj_docs.ready_pages()},
    )
