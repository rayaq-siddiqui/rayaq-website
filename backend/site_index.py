from urllib.parse import urlsplit

import cloudmesh_docs
import jj_server_docs
import jj_docs
import jj_dojo_docs
import jj_vfs_docs
import leetcode_docs
import ml_models_docs
import rml_docs
import weather_cities

BASE_URL = "https://rayaq.ca"
WWW_HOST = "www.rayaq.ca"

SECTIONS = [
    {
        "path": "/cloudmesh",
        "name": "CloudMesh",
        "title": "CloudMesh",
        "summary": "Train one model on several people's computers over a peer-to-peer network.",
        "docs": cloudmesh_docs,
    },
    {
        "path": "/rml",
        "name": "rml",
        "title": "rml",
        "summary": "A machine learning library and CPU inference stack written from scratch in C++20.",
        "docs": rml_docs,
    },
    {
        "path": "/leetcode",
        "name": "LeetCode",
        "title": "LeetCode patterns",
        "summary": "Every algorithmic pattern behind Blind 75, Grind 169, NeetCode 150 and NeetCode 250.",
        "docs": leetcode_docs,
    },
    {
        "path": "/ml-models",
        "name": "ML models",
        "title": "ML models",
        "summary": "Machine learning from the math to training and serving systems.",
        "docs": ml_models_docs,
    },
    {
        "path": "/jj",
        "name": "jj",
        "title": "jj internals",
        "summary": "A source-linked architecture reference for the Jujutsu version control system.",
        "docs": jj_docs,
    },
    {
        "path": "/jj-dojo",
        "name": "jj-dojo",
        "title": "jj-dojo internals",
        "summary": "How Jujutsu Dojo, the VS Code extension for jj, is built.",
        "docs": jj_dojo_docs,
    },
    {
        "path": "/jj-vfs-poc",
        "name": "jj VFS",
        "title": "jj VFS internals",
        "summary": "How jj-vfs-poc serves a jj repository as a read-only FUSE file system.",
        "docs": jj_vfs_docs,
    },
    {
        "path": "/jj-server",
        "name": "jj-server",
        "title": "jj-server internals",
        "summary": "How jj-server stores a jj repository behind a gRPC server.",
        "docs": jj_server_docs,
    },
]

# The sections under "Useful references", with the pages worth opening first in each.
REFERENCES = [
    {
        "path": "/leetcode",
        "name": "LeetCode patterns",
        "note": "Every interview pattern",
        "pages": ["hash-maps-and-sets", "two-pointers", "binary-search", "tree-dfs", "graph-traversal", "dp-fundamentals"],
    },
    {
        "path": "/ml-models",
        "name": "ML models",
        "note": "From math to serving",
        "pages": ["backpropagation", "attention", "transformer", "diffusion-models", "distributed-training", "quantization"],
    },
    {
        "path": "/jj",
        "name": "jj internals",
        "note": "How Jujutsu works",
        "pages": ["storage", "commits", "working-copy", "operations", "conflicts", "revsets"],
    },
    {
        "path": "/jj-dojo",
        "name": "jj-dojo",
        "note": "jj inside VS Code",
        "pages": ["activation", "graph-protocol", "graph-webview", "merge-conflicts"],
    },
    {
        "path": "/jj-vfs-poc",
        "name": "jj VFS",
        "note": "A repo as a file system",
        "pages": ["mounting", "fuse", "inodes", "commit-trees"],
    },
    {
        "path": "/jj-server",
        "name": "jj-server",
        "note": "A jj repo over gRPC",
        "pages": ["protobufs", "client-backend", "server", "storage"],
    },
]
REFERENCE_PATHS = {reference["path"] for reference in REFERENCES}

STANDALONE_PAGES = [
    {"path": "/", "title": "Rayaq Siddiqui", "summary": "Who I am, the blog, projects and useful references."},
    {"path": "/resume", "title": "Resume", "summary": "Experience, projects, education and skills."},
    {"path": "/blog", "title": "Blog", "summary": "Posts by Rayaq Siddiqui."},
    {
        "path": "/weather",
        "title": "Weather",
        "summary": "A chalk map of the weather now in 100 cities around the world.",
    },
    {
        "path": "/references",
        "title": "Useful references",
        "summary": "LeetCode patterns, ML models and how jj works inside, each explained page by page.",
    },
]


PAGES_WITH_ICONS = {section["path"] for section in SECTIONS} | {"/resume", "/weather", "/blog", "/references"}
PAGES_WITH_PREVIEWS = {"/cloudmesh", "/rml", "/leetcode", "/ml-models", "/jj", "/jj-dojo", "/jj-vfs-poc"}


def icon_for(path):
    root = path.strip("/").split("/")[0]
    return f"icons/{root}.svg" if f"/{root}" in PAGES_WITH_ICONS else "icons/site.svg"


def preview_for(path):
    root = path.strip("/").split("/")[0]
    return f"previews/{root}.png" if f"/{root}" in PAGES_WITH_PREVIEWS else "og.png"


def _build_entries():
    entries = [{**page, "section": "Site"} for page in STANDALONE_PAGES]
    for section in SECTIONS:
        entries.append(
            {
                "path": section["path"],
                "title": section["title"],
                "summary": section["summary"],
                "section": "Section",
            }
        )
        entries.extend(
            {
                "path": f"{section['path']}/{page['slug']}",
                "title": page["title"],
                "summary": page["summary"],
                "section": section["title"],
            }
            for page in section["docs"].ready_pages()
        )
    entries.extend(
        {
            "path": city["path"],
            "title": f"{city['name']} weather",
            "summary": f"Weather now and this week in {city['name']}, {city['place']}.",
            "section": "Weather",
        }
        for city in weather_cities.CITIES
    )
    return entries


ENTRIES = _build_entries()


def references_with_pages():
    """Return REFERENCES with each page slug replaced by that page's title and path."""
    titles = {entry["path"]: entry["title"] for entry in ENTRIES}
    return [
        {
            **reference,
            "pages": [
                {"path": path, "title": titles[path]}
                for path in (f"{reference['path']}/{slug}" for slug in reference["pages"])
            ],
        }
        for reference in REFERENCES
    ]


def corrected_path(path, extra_paths=()):
    """Return the page meant by a path with stray capitals or a slash at the end, or None.

    Only a page that exists is ever returned, so the answer is safe to redirect to.
    """
    tidy = path.rstrip("/").lower()
    known = tidy in {entry["path"] for entry in ENTRIES} or tidy in extra_paths
    return tidy if known and tidy != path else None


def absolute_url(path):
    return BASE_URL + path


def preferred_url(url):
    """Return the same page without www, or None when the URL is fine as it is."""
    parts = urlsplit(url)
    if parts.hostname != WWW_HOST:
        return None
    return parts._replace(scheme="https", netloc=urlsplit(BASE_URL).netloc).geturl()
