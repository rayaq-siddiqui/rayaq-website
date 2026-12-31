"""Checks every reference section must pass. What only one section has is tested in its own file."""

import functools
import re
from datetime import date
from html import unescape

import pytest

import app as app_module
import reference_docs
import site_index

SECTIONS = [pytest.param(section, id=section["path"][1:]) for section in site_index.SECTIONS]
URLS = [
    pytest.param(section, path, id=path[1:])
    for section in site_index.SECTIONS
    for path in [section["path"]]
    + [f"{section['path']}/{page['slug']}" for page in reference_docs.ready(section["docs"].PAGES)]
]


@functools.lru_cache(maxsize=None)
def get(url):
    return app_module.app.test_client().get(url)


@functools.lru_cache(maxsize=None)
def anchors(url):
    return set(re.findall(r'\bid="([^"]+)"', get(url).get_data(as_text=True)))


def pins(docs, url=""):
    """The commits a section describes. An rml page that hasn't caught up yet has its own "pin"."""
    if hasattr(docs, "PINS"):
        return list(docs.PINS.values())
    if hasattr(docs, "UPSTREAMS"):
        return list(docs.UPSTREAMS.values())
    if not hasattr(docs, "UPSTREAM"):
        return []
    page = reference_docs.find(docs.PAGES, url.rsplit("/", 1)[-1]) or {}
    return [{**docs.UPSTREAM, **page.get("pin", {})}]


def allowed_versions(docs, url):
    versions = {pin["repo"]: pin["commit"] for pin in pins(docs, url)}
    for pin in pins(docs, url):
        if "jj_lib_version" in pin:
            versions["https://github.com/jj-vcs/jj"] = f"v{pin['jj_lib_version']}"
    return versions


@pytest.mark.parametrize("section", SECTIONS)
def test_pins_are_full_commits_with_dates(section):
    for pin in pins(section["docs"]):
        assert re.fullmatch(r"[0-9a-f]{40}", pin["commit"])
        assert re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+", pin["repo"])
        for field in ("commit_date", "analyzed_on"):
            date.fromisoformat(pin.get(field, "2026-01-01"))
        for field in ("version", "jj_lib_version"):
            assert re.fullmatch(r"\d+\.\d+\.\d+", pin.get(field, "0.0.0"))


@pytest.mark.parametrize("section", SECTIONS)
def test_registry_entries_are_complete_and_unique(section):
    pages = section["docs"].PAGES
    assert len({page["slug"] for page in pages}) == len(pages)
    for page in pages:
        assert re.fullmatch(r"[a-z][a-z0-9-]*", page["slug"])
        assert page["title"].strip() and page["summary"].strip(), page["slug"]
        assert page.get("sources", True), page["slug"]


@pytest.mark.parametrize("section", SECTIONS)
def test_index_lists_every_page_and_links_the_ready_ones(section):
    html = unescape(get(section["path"]).get_data(as_text=True))
    for page in section["docs"].PAGES:
        name = f"jj {page['command']}" if "command" in page else page["title"]
        assert name in html, page["slug"]
        assert (f'href="{section["path"]}/{page["slug"]}"' in html) == page["ready"], page["slug"]


@pytest.mark.parametrize("section", SECTIONS)
def test_only_ready_pages_are_served(section, monkeypatch):
    client = app_module.app.test_client()
    assert client.get(f"{section['path']}/not-a-real-page").status_code == 404

    first, *others = section["docs"].PAGES
    monkeypatch.setattr(section["docs"], "PAGES", [{**first, "ready": False}, *others])
    assert section["docs"].render(first["slug"], None) is None


@pytest.mark.parametrize("section, url", URLS)
def test_page_loads_with_a_title_and_its_pins(section, url):
    response = get(url)
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "<h1" in html
    for pin in pins(section["docs"], url):
        assert pin["commit"][:12] in html
        assert pin.get("license", "") in html and pin.get("tag", "") in html


@pytest.mark.parametrize("section, url", URLS)
def test_source_links_are_pinned(section, url):
    versions = allowed_versions(section["docs"], url)
    plan = getattr(section["docs"], "PLAN", {})
    for repo, version in re.findall(
        r'href="(https://github\.com/[^/"]+/[^/"]+)/(?:blob|tree)/([^/"#]+)', get(url).get_data(as_text=True)
    ):
        if (repo, version) == (plan.get("repo"), plan.get("commit")):
            continue
        assert version == versions.get(repo, version), (repo, version)
        assert repo in versions or re.fullmatch(r"[0-9a-f]{40}", version), (repo, version)


@pytest.mark.parametrize("section, url", URLS)
def test_links_within_the_site_resolve(section, url):
    links = re.findall(r'href="(/[^"#?]*)?(?:\?[^"#]*)?(?:#([^"]+))?"', get(url).get_data(as_text=True))
    for path, anchor in set(links):
        target = path or url
        if target.startswith("/static/"):
            continue
        assert get(target).status_code == 200, target
        assert not anchor or anchor in anchors(target), (target, anchor)


def test_links_can_point_at_lines():
    assert reference_docs.pinned("u") == "u"
    assert reference_docs.pinned("u", 3) == "u#L3"
    assert reference_docs.pinned("u", 3, 9) == "u#L3-L9"
    assert reference_docs.pinned("u", 10, 10) == "u#L10"


def test_table_of_contents_reads_h2_and_h3_with_ids():
    html = '<h2 id="a">One <code>x</code></h2><h3 id="b" class="c">Two &amp; 3</h3><h2>skipped</h2><h4 id="d">no</h4>'
    assert reference_docs.table_of_contents(html) == [
        {"level": 2, "id": "a", "text": "One x"},
        {"level": 3, "id": "b", "text": "Two & 3"},
    ]
