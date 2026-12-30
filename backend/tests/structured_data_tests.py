import json
import re

import pytest

import app as app_module
import blog
import resume_data
import site_index

DATA_BLOCK = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)


@pytest.fixture
def client():
    return app_module.app.test_client()


def described(client, path):
    response = client.get(path)
    assert response.status_code == 200
    blocks = DATA_BLOCK.findall(response.get_data(as_text=True))
    assert len(blocks) == 1, path
    return json.loads(blocks[0])


def publish(**fields):
    return blog.save_post(None, blog.clean({"title": "First post", "body": "Hello", **fields}), published=True)


def test_home_names_the_site_and_its_owner(client):
    site, profile = described(client, "/")["@graph"]
    assert (site["@type"], site["name"], site["url"]) == ("WebSite", "Rayaq Siddiqui", "https://rayaq.ca/")
    person = profile["mainEntity"]
    assert person["sameAs"] == [resume_data.CONTACT["linkedin"], resume_data.CONTACT["github"]]
    assert person["worksFor"]["name"] in resume_data.HEADLINE
    assert person["alumniOf"]["name"] in resume_data.HEADLINE
    assert client.get(person["image"].removeprefix("https://rayaq.ca")).status_code == 200


def test_home_data_leaves_out_contact_details(client):
    assert not {"email", "telephone", "address"} & set(described(client, "/")["@graph"][1]["mainEntity"])


@pytest.mark.parametrize("section", site_index.SECTIONS, ids=lambda section: section["path"])
def test_reference_pages_give_their_place_in_the_site(client, section):
    page = section["docs"].ready_pages()[0]
    path = f"{section['path']}/{page['slug']}"
    trail = described(client, path)["itemListElement"]
    parents = ["/references"] if section["path"] in site_index.REFERENCE_PATHS else []
    expected = ["/", *parents, section["path"], path]
    assert [step["position"] for step in trail] == list(range(1, len(expected) + 1))
    assert [step["item"] for step in trail] == [f"https://rayaq.ca{step}" for step in expected]
    assert trail[-1]["name"] == page["title"]
    assert len(described(client, section["path"])["itemListElement"]) == len(expected) - 1


def test_weather_city_gives_its_place_in_the_site(client):
    trail = described(client, "/weather/karachi")["itemListElement"]
    assert [step["name"] for step in trail] == ["Home", "Weather", "Karachi"]


def test_post_credits_its_authors_without_calling_a_model_a_person(client):
    publish(authors="Claude, Rayaq Siddiqui, Ada Lovelace", summary="Short")
    post = described(client, "/blog/first-post")
    assert (post["@type"], post["headline"], post["description"]) == ("BlogPosting", "First post", "Short")
    assert [(author["@type"], author["name"]) for author in post["author"]] == [
        ("SoftwareApplication", "Claude"), ("Person", "Rayaq Siddiqui"), ("Person", "Ada Lovelace"),
    ]
    assert post["author"][1]["@id"] == described(client, "/")["@graph"][1]["mainEntity"]["@id"]
    assert "T" in post["datePublished"]


def test_a_post_cannot_break_out_of_its_data_block(client):
    publish(summary="</script><script>alert(1)</script>")
    html = client.get("/blog/first-post").get_data(as_text=True)
    assert "<script>alert" not in html
    assert described(client, "/blog/first-post")["description"] == "</script><script>alert(1)</script>"


def test_only_an_edited_post_has_a_modified_date(client):
    post_id = publish()
    html = client.get("/blog/first-post").get_data(as_text=True)
    assert '<meta property="og:type" content="article" />' in html
    assert 'property="article:published_time"' in html
    assert "modified_time" not in html
    assert "dateModified" not in described(client, "/blog/first-post")
    assert "<lastmod>" not in client.get("/sitemap.xml").get_data(as_text=True)

    blog.save_post(post_id, blog.clean({"title": "First post", "body": "Better"}))
    edited = blog.get_post(post_id)["edited_at"]
    assert f'"article:modified_time" content="{edited.isoformat()}"' in client.get("/blog/first-post").get_data(as_text=True)
    assert described(client, "/blog/first-post")["dateModified"] == edited.isoformat()
    assert client.get("/sitemap.xml").get_data(as_text=True).count("<lastmod>") == 1


@pytest.mark.parametrize("path", ["/", "/resume", "/blog", "/weather", "/jj/fix"])
def test_pages_announce_the_feed_once(client, path):
    html = client.get(path).get_data(as_text=True)
    assert html.count('type="application/atom+xml"') == 1
    assert '<meta property="og:type" content="website" />' in html
