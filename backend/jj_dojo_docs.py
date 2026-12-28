import reference_docs

UPSTREAM = {
    "repo": "https://github.com/jj-vcs/jj-dojo",
    "commit": "c2f3f94a2fe2dc84bec320836e7b03c1fb34ed92",
    "commit_date": "2026-12-17",
    "version": "0.0.1",
    "analyzed_on": "2026-12-24",
}

PAGES = [
    {
        "slug": "activation",
        "title": "Activation and wiring",
        "summary": "What the extension contributes to VS Code, what happens when it activates, and how logging and errors are set up.",
        "sources": ["package.json", "src/extension.ts", "src/ui/ui.ts", "src/logging/", "src/error/"],
        "ready": True,
    },
    {
        "slug": "graph-protocol",
        "title": "The graph webview protocol",
        "summary": "Every type and method in the contract between the extension host and the commit graph webview.",
        "sources": [
            "src/ui/commit_graph/api/",
            "src/ui/commit_graph_provider/",
            "src/ui/commit_graph/webview_module.ts",
        ],
        "ready": True,
    },
    {
        "slug": "graph-layout",
        "title": "Commit graph layout",
        "summary": "How commits become lanes, edges, glyphs and rows: the preprocessing pipeline, drawing, ranges and focus mode.",
        "sources": ["src/ui/commit_graph/algorithms/"],
        "ready": True,
    },
    {
        "slug": "graph-webview",
        "title": "The graph webview UI",
        "summary": "The component tree of the commit graph webview, from the app shell down to rows, chips, search and drag and drop.",
        "sources": ["src/ui/commit_graph/components/", "src/ui/commit_graph/utils/"],
        "ready": True,
    },
    {
        "slug": "merge-conflicts",
        "title": "Merge conflict support",
        "summary": "How conflict markers are parsed, tracked, decorated and resolved in the editor.",
        "sources": ["src/ui/merge_conflict/"],
        "ready": True,
    },
    {
        "slug": "icon-theme",
        "title": "Icon theme service",
        "summary": "How the active file-icon theme is found, parsed and served to webviews.",
        "sources": ["src/ui/icon_theme_service/"],
        "ready": True,
    },
    {
        "slug": "build-and-test",
        "title": "Build, test and packaging",
        "summary": "The Bazel build, the test setup with its fake VS Code API, and CI.",
        "sources": [
            "BUILD.bazel",
            "MODULE.bazel",
            "tools/bazel/",
            "spec/support/jasmine.json",
            "src/testing/",
            ".github/workflows/",
        ],
        "ready": True,
    },
    {
        "slug": "roadmap",
        "title": "Externalization plan",
        "summary": "The planned UI, API and client layers from the upstream design notes, and what has landed so far.",
        "sources": [
            "docs/intro.md",
            "docs/resources/architecture.svg",
            "src/api/",
            "src/client/",
            "src/state/",
            "src/ui/file_system_providers/",
            "src/file_system_watcher/",
        ],
        "ready": True,
    },
    {
        "slug": "utils",
        "title": "Shared utilities",
        "summary": "The small shared helpers the rest of the extension builds on.",
        "sources": ["src/utils/"],
        "ready": True,
    },
]

PROTOCOL_TYPES = [
    "Commit",
    "IconButton",
    "ChipColors",
    "VSCodeCommand",
    "CommitMetadataTextStyle",
    "CommitGraphOptions",
    "RenderMode",
    "CalloutType",
    "Callout",
    "TopBarButton",
    "WebviewState",
    "WebviewOptions",
    "CommitGraphState",
    "Chip",
    "SplitChip",
    "File",
    "CommitNode",
    "CommitChildNode",
    "TileGroup",
    "InsertAction",
    "Tile",
    "Line",
    "LineType",
    "CommitRowType",
]

def source_url(path, start=None, end=None):
    return reference_docs.pinned(f"{UPSTREAM['repo']}/blob/{UPSTREAM['commit']}/{path}", start, end)


def ready_pages():
    return reference_docs.ready(PAGES)


def find_page(slug):
    return reference_docs.find(PAGES, slug)


def render(slug, render_template):
    return reference_docs.render(
        "jj_dojo",
        PAGES,
        slug,
        render_template,
        upstream=UPSTREAM,
        src=source_url,
        protocol_types=PROTOCOL_TYPES,
    )
