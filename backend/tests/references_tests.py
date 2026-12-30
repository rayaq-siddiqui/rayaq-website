import re

import pytest

import app as app_module
import site_index


@pytest.fixture
def client():
    return app_module.app.test_client()


def breadcrumb(client, path):
    body = client.get(path).get_data(as_text=True)
    found = re.search(r'<p class="jj-breadcrumb.*?</p>', body, re.S)
    return re.findall(r'<a href="([^"]+)"', found.group()) if found else []


def test_every_section_is_a_reference_except_the_projects():
    sections = {section["path"] for section in site_index.SECTIONS}
    assert sections - site_index.REFERENCE_PATHS == {"/cloudmesh", "/rml"}


def test_references_page_links_to_every_section_and_its_main_pages(client):
    body = client.get("/references").get_data(as_text=True)
    for reference in site_index.references_with_pages():
        for path in [reference["path"], *(page["path"] for page in reference["pages"])]:
            assert f'href="{path}"' in body
            assert client.get(path).status_code == 200


@pytest.mark.parametrize("path, trail", [
    ("/jj/storage", ["/references", "/jj", "/jj/storage"]),
    ("/jj-server", ["/references", "/jj-server"]),
    ("/leetcode/two-pointers", ["/references", "/leetcode", "/leetcode#area-", "/leetcode/two-pointers"]),
    ("/rml/benchmarks", ["/rml", "/rml/benchmarks"]),
])
def test_breadcrumb_leads_back_to_the_references(client, path, trail):
    assert [re.sub(r"#area-.*", "#area-", link) for link in breadcrumb(client, path)] == trail


@pytest.mark.parametrize("path, target", [
    ("/resume/", "/resume"),
    ("/Resume", "/resume"),
    ("/JJ/", "/jj"),
    ("/jj/Storage/", "/jj/storage"),
    ("/weather/Karachi", "/weather/karachi"),
    ("/references/", "/references"),
    ("/search/?q=a%20b", "/search?q=a%20b"),
    ("/cv", "/resume"),
    ("/CV/", "/cv"),
])
def test_near_misses_move_to_the_page(client, path, target):
    response = client.get(path)
    assert response.status_code == 301
    assert response.headers["Location"] == target


def test_projects_opens_that_part_of_the_homepage(client):
    assert client.get("/projects").headers["Location"] == "/#projects"
    assert 'id="projects"' in client.get("/").get_data(as_text=True)


@pytest.mark.parametrize("path", ["/missing/", "/Missing", "/jj/nope/", "/blog/Admin", "/FAMILY-CLOCK-APP/"])
def test_unknown_pages_are_still_not_found(client, path):
    response = client.get(path)
    assert response.status_code == 404
    assert "Location" not in response.headers


def test_family_clock_keeps_its_address(client):
    assert client.get("/family-clock-app/").status_code == 200


@pytest.mark.parametrize("path", ["//example.com/", "//example.com/jj", "//JJ/", "/\\\\example.com/"])
def test_correction_never_leaves_the_site(path):
    assert site_index.corrected_path(path) is None
