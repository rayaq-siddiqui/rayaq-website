import re
from html import unescape
from pathlib import Path

import pytest

import app as app_module
import resume_data

ICONS = Path(app_module.app.static_folder) / "icons" / "resume"
ENTRIES = [*resume_data.EXPERIENCES, resume_data.EDUCATION, *resume_data.PROJECTS, *resume_data.LEADERSHIP]
SLUGS = [entry["map"]["slug"] for entry in ENTRIES] + ["honors", "certifications"]
SKILLS = [skill for group in resume_data.SKILLS.values() for skill in group]


def plain(html):
    return " ".join(unescape(re.sub(r"<[^>]+>", "", html)).split())


def strings(value, skip=("map", "used")):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            if key not in skip:
                yield from strings(item)
    else:
        for item in value:
            yield from strings(item)


@pytest.fixture(scope="module")
def body():
    return app_module.app.test_client().get("/resume").get_data(as_text=True)


@pytest.fixture(scope="module")
def full(body):
    return body[body.index('id="full"') :]


def test_every_fact_is_in_the_page_without_javascript(full):
    text = plain(full)
    content = [
        ENTRIES,
        resume_data.HONORS,
        resume_data.CERTIFICATIONS,
        SKILLS,
    ]

    missing = [item for item in strings(content) if plain(item) not in text and item not in full]

    assert missing == []


def test_header_has_the_contact_details(body):
    for value in (resume_data.HEADLINE, resume_data.LOCATION, *resume_data.CONTACT.values()):
        assert value in unescape(body)


def test_slugs_are_unique():
    assert len(set(SLUGS)) == len(SLUGS)


@pytest.mark.parametrize("slug", SLUGS)
def test_each_stop_opens_one_story_and_has_an_icon(body, slug):
    assert len(re.findall(rf'<a href="#{slug}" data-stop>', body)) == 1
    assert body.count(f'id="{slug}"') == 1
    assert (ICONS / f"{slug}.svg").is_file()


def test_every_resume_icon_is_used():
    assert {icon.stem for icon in ICONS.glob("*.svg")} == set(SLUGS)


def test_the_road_runs_newest_first(body):
    road = body[body.index('class="map-stops"') : body.index("stop-shelf")]
    years = [int(year) for year in re.findall(r'class="stop-when">(\d{4})<', road)]

    assert "now" in road
    assert len(years) == len(resume_data.EXPERIENCES) + len(resume_data.LEADERSHIP)
    assert years == sorted(years, reverse=True)


@pytest.mark.parametrize("entry", ENTRIES, ids=lambda entry: entry["map"]["slug"])
def test_map_numbers_and_skills_come_from_the_entry(entry):
    text = plain(" ".join(strings(entry)))
    summary = " ".join(entry["map"].get(key, "") for key in ("when", "label", "big", "note"))

    for number in re.findall(r"\d[\d,]*", summary):
        assert number in text
    for skill in entry.get("used", []):
        assert skill in SKILLS
        assert any(name in text for name in skill.split("/"))


def test_each_skill_button_leads_somewhere(body):
    buttons = [unescape(name) for name in re.findall(r'data-skill="([^"]+)"', body)]
    used = {skill for entry in ENTRIES for skill in entry.get("used", [])}

    assert buttons
    assert set(buttons) == used


def test_every_internship_says_so_on_the_map():
    for job in resume_data.EXPERIENCES:
        assert ("Intern" in job["role"]) == job["map"]["name"].endswith(" intern"), job["company"]
