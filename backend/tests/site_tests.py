import re
import xml.etree.ElementTree as ElementTree
from pathlib import Path

import pytest

import app as app_module
import compression
import jj_docs
import reference_docs
import rml_docs
import site_index
import site_search
import weather_cities

SECTION_PATHS = [section["path"] for section in site_index.SECTIONS]
META_PATHS = ["/", "/resume", "/weather", "/weather/karachi", "/search", "/references", *SECTION_PATHS, "/jj/fix", "/rml/benchmarks"]


@pytest.fixture
def client():
    return app_module.app.test_client()


STATIC = Path(app_module.app.static_folder)


def test_sitemap_lists_every_page_once(client):
    response = client.get("/sitemap.xml")
    assert response.mimetype == "application/xml"
    namespace = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    urls = [node.text for node in ElementTree.fromstring(response.data).iter(f"{namespace}loc")]
    assert len(urls) == len(set(urls))
    for path in ["/", "/resume", "/weather", *SECTION_PATHS]:
        assert f"https://rayaq.ca{path}" in urls
    ready = sum(len(section["docs"].ready_pages()) for section in site_index.SECTIONS)
    cities = len(weather_cities.CITIES)
    assert len(urls) == ready + cities + len(site_index.SECTIONS) + len(site_index.STANDALONE_PAGES)


def test_every_section_and_standalone_page_in_the_index_exists(client):
    for path in ["/", "/resume", "/weather", *SECTION_PATHS]:
        assert client.get(path).status_code == 200


def test_robots_points_to_the_sitemap(client):
    response = client.get("/robots.txt")
    assert response.mimetype == "text/plain"
    assert "Sitemap: https://rayaq.ca/sitemap.xml" in response.get_data(as_text=True)


@pytest.mark.parametrize("path", META_PATHS)
def test_pages_describe_themselves_for_search_and_link_previews(client, path):
    html = client.get(path).get_data(as_text=True)
    assert html.count("<title>") == 1
    assert html.count('<meta name="description"') == 1
    assert '<meta name="description" content=""' not in html
    assert f'<link rel="canonical" href="https://rayaq.ca{path}" />' in html
    assert f'<meta property="og:url" content="https://rayaq.ca{path}" />' in html
    preview = site_index.preview_for(path)
    assert (STATIC / preview).is_file()
    assert f'<meta property="og:image" content="https://rayaq.ca/static/{preview}?v=' in html
    assert 'rel="icon"' in html


def test_weather_title_names_the_page(client):
    html = client.get("/weather").get_data(as_text=True)
    assert "<title>Weather — Rayaq Siddiqui</title>" in html
    assert "<h1>Weather</h1>" in html


def test_titles_say_what_a_page_is_about_out_of_context(client):
    assert "<title>Rayaq Siddiqui — Software Engineer</title>" in client.get("/").get_data(as_text=True)
    overview = client.get("/jj").get_data(as_text=True)
    assert "Jujutsu" in re.search(r"<title>(.*?)</title>", overview)[1]


def test_jj_command_pages_describe_more_than_the_upstream_one_liner(client):
    description = re.compile(r'<meta name="description" content="([^"]*)"')
    assert "inside Jujutsu" in description.search(client.get("/jj/workspace-list").get_data(as_text=True))[1]
    storage = next(page for page in jj_docs.PAGES if page["slug"] == "storage")
    assert description.search(client.get("/jj/storage").get_data(as_text=True))[1] == storage["summary"]


@pytest.mark.parametrize("name", ["chalk-icon.svg", "chalk-icon.png", "chalk-touch-icon.png", "og.png"])
def test_icon_and_preview_files_exist(client, name):
    assert client.get(f"/static/{name}").status_code == 200


@pytest.mark.parametrize("path", ["/", "/missing"])
def test_pages_link_the_chalkboard_icons(client, path):
    html = client.get(path).get_data(as_text=True)
    for name in ("chalk-icon.svg", "chalk-icon.png", "chalk-touch-icon.png"):
        assert f'href="/static/{name}?v=' in html


@pytest.mark.parametrize("path", sorted(site_index.PAGES_WITH_ICONS - {"/resume"}))
def test_section_pages_show_their_icon_in_the_header(client, path):
    main = client.get(path).get_data(as_text=True).split('id="main"')[1]
    assert f"/static/{site_index.icon_for(path)}" in main


@pytest.mark.parametrize("path", ["/favicon.ico", "/apple-touch-icon.png", "/apple-touch-icon-precomposed.png"])
def test_root_icon_paths_are_served(client, path):
    response = client.get(path)
    assert response.status_code == 200
    assert response.mimetype == "image/png"


def test_search_ranks_the_exact_title_first():
    assert site_search.search("rml")[0]["path"] == "/rml"
    assert site_search.search("resume")[0]["path"] == "/resume"


@pytest.mark.parametrize("query, path", [("sao paulo", "sao-paulo"), ("São Paulo", "sao-paulo"), ("bogota", "bogota")])
def test_search_ignores_accents(query, path):
    assert [entry["path"] for entry in site_search.search(query)] == [f"/weather/{path}"]


def test_search_needs_every_word_to_match():
    assert site_search.search("sliding window")
    assert site_search.search("sliding zzzz") == []


@pytest.mark.parametrize("query", ["", "   ", "!!!", "zzzzzz"])
def test_search_without_matches_is_empty(query):
    assert site_search.search(query) == []


def test_search_respects_the_limit():
    assert len(site_search.search("a", limit=5)) == 5


def test_search_page_escapes_the_query(client):
    html = client.get("/search?q=<script>alert(1)</script>").get_data(as_text=True)
    assert "<script>alert" not in html
    assert "&lt;script&gt;alert" in html


def test_search_page_lists_results_and_is_not_indexed(client):
    html = client.get("/search?q=benchmarks").get_data(as_text=True)
    assert 'href="/rml/benchmarks"' in html
    assert '<meta name="robots" content="noindex" />' in html


def test_empty_search_page_links_to_every_section(client):
    html = client.get("/search").get_data(as_text=True)
    for path in SECTION_PATHS:
        assert f'href="{path}"' in html


def test_search_json_returns_only_public_fields(client):
    results = client.get("/search.json?q=benchmarks").get_json()["results"]
    assert 0 < len(results) <= 8
    assert set(results[0]) == {"path", "title", "summary", "section"}


@pytest.mark.parametrize("path", ["/", *SECTION_PATHS])
def test_search_box_is_on_the_homepage_and_every_section(client, path):
    html = client.get(path).get_data(as_text=True)
    assert html.count('action="/search"') == 1
    assert "/static/search.js?v=" in html


@pytest.mark.parametrize("path", ["/nope", "/jj/not-a-page", "/static/nope.css"])
def test_not_found_page_links_back_to_the_sections(client, path):
    response = client.get(path)
    assert response.status_code == 404
    html = response.get_data(as_text=True)
    assert "Page not found" in html
    for section in SECTION_PATHS:
        assert f'href="{section}"' in html


@pytest.mark.parametrize("path", ["/", "/static/style.css", "/static/search.js", "/sitemap.xml", "/nope"])
def test_text_responses_are_gzipped_when_accepted(client, path):
    plain = client.get(path)
    assert "Content-Encoding" not in plain.headers
    zipped = client.get(path, headers={"Accept-Encoding": "gzip"})
    assert zipped.headers["Content-Encoding"] == "gzip"
    assert "Accept-Encoding" in zipped.headers["Vary"]
    assert int(zipped.headers["Content-Length"]) == len(zipped.data) < len(plain.data)
    assert compression.decompress(zipped.data) == plain.data


def test_gzip_refused_by_the_client_is_not_used(client):
    response = client.get("/static/style.css", headers={"Accept-Encoding": "gzip;q=0"})
    assert "Content-Encoding" not in response.headers


def test_small_and_binary_responses_are_left_alone(client):
    headers = {"Accept-Encoding": "gzip"}
    assert "Content-Encoding" not in client.get("/health", headers=headers).headers
    assert "Content-Encoding" not in client.get("/static/og.png", headers=headers).headers


def test_gzipped_static_file_revalidates(client):
    headers = {"Accept-Encoding": "gzip"}
    etag = client.get("/static/style.css", headers=headers).headers["ETag"]
    assert etag.startswith("W/")
    again = client.get("/static/style.css", headers={**headers, "If-None-Match": etag})
    assert again.status_code == 304
    assert again.data == b""


def test_partial_static_response_is_not_gzipped(client):
    headers = {"Accept-Encoding": "gzip", "Range": "bytes=0-999"}
    response = client.get("/static/style.css", headers=headers)
    assert response.status_code == 206
    assert "Content-Encoding" not in response.headers


def test_head_request_matches_get(client):
    headers = {"Accept-Encoding": "gzip"}
    head = client.head("/static/style.css", headers=headers)
    assert head.data == b""
    assert head.headers["Content-Length"] == client.get("/static/style.css", headers=headers).headers["Content-Length"]


@pytest.mark.parametrize("highlight", rml_docs.HIGHLIGHTS, ids=lambda highlight: highlight["value"])
def test_rml_highlights_match_the_page_they_link_to(client, highlight):
    page = client.get(f"/rml/{highlight['page']}").get_data(as_text=True)
    assert " ".join(highlight["evidence"].split()) in " ".join(page.split())
    if "anchor" in highlight:
        assert f'id="{highlight["anchor"][1:]}"' in page
    assert highlight["value"] in client.get("/rml").get_data(as_text=True)


def test_home_shows_only_the_headline_rml_highlight(client):
    html = client.get("/").get_data(as_text=True)
    headline, *others = rml_docs.HIGHLIGHTS
    assert headline["value"] in html
    assert headline["label"] in html
    assert not [highlight["value"] for highlight in others if highlight["value"] in html]


@pytest.mark.parametrize("highlight", rml_docs.HIGHLIGHTS, ids=lambda highlight: highlight["value"])
def test_rml_highlight_charts_agree_with_their_value(highlight):
    chart = highlight["chart"]
    if "won" in chart:
        assert highlight["value"] == f"{chart['won']} of {chart['total']}"
        return
    (_, ours), (_, theirs) = chart["bars"]
    assert ours / theirs == pytest.approx(float(highlight["value"].rstrip("×")), abs=0.02)


@pytest.mark.parametrize("path", sorted(site_index.PAGES_WITH_ICONS))
def test_every_listed_page_has_an_icon(client, path):
    assert client.get(f"/static/{site_index.icon_for(path)}").mimetype == "image/svg+xml"


@pytest.mark.parametrize("path", META_PATHS)
def test_every_static_file_a_page_asks_for_exists(client, path):
    html = client.get(path).get_data(as_text=True)
    files = set(re.findall(r'(?:href|src)="/static/([^"?#]+)', html))
    assert files
    assert not [name for name in files if not (STATIC / name).is_file()]


def test_every_section_has_its_own_icon():
    assert set(SECTION_PATHS) <= set(site_index.PAGES_WITH_ICONS)


def test_projects_come_in_the_owners_order(client):
    html = client.get("/").get_data(as_text=True)
    names = re.findall(r'class="project project-([a-z]+)', html)
    assert names == ["cloudmesh", "rml"]


def test_contents_list_does_not_double_escape():
    entries = reference_docs.table_of_contents('<h2 id="a">Skip <em>&amp;</em> take</h2>')
    assert [entry["text"] for entry in entries] == ["Skip & take"]


def test_no_text_field_is_small_enough_to_make_an_iphone_zoom_in():
    for sheet in STATIC.glob("*.css"):
        for selector, body in re.findall(r"([^{}]+)\{([^{}]*)\}", sheet.read_text()):
            if not re.search(r"(\binput|\btextarea\)?|\.editor-body)\s*$", selector):
                continue
            for size in re.findall(r"font(?:-size)?:[^;]*?([\d.]+)rem", body):
                assert float(size) >= 1, f"{sheet.name}: {selector.strip()}"


@pytest.mark.parametrize("path", sorted(STATIC.glob("*.css")) + sorted(STATIC.glob("*.js")), ids=lambda path: path.name)
def test_width_breakpoints_follow_the_readers_text_size(path):
    assert re.findall(r"\((?:min|max)-width:\s*[\d.]+px\)", path.read_text()) == []


@pytest.mark.parametrize("path", ["/", "/jj/fix", "/weather?q=new%20york", "/blog/feed.xml", "/missing"])
def test_www_moves_permanently_to_the_canonical_address(client, path):
    response = client.get(path, headers={"Host": "www.rayaq.ca"})
    assert response.status_code == 308
    assert response.headers["Location"] == f"https://rayaq.ca{path}"


def test_www_never_leads_to_another_site(client):
    location = client.get("//example.com/", headers={"Host": "www.rayaq.ca"}).headers["Location"]
    assert location.startswith("https://rayaq.ca/")


@pytest.mark.parametrize("host", ["rayaq.ca", "127.0.0.1:8000", "localhost"])
def test_other_hosts_are_answered_directly(client, host):
    assert client.get("/health", headers={"Host": host}).status_code == 200
