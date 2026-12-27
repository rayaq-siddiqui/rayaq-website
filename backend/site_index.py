import jj_cloud_docs
import jj_docs
import jj_dojo_docs
import jj_vfs_docs
import leetcode_docs
import ml_models_docs
import rml_docs

BASE_URL = "https://rayaq.ca"

SECTIONS = [
    {
        "path": "/rml",
        "title": "rml",
        "summary": "A machine learning library and CPU inference stack written from scratch in C++20.",
        "docs": rml_docs,
    },
    {
        "path": "/leetcode",
        "title": "LeetCode patterns",
        "summary": "Every algorithmic pattern behind Blind 75, Grind 169, NeetCode 150 and NeetCode 250.",
        "docs": leetcode_docs,
    },
    {
        "path": "/ml-models",
        "title": "ML models",
        "summary": "Machine learning from the math to training and serving systems.",
        "docs": ml_models_docs,
    },
    {
        "path": "/jj",
        "title": "jj internals",
        "summary": "A source-linked architecture reference for the Jujutsu version control system.",
        "docs": jj_docs,
    },
    {
        "path": "/jj-dojo",
        "title": "jj-dojo internals",
        "summary": "How Jujutsu Dojo, the VS Code extension for jj, is built.",
        "docs": jj_dojo_docs,
    },
    {
        "path": "/jj-vfs-poc",
        "title": "jj VFS internals",
        "summary": "How jj-vfs-poc serves a jj repository as a read-only FUSE file system.",
        "docs": jj_vfs_docs,
    },
    {
        "path": "/jj-commit-cloud-poc",
        "title": "jj Commit Cloud internals",
        "summary": "How jj-commit-cloud-poc stores a jj repository behind a gRPC server.",
        "docs": jj_cloud_docs,
    },
]

STANDALONE_PAGES = [
    {"path": "/", "title": "Rayaq Siddiqui", "summary": "About me and fun projects."},
    {"path": "/resume", "title": "Resume", "summary": "Experience, projects, education and skills."},
    {
        "path": "/weather",
        "title": "Weather",
        "summary": "Live conditions and hourly forecasts for San Francisco, Cambridge, San Jose and Toronto.",
    },
]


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
    return entries


ENTRIES = _build_entries()


def absolute_url(path):
    return BASE_URL + path
