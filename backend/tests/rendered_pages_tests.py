import pytest

import app as app_module
import compression
import jj_docs
import rendered_pages


@pytest.fixture(autouse=True)
def empty_cache():
    rendered_pages.clear()
    yield
    rendered_pages.clear()


def get_page(key, build):
    page = rendered_pages.get_gzipped(key, build)
    return page and compression.decompress(page)


def test_builds_once_and_reuses_the_result():
    calls = []

    def build():
        calls.append(1)
        return "<html>page</html>"

    assert get_page(("jj", "fix"), build) == b"<html>page</html>"
    assert get_page(("jj", "fix"), build) == b"<html>page</html>"
    assert len(calls) == 1


def test_does_not_cache_missing_pages():
    calls = []

    def build():
        calls.append(1)
        return None

    assert get_page(("jj", "not-a-page"), build) is None
    assert get_page(("jj", "not-a-page"), build) is None
    assert len(calls) == 2
    assert rendered_pages._pages == {}


def test_keys_are_independent():
    get_page(("jj", None), lambda: "jj index")
    get_page(("jj-dojo", None), lambda: "dojo index")
    assert get_page(("jj", None), lambda: "other") == b"jj index"
    assert get_page(("jj-dojo", None), lambda: "other") == b"dojo index"


def test_keeps_pages_as_gzipped_utf8():
    html = get_page(("jj", "fix"), lambda: "<p>a → b · ✓</p>")
    assert html == "<p>a → b · ✓</p>".encode("utf-8")
    assert compression.decompress(rendered_pages._pages[("jj", "fix")]) == html


def test_cached_response_matches_a_fresh_render():
    with app_module.app.test_request_context("/jj/fix"):
        fresh = jj_docs.render("fix", app_module.render_template).encode("utf-8")
    client = app_module.app.test_client()
    first = client.get("/jj/fix")
    second = client.get("/jj/fix")
    assert first.data == second.data == fresh
    assert first.headers["Content-Type"] == "text/html; charset=utf-8"
    assert first.headers["Content-Length"] == str(len(fresh))
    assert "Content-Encoding" not in first.headers
    assert "Accept-Encoding" in first.headers["Vary"]


def test_cached_page_is_sent_gzipped_when_accepted():
    client = app_module.app.test_client()
    plain = client.get("/jj/fix").data
    response = client.get("/jj/fix", headers={"Accept-Encoding": "gzip, br"})
    assert response.headers["Content-Encoding"] == "gzip"
    assert "Accept-Encoding" in response.headers["Vary"]
    assert response.headers["Content-Length"] == str(len(response.data))
    assert len(response.data) < len(plain) / 2
    assert compression.decompress(response.data) == plain


def test_jj_route_renders_each_page_once(monkeypatch):
    real_render = jj_docs.render
    calls = []

    def counting_render(slug, render_template):
        calls.append(slug)
        return real_render(slug, render_template)

    monkeypatch.setattr(jj_docs, "render", counting_render)
    client = app_module.app.test_client()
    first = client.get("/jj/fix")
    second = client.get("/jj/fix")

    assert first.status_code == second.status_code == 200
    assert first.data == second.data
    assert calls == ["fix"]


def test_unknown_slugs_still_404_on_every_request():
    client = app_module.app.test_client()
    assert client.get("/jj/not-a-page").status_code == 404
    assert client.get("/jj/not-a-page").status_code == 404
    assert rendered_pages._pages == {}
