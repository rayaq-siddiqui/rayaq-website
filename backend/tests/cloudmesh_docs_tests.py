import re

import pytest
from markupsafe import escape

import app as app_module
import cloudmesh_docs
import site_index


def all_urls():
    return ["/cloudmesh"] + [f"/cloudmesh/{page['slug']}" for page in cloudmesh_docs.ready_pages()]


def get(url):
    response = app_module.app.test_client().get(url)
    assert response.status_code == 200, url
    return response.get_data(as_text=True)


@pytest.mark.parametrize("name", ["CloudMesh", "DistributedML", "PeerToPeer"])
def test_each_repository_belongs_to_the_team(name):
    upstream = cloudmesh_docs.UPSTREAMS[name]
    assert upstream["repo"] == f"https://github.com/DCP-CloudMesh/{name}"


def test_registry_entries_name_a_group_and_repository():
    for page in cloudmesh_docs.PAGES:
        assert page["group"] in cloudmesh_docs.GROUPS
        assert all(source.split(":")[0] in cloudmesh_docs.UPSTREAMS for source in page["sources"])


def test_pages_are_listed_in_group_order():
    order = [cloudmesh_docs.GROUPS.index(page["group"]) for page in cloudmesh_docs.PAGES]
    assert order == sorted(order)


def test_every_page_is_finished():
    assert cloudmesh_docs.ready_pages() == cloudmesh_docs.PAGES


def test_link_helpers_pin_to_the_commit():
    upstream = cloudmesh_docs.UPSTREAMS["CloudMesh"]
    blob = f"{upstream['repo']}/blob/{upstream['commit']}"
    assert cloudmesh_docs.source_url("CloudMesh", "main.cpp") == f"{blob}/main.cpp"
    assert cloudmesh_docs.source_url("CloudMesh", "main.cpp", 3) == f"{blob}/main.cpp#L3"
    assert cloudmesh_docs.source_url("CloudMesh", "main.cpp", 3, 3) == f"{blob}/main.cpp#L3"
    assert cloudmesh_docs.source_url("CloudMesh", "main.cpp", 3, 9) == f"{blob}/main.cpp#L3-L9"
    assert cloudmesh_docs.source_url("CloudMesh", "docs/Final Report.pdf") == f"{blob}/docs/Final%20Report.pdf"
    assert cloudmesh_docs.tree_url("CloudMesh") == f"{upstream['repo']}/tree/{upstream['commit']}"
    assert cloudmesh_docs.tree_url("CloudMesh", "ml") == f"{upstream['repo']}/tree/{upstream['commit']}/ml"


def test_only_ready_pages_are_found_and_linked(monkeypatch):
    draft = {**cloudmesh_docs.PAGES[0], "slug": "draft", "ready": False}
    monkeypatch.setattr(cloudmesh_docs, "PAGES", [*cloudmesh_docs.PAGES, draft])
    assert cloudmesh_docs.find_page("draft") is None
    assert cloudmesh_docs.page_link("draft", "a & b") == "a &amp; b"
    assert cloudmesh_docs.page_link("results", "a & b", "#x") == '<a href="/cloudmesh/results#x">a &amp; b</a>'
    assert app_module.app.test_client().get("/cloudmesh/draft").status_code == 404


@pytest.mark.parametrize("url", all_urls())
def test_every_page_says_there_is_no_license(url):
    html = get(url)
    assert "None of the three has a license file." in html


@pytest.mark.parametrize("url", all_urls())
def test_diagrams_are_described(url):
    for svg in re.findall(r"<svg viewBox.*?</svg>", get(url), re.S):
        labels = re.search(r'role="img" aria-labelledby="(\S+) (\S+)"', svg)
        assert labels, url
        assert f'<title id="{labels[1]}">' in svg
        assert f'<desc id="{labels[2]}">' in svg


def test_overview_leads_to_github_and_lists_every_page():
    html = get("/cloudmesh")
    header = html[html.index('class="jj-header cm-board"'):html.index("</header>", html.index("cm-board"))]
    assert 'href="https://github.com/DCP-CloudMesh/CloudMesh"' in header
    assert 'aria-labelledby="cm-system-title cm-system-desc"' in html
    for page in cloudmesh_docs.PAGES:
        assert str(escape(page["title"])) in html
        assert str(escape(page["summary"])) in html


def test_distributedml_is_a_subpage_with_its_own_github_link_and_icon():
    html = get("/cloudmesh/distributedml")
    assert 'href="https://github.com/DCP-CloudMesh/DistributedML"' in html
    assert "icons/distributedml.svg" in html
    assert "/distributedml" not in [section["path"] for section in site_index.SECTIONS]


@pytest.mark.parametrize("highlight", cloudmesh_docs.HIGHLIGHTS, ids=lambda item: item["value"])
def test_highlights_repeat_what_their_page_says(highlight):
    page = " ".join(get(f"/cloudmesh/{highlight['page']}").split())
    assert highlight["evidence"] in page
    assert f'id="{highlight["anchor"][1:]}"' in page
    assert f"<strong>{highlight['value']}</strong>" in get("/cloudmesh")


def test_highlight_charts_match_the_measurements():
    results = {run["name"]: run for run in cloudmesh_docs.RESULTS}
    time, accuracy, split = [dict(item["chart"]["bars"]) for item in cloudmesh_docs.HIGHLIGHTS]
    for name in ("CloudMesh", "One machine"):
        assert time[name] == results[name]["minutes"]
        assert accuracy[name] == round(results[name]["accuracy"], 1)
    means = [sum(column) / len(column) for column in zip(*cloudmesh_docs.SHUFFLE_RUNS)]
    assert len(cloudmesh_docs.SHUFFLE_RUNS) == 10
    assert [split["One model"], split["Split in five"]] == [round(mean, 1) for mean in means]
    assert cloudmesh_docs.HIGHLIGHTS[2]["value"] == f"{means[0] - means[1]:.1f} points"


def test_home_figure_matches_the_measurements():
    html = get("/")
    results = {run["name"]: run for run in cloudmesh_docs.RESULTS}
    assert f"<strong>{results['CloudMesh']['minutes']} min</strong>" in html
    assert f"vs {results['One machine']['minutes']} min on one machine" in html
