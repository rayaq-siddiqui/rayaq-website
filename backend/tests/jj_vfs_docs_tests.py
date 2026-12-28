import re

import app as app_module
import jj_vfs_docs


def test_fuse_ops_are_unique_method_names():
    assert len(jj_vfs_docs.FUSE_OPS) == len(set(jj_vfs_docs.FUSE_OPS))
    for name in jj_vfs_docs.FUSE_OPS:
        assert re.fullmatch(r"[a-z_]+", name)


def test_jj_lib_url_is_pinned_to_the_crate_version():
    tag = f"v{jj_vfs_docs.UPSTREAM['jj_lib_version']}"
    base = f"https://github.com/jj-vcs/jj/blob/{tag}/lib/src/store.rs"

    assert jj_vfs_docs.jj_lib_url("lib/src/store.rs") == base
    assert jj_vfs_docs.jj_lib_url("lib/src/store.rs", 5, 8) == f"{base}#L5-L8"


def test_fuse_page_names_every_fuse_op():
    if jj_vfs_docs.find_page("fuse") is None:
        return
    client = app_module.app.test_client()

    body = client.get("/jj-vfs-poc/fuse").get_data(as_text=True)

    for name in jj_vfs_docs.FUSE_OPS:
        assert f"<code>{name}</code>" in body, name


def test_namespace_covers_every_required_section_with_diagrams():
    if jj_vfs_docs.find_page("namespace") is None:
        return
    client = app_module.app.test_client()

    body = client.get("/jj-vfs-poc/namespace").get_data(as_text=True)

    for anchor in ["tree", "path-resolution", "directory-types", "snapshot", "worked-example", "limitations"]:
        assert f'<h2 id="{anchor}">' in body, anchor
    assert body.count("<svg viewBox") >= 2


def test_index_has_the_architecture_diagram():
    client = app_module.app.test_client()

    body = client.get("/jj-vfs-poc").get_data(as_text=True)

    assert 'role="img"' in body
    assert '<title id="vfs-arch-title">' in body
    assert '<desc id="vfs-arch-desc">' in body
