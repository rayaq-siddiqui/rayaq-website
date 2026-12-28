import re
from datetime import datetime
from pathlib import Path

import pytest
from flask import render_template

import app as app_module
import resume_data
import rml_docs

PHONE_NUMBER = re.compile(r"\(?\b\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b")

PROJECT_LINKS = [
    "/rml",
    "/leetcode",
    "/ml-models",
    "/jj",
    "/jj-dojo",
    "/jj-vfs-poc",
    "/jj-commit-cloud-poc",
]


def fake_city():
    return {
        "name": "Testville, TS",
        "local_time": "3:30 PM",
        "temperature_c": 20,
        "high_c": 25,
        "low_c": 15,
        "windspeed_kmh": 10.0,
        "description": "Mainly clear",
        "emoji": "🌤️",
        "hourly": [{"label": "12 AM", "temp_c": 18, "emoji": "☀️"}],
    }


def test_home_returns_200():
    client = app_module.app.test_client()

    response = client.get("/")

    assert response.status_code == 200


def test_home_links_to_weather_page():
    client = app_module.app.test_client()

    body = client.get("/").get_data(as_text=True)

    assert '/weather' in body


def test_home_links_to_resume_page():
    client = app_module.app.test_client()

    body = client.get("/").get_data(as_text=True)

    assert '/resume' in body


def test_resume_returns_200():
    client = app_module.app.test_client()

    response = client.get("/resume")

    assert response.status_code == 200


def test_resume_renders_experience_and_education():
    client = app_module.app.test_client()

    body = client.get("/resume").get_data(as_text=True)

    assert "University of Waterloo" in body
    assert "Google" in body
    assert "d-Matrix" in body
    assert "IBM" in body
    assert "BlackBerry Limited" in body
    assert "RBC" in body
    assert "Polar" in body
    assert "CloudMesh" in body
    assert "Text Recognition Glasses" in body


def test_resume_omits_phone_number():
    client = app_module.app.test_client()

    body = client.get("/resume").get_data(as_text=True)

    assert "306" not in re.sub(r"\?v=\d+", "", body)
    assert "tel:" not in body
    assert not PHONE_NUMBER.search(body)


def test_resume_renders_summary_honors_and_certifications():
    client = app_module.app.test_client()

    body = client.get("/resume").get_data(as_text=True)

    assert "Software Engineer @ Google" in body
    assert "Governor General&#39;s Academic Medal" in body or "Governor General's Academic Medal" in body
    assert "Deep Learning Specialization" in body


def test_resume_renders_leadership():
    client = app_module.app.test_client()

    body = client.get("/resume").get_data(as_text=True)

    assert "Leadership" in body
    assert "Kids Caring for Kids Cancer Drive" in body


def test_resume_keeps_career_planning_private():
    client = app_module.app.test_client()

    body = client.get("/resume").get_data(as_text=True)

    for private in ("L3", "L4", "promotion", "DeepMind", "Seeking"):
        assert private not in body


def test_weather_returns_200(monkeypatch):
    monkeypatch.setattr(
        app_module, "get_weather_for_cities", lambda: [fake_city()]
    )
    client = app_module.app.test_client()

    response = client.get("/weather")

    assert response.status_code == 200


def test_weather_renders_city_data(monkeypatch):
    monkeypatch.setattr(
        app_module, "get_weather_for_cities", lambda: [fake_city()]
    )
    client = app_module.app.test_client()

    body = client.get("/weather").get_data(as_text=True)

    assert "Testville, TS" in body
    assert "20&deg;C" in body
    assert "Mainly clear" in body


def test_weather_includes_date_header(monkeypatch):
    monkeypatch.setattr(
        app_module, "get_weather_for_cities", lambda: [fake_city()]
    )
    client = app_module.app.test_client()

    body = client.get("/weather").get_data(as_text=True)

    assert "Current conditions for" in body


def test_weather_uses_the_shared_light_and_dark_theme(monkeypatch):
    monkeypatch.setattr(
        app_module, "get_weather_for_cities", lambda: [fake_city()]
    )
    client = app_module.app.test_client()

    body = client.get("/weather").get_data(as_text=True)

    assert '<body class="site">' in body


def test_weather_styles_use_theme_tokens():
    css = (Path(app_module.app.static_folder) / "style.css").read_text()
    weather_rules = css[css.index(".subheader {"):css.index(".back-link {")]

    assert "#" not in weather_rules


def test_health_returns_200_ok():
    client = app_module.app.test_client()

    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_pages_link_static_assets_with_a_version():
    client = app_module.app.test_client()

    body = client.get("/").get_data(as_text=True)

    assert "/static/style.css?v=" in body


def test_static_assets_are_cacheable_for_a_year():
    client = app_module.app.test_client()

    response = client.get("/static/style.css")

    assert response.status_code == 200
    assert response.headers["Cache-Control"] == "public, max-age=31536000"


def test_assembly_page_is_gone():
    client = app_module.app.test_client()

    assert client.get("/assembly-agents").status_code == 404


def test_flights_pages_are_gone():
    client = app_module.app.test_client()

    assert client.get("/flights").status_code == 404
    assert client.get("/api/flights/health").status_code == 404


def test_jj_returns_200():
    client = app_module.app.test_client()

    response = client.get("/jj")

    assert response.status_code == 200
    assert "jj architecture" in response.get_data(as_text=True)


def test_home_links_to_jj_page():
    client = app_module.app.test_client()

    body = client.get("/").get_data(as_text=True)

    assert 'href="/jj"' in body


def test_jj_dojo_returns_200():
    client = app_module.app.test_client()

    response = client.get("/jj-dojo")

    assert response.status_code == 200
    assert "jj-dojo architecture" in response.get_data(as_text=True)


def test_home_links_to_jj_dojo_page():
    client = app_module.app.test_client()

    body = client.get("/").get_data(as_text=True)

    assert 'href="/jj-dojo"' in body


def test_jj_vfs_returns_200():
    client = app_module.app.test_client()

    response = client.get("/jj-vfs-poc")

    assert response.status_code == 200
    assert "jj-vfs-poc architecture" in response.get_data(as_text=True)


def test_home_links_to_jj_vfs_page():
    client = app_module.app.test_client()

    body = client.get("/").get_data(as_text=True)

    assert 'href="/jj-vfs-poc"' in body


def test_rml_returns_200():
    client = app_module.app.test_client()

    response = client.get("/rml")

    assert response.status_code == 200
    assert "rml architecture" in response.get_data(as_text=True)


def test_home_links_to_rml_page():
    client = app_module.app.test_client()

    body = client.get("/").get_data(as_text=True)

    assert 'href="/rml"' in body


def test_cloudmesh_returns_200():
    client = app_module.app.test_client()

    response = client.get("/cloudmesh")

    assert response.status_code == 200
    assert 'href="https://github.com/DCP-CloudMesh/CloudMesh"' in response.get_data(as_text=True)


def test_cloudmesh_pages_return_200_and_unknown_ones_404():
    client = app_module.app.test_client()

    for slug in ("training-round", "networking", "results", "distributedml"):
        assert client.get(f"/cloudmesh/{slug}").status_code == 200
    assert client.get("/cloudmesh/nope").status_code == 404


def test_home_keeps_cloudmesh_out_of_the_references():
    client = app_module.app.test_client()

    projects, references = client.get("/").get_data(as_text=True).split('id="references"')

    assert 'href="/cloudmesh"' in projects
    assert 'href="/cloudmesh"' not in references.split("</section>")[0]


def test_jj_cloud_returns_200():
    client = app_module.app.test_client()

    response = client.get("/jj-commit-cloud-poc")

    assert response.status_code == 200
    assert "Commit Cloud architecture" in response.get_data(as_text=True)


def test_home_links_to_jj_cloud_page():
    client = app_module.app.test_client()

    body = client.get("/").get_data(as_text=True)

    assert 'href="/jj-commit-cloud-poc"' in body


def test_ml_models_returns_200():
    client = app_module.app.test_client()

    response = client.get("/ml-models")

    assert response.status_code == 200
    assert "ML model architectures" in response.get_data(as_text=True)



def test_leetcode_returns_200():
    client = app_module.app.test_client()

    response = client.get("/leetcode")

    assert response.status_code == 200
    assert "LeetCode patterns" in response.get_data(as_text=True)


def test_leetcode_unknown_page_returns_404():
    client = app_module.app.test_client()

    assert client.get("/leetcode/not-a-page").status_code == 404


def projects_section(body):
    return body[body.index('id="projects"'):]


def test_home_has_name_then_blog_then_projects_then_references():
    client = app_module.app.test_client()

    body = client.get("/").get_data(as_text=True)

    assert body.count("<h1") == 1
    assert "Rayaq Siddiqui</h1>" in body
    assert "Projects</h2>" in body
    assert "Useful references</h2>" in body
    order = ["</h1>", 'id="blog"', 'id="projects"', 'id="references"']
    assert [body.index(mark) for mark in order] == sorted(body.index(mark) for mark in order)


def test_home_leads_projects_with_the_capstone():
    client = app_module.app.test_client()

    projects = projects_section(client.get("/").get_data(as_text=True))

    links = [
        'href="/cloudmesh"',
        'href="https://github.com/DCP-CloudMesh/CloudMesh"',
        'href="/rml"',
        'id="references"',
        'href="/leetcode"',
    ]
    positions = [projects.index(link) for link in links]
    assert positions == sorted(positions)


def test_home_links_every_project_section_in_order():
    client = app_module.app.test_client()

    projects = projects_section(client.get("/").get_data(as_text=True))

    positions = [projects.index(f'href="{link}"') for link in PROJECT_LINKS]
    assert positions == sorted(positions)


def test_home_project_links_all_resolve():
    client = app_module.app.test_client()

    for link in PROJECT_LINKS:
        assert client.get(link).status_code == 200, link


def test_home_links_to_resume_at_the_top_without_inlining_it():
    client = app_module.app.test_client()

    body = client.get("/").get_data(as_text=True)

    assert resume_data.HEADLINE in body
    assert body.index('data-tip="Resume"') < body.index('id="projects"')
    assert body.index('href="/resume"') < body.index('id="projects"')
    assert "resume-section-title" not in body
    assert "Kids Caring for Kids Cancer Drive" not in body
    assert "Deep Learning Specialization" not in body


def test_home_shows_the_blog_section_without_posts():
    client = app_module.app.test_client()

    body = client.get("/").get_data(as_text=True)
    blog = body[body.index('id="blog"'):]

    assert 'href="/blog"' in blog
    assert "First post is still in code review." in blog


def test_home_carousel_shows_its_posts_then_an_arrow_to_the_blog():
    posts = [
        {
            "slug": f"post-{number}",
            "title": f"Post <{number}>",
            "summary": "",
            "authors": ["Rayaq Siddiqui"],
            "reading_minutes": 2,
            "published_at": datetime(2026, 1, number),
        }
        for number in range(1, 5)
    ]

    with app_module.app.test_request_context("/"):
        body = render_template(
            "home.html", posts=posts, highlights=rml_docs.HIGHLIGHTS, contact=resume_data.CONTACT
        )
    blog = body[body.index('id="blog"'):body.index('id="projects"')]

    marks = [f'href="/blog/post-{number}"' for number in range(1, 5)] + ['class="carousel-end"']
    positions = [blog.index(mark) for mark in marks]
    assert positions == sorted(positions)
    assert "Post &lt;1&gt;" in blog
    assert 'datetime="2026-01-01"' in blog
    assert "First post is still in code review." not in blog


def test_home_references_share_the_blog_carousel():
    body = app_module.app.test_client().get("/").get_data(as_text=True)
    references = body[body.index('id="references"'):body.index("</main>")]

    assert 'class="carousel reference-carousel"' in references
    assert 'aria-label="Previous references"' in references
    assert 'aria-label="More references"' in references
    assert "carousel-end" not in references


def test_home_drops_the_coming_soon_card():
    client = app_module.app.test_client()

    body = client.get("/").get_data(as_text=True)

    assert "Coming soon" not in body
    assert "feature-card" not in body


def test_home_omits_phone_number():
    client = app_module.app.test_client()

    body = client.get("/").get_data(as_text=True)

    assert "306" not in re.sub(r"\?v=\d+", "", body)
    assert "tel:" not in body
    assert not PHONE_NUMBER.search(body)


def test_resume_page_renders_the_full_resume():
    client = app_module.app.test_client()

    body = client.get("/resume").get_data(as_text=True)

    assert "Experience</h2>" in body
    assert "Kids Caring for Kids Cancer Drive" in body
    assert "Deep Learning Specialization" in body


def test_home_race_is_drawn_from_the_measured_rml_highlight():
    html = app_module.app.test_client().get("/").get_data(as_text=True)
    race = html.split('class="race"')[1].split("</a>")[0]
    bars = rml_docs.HIGHLIGHTS[0]["chart"]["bars"]
    best = max(value for _, value in bars)
    reaches = [float(reach) for reach in re.findall(r"--reach:\s*([\d.]+)", race)]
    assert reaches == pytest.approx([value / best for _, value in bars], abs=0.01)
    for name, _ in bars:
        assert name in race


def test_home_cloudmesh_scene_sends_data_to_five_peers_and_brings_one_model_back():
    html = app_module.app.test_client().get("/").get_data(as_text=True)
    scene = html.split('class="mesh"')[1].split("</svg>")[0]
    assert scene.count('class="mesh-peer') == scene.count('class="mesh-data') == 5
    assert scene.count('class="mesh-model"') == 4
    assert scene.count('class="mesh-crown"') == scene.count('class="mesh-result"') == 1


def test_home_scenes_stop_on_an_animation_the_stylesheet_defines():
    client = app_module.app.test_client()
    names = re.findall(r'data-play="([^"]+)"', client.get("/").get_data(as_text=True))
    css = client.get("/static/home.css").get_data(as_text=True)
    assert names == ["mesh-result", "race"]
    for name in names:
        assert f"@keyframes {name} " in css


def test_home_chalk_stays_hidden_until_the_script_can_draw():
    html = app_module.app.test_client().get("/").get_data(as_text=True)
    tools = re.search(r'<div class="chalks"[^>]*>', html).group(0)
    assert " hidden" in tools
    assert html.count("data-chalk=") == 3
    assert re.search(r"<button[^>]*data-erase hidden", html)


def test_home_chip_starts_in_the_hero_and_waits_for_his_script():
    html = app_module.app.test_client().get("/").get_data(as_text=True)
    hero = html.split('<header class="hero">')[1].split("</header>")[0]
    assert html.count('class="chip"') == 1
    assert re.search(r'<button class="chip-button"[^>]*aria-label="Say hi to Chip" disabled>', hero)
    assert html.count('class="ledge"') == 4
    assert "chip.js" in html
