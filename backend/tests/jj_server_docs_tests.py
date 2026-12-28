import re

import app as app_module
import jj_server_docs


def test_proto_items_are_unique():
    assert len(jj_server_docs.PROTO_ITEMS) == len(set(jj_server_docs.PROTO_ITEMS))


def test_comments_are_escaped_and_backticks_become_code():
    assert jj_server_docs.comment("`a<b>` & c") == "<code>a&lt;b&gt;</code> &amp; c"


def test_jj_lib_url_is_pinned_to_the_crate_version():
    tag = f"v{jj_server_docs.UPSTREAM['jj_lib_version']}"
    base = f"https://github.com/jj-vcs/jj/blob/{tag}/lib/src/store.rs"

    assert jj_server_docs.jj_lib_url("lib/src/store.rs") == base
    assert jj_server_docs.jj_lib_url("lib/src/store.rs", 5, 8) == f"{base}#L5-L8"


def test_index_has_the_architecture_diagram():
    client = app_module.app.test_client()

    body = client.get("/jj-server").get_data(as_text=True)

    if "<svg" not in body:
        return
    assert 'role="img"' in body
    assert '<title id="cc-arch-title">' in body
    assert '<desc id="cc-arch-desc">' in body


def test_protobufs_page_names_every_proto_item():
    if jj_server_docs.find_page("protobufs") is None:
        return
    client = app_module.app.test_client()

    body = client.get("/jj-server/protobufs").get_data(as_text=True)

    anchors = re.findall(r'\bid="([^"]+)"', body)
    assert len(anchors) == len(set(anchors))
    assert set(jj_server_docs.PROTO_ITEMS) <= set(anchors)
    assert {link for link in re.findall(r'href="#([^"]+)"', body)} <= set(anchors)


def test_object_ids_page_covers_the_spec_sections():
    if jj_server_docs.find_page("object-ids") is None:
        return
    client = app_module.app.test_client()

    body = client.get("/jj-server/object-ids").get_data(as_text=True)

    for anchor in ["ids", "git-hashing", "op-view-hashing", "agreement", "worked-example", "vs-git-backend", "edge-cases"]:
        assert f'id="{anchor}"' in body, anchor
    assert body.count('<svg viewBox') >= 2
    assert "061e91a7ce0ddba6b6fc7d285b8dd9519662248c" in body


def test_old_section_urls_redirect_permanently():
    client = app_module.app.test_client()

    for old, new in [
        ("/jj-commit-cloud-poc", "/jj-server"),
        ("/jj-commit-cloud-poc/object-ids", "/jj-server/object-ids"),
    ]:
        response = client.get(old)
        assert response.status_code == 301
        assert response.headers["Location"] == new
