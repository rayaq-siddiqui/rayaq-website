import reference_docs

UPSTREAM = {
    "repo": "https://github.com/jj-vcs/jj-vfs-poc",
    "commit": "d5dfe24935af9a879ff35de2ec76052bdb7d43b4",
    "commit_date": "2026-12-23",
    "version": "0.1.0",
    "jj_lib_version": "0.48.0",
    "analyzed_on": "2026-12-28",
}

JJ_REPO = "https://github.com/jj-vcs/jj"

PAGES = [
    {
        "slug": "mounting",
        "title": "Starting and mounting",
        "summary": "What jjfsd does from main() to a live mount: arguments, tracing, mount options, the tokio runtime, loading the repo, and unmounting.",
        "sources": ["crates/jjfsd-prototype/src/main.rs"],
        "ready": True,
    },
    {
        "slug": "fuse",
        "title": "The FUSE adapter",
        "summary": "JjFuse: every FUSE operation it answers, how each maps onto the virtual file system, the async bridge, attributes and errno mapping.",
        "sources": [
            "crates/jjfsd-prototype/src/fuse.rs",
            "crates/jjfsd-prototype/src/jj_error.rs",
        ],
        "ready": True,
    },
    {
        "slug": "inodes",
        "title": "Inodes",
        "summary": "How InodeMap hands out inode numbers, maps them to paths and back, and what it never forgets.",
        "sources": ["crates/jjfsd-prototype/src/inode_map.rs"],
        "ready": True,
    },
    {
        "slug": "vfs-layer",
        "title": "The virtual file layer",
        "summary": "The VirtualFilesystem, VirtualFile and PathMapper traits, PathMappedVfs, and how reads are served from async streams.",
        "sources": [
            "crates/jjfsd-prototype/src/vfs.rs",
            "crates/jjfsd-prototype/src/virtual_file.rs",
            "crates/jjfsd-prototype/src/path_mapper.rs",
        ],
        "ready": True,
    },
    {
        "slug": "namespace",
        "title": "The mount's namespace",
        "summary": "What lives at each path of a mounted repository, how a path is resolved to a file, and which repo snapshot every lookup sees.",
        "sources": [
            "crates/jjfsd-prototype/src/path_mapper_all_commits.rs",
            "crates/jjfsd-prototype/src/static_directory.rs",
            "crates/jjfsd-prototype/src/commits_directory.rs",
            "crates/jjfsd-prototype/src/workspaces_directory.rs",
        ],
        "ready": True,
    },
    {
        "slug": "commit-trees",
        "title": "Commits as directory trees",
        "summary": "How a commit's tree becomes directories, files and symlinks, how conflicts and other value kinds are shown, and how content is streamed.",
        "sources": ["crates/jjfsd-prototype/src/commit_tree_file.rs"],
        "ready": True,
    },
    {
        "slug": "core-vfs",
        "title": "The core VFS layer (in progress)",
        "summary": "The transport-agnostic FileBackend and SymlinkBackend traits, their shared types and errno mapping, and the inode, locking, directory and FUSE layers of the writable core.",
        "sources": ["crates/core_vfs_reimpl/src/"],
        "ready": True,
    },
    {
        "slug": "testing",
        "title": "Tests and CI",
        "summary": "The test helpers, the unit tests per module, the mounted integration test, and the CI workflow.",
        "sources": [
            "crates/jjfsd-prototype/src/test_helpers.rs",
            "crates/jjfsd-prototype/tests/",
            ".github/workflows/",
            "rustfmt.toml",
        ],
        "ready": True,
    },
]

FUSE_OPS = [
    "init",
    "lookup",
    "getattr",
    "read",
    "readdir",
    "readlink",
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
        "jj_vfs",
        PAGES,
        slug,
        render_template,
        upstream=UPSTREAM,
        src=source_url,
        jj_lib=jj_lib_url,
        fuse_ops=FUSE_OPS,
    )
