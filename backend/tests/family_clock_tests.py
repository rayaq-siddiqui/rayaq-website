import re

import pytest

import family_clock
import security_headers
import site_index
import weather
from app import app
from weather_samples import NOW, forecasts

ADDRESS = "/family-clock-app/"


@pytest.fixture
def client():
    return app.test_client()


def cached_files():
    manifest = (family_clock.FOLDER / family_clock.MANIFEST).read_text()
    return manifest.split("CACHE:\n")[1].split("\n\n")[0].splitlines()


def test_the_address_without_a_slash_leads_to_the_app(client):
    response = client.get("/family-clock-app")
    assert response.status_code == 301
    assert response.headers["Location"] == ADDRESS


def test_the_page_names_its_offline_manifest(client):
    response = client.get(ADDRESS)
    assert response.status_code == 200
    assert response.mimetype == "text/html"
    assert f'manifest="{family_clock.MANIFEST}"' in response.get_data(as_text=True)


# iOS deletes the saved app when this file is missing and ignores it under another type.
def test_the_manifest_has_the_type_ios_requires(client):
    response = client.get(ADDRESS + family_clock.MANIFEST)
    assert response.status_code == 200
    assert response.mimetype == "text/cache-manifest"
    assert response.get_data(as_text=True).startswith("CACHE MANIFEST\n")


# One missing file makes the whole offline copy fail.
def test_the_manifest_lists_every_file_and_each_is_served(client):
    shipped = {p.relative_to(family_clock.FOLDER).as_posix() for p in family_clock.FOLDER.rglob("*") if p.is_file()}
    listed = {"index.html" if name == "./" else name for name in cached_files()}
    assert listed == shipped - {family_clock.MANIFEST}
    for name in cached_files():
        response = client.get(ADDRESS + name.removeprefix("./"))
        assert response.status_code == 200
        assert "no-store" not in response.headers.get("Cache-Control", "")
        assert "max-age=31536000" not in response.headers.get("Cache-Control", "")


def test_the_policy_lets_photos_be_imported_and_loosens_nothing_else(client):
    policy = client.get(ADDRESS).headers["Content-Security-Policy"]
    assert "img-src 'self' data: blob:;" in policy
    assert "script-src 'self';" in policy
    assert "blob:" not in security_headers.CONTENT_SECURITY_POLICY
    page = client.get(ADDRESS).get_data(as_text=True)
    assert all('src="js/' in tag for tag in re.findall(r"<script\b[^>]*>", page))


def test_the_app_stays_out_of_search_and_the_sitemap(client):
    assert client.get(ADDRESS).headers["X-Robots-Tag"] == "noindex"
    assert not any(entry["path"].startswith("/family-clock-app") for entry in site_index.ENTRIES)


@pytest.mark.parametrize("name", ["missing.js", "../static/style.css", "..%2f..%2fbackend/app.py"])
def test_nothing_outside_the_app_is_served(client, name):
    assert client.get(ADDRESS + name).status_code == 404


def test_the_clock_gets_the_saved_cambridge_weather(client, monkeypatch):
    monkeypatch.setattr(weather, "_request", lambda: forecasts(temp=-3.4, code=71))
    monkeypatch.setattr(family_clock.time, "time", lambda: NOW + 600)
    weather.refresh(NOW)
    response = client.get(ADDRESS + "weather.json")
    data = response.get_json()
    assert response.headers["Cache-Control"] == "no-store"
    assert data["now"]["temp"] == -3 and data["now"]["icon"] == "snow" and data["now"]["feels"] == -5
    assert len(data["hours"]) == 24 and data["hours"][0]["label"] == "Now"
    assert len(data["days"]) == 7 and data["days"][0]["name"] == "Today" and data["days"][0]["chance"] == 40
    assert data["today"]["humidity"] == 55 and data["today"]["sunrise"]
    assert data["age"] == 600


def test_the_clock_is_told_when_there_is_no_weather(client):
    response = client.get(ADDRESS + "weather.json")
    assert response.status_code == 200
    assert response.get_json() == {"now": None}
