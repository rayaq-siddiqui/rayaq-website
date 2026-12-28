import re
from datetime import datetime, timezone
from pathlib import Path

import pytest

import app as app_module
import weather
import weather_view
from weather_cities import BY_SLUG, CITIES
from weather_samples import NOW, forecast, forecasts

STATIC = Path(app_module.app.static_folder)


@pytest.fixture
def client():
    return app_module.app.test_client()


@pytest.fixture
def at(monkeypatch):
    def set_clock(now):
        monkeypatch.setattr(app_module.time, "time", lambda: now)

    set_clock(NOW)
    return set_clock


@pytest.fixture
def loaded(monkeypatch, at):
    monkeypatch.setattr(weather, "_request", forecasts)
    weather.refresh(NOW)


def page(client, path):
    response = client.get(path)
    assert response.status_code == 200
    return response.get_data(as_text=True)


def test_map_has_a_hotspot_and_a_list_link_for_every_city(client, loaded):
    html = page(client, "/weather")
    assert "<h1>Weather</h1>" in html
    assert html.count('class="wx-spot"') == 100
    for city in CITIES:
        assert html.count(f'href="{city["path"]}"') == 2


def test_list_can_be_searched_without_javascript(client, loaded):
    html = page(client, "/weather?q=karachi")
    assert 'value="karachi"' in html
    assert re.search(r"<li[^>]*hidden[^>]*>\s*<a[^>]*href=\"/weather/toronto\"", html)
    assert not re.search(r"<li[^>]*hidden[^>]*>\s*<a[^>]*href=\"/weather/karachi\"", html)


def test_search_text_is_escaped(client, loaded):
    assert "<script>x" not in page(client, "/weather?q=<script>x")


@pytest.mark.parametrize("path", ["/weather", "/weather/karachi"])
def test_pages_credit_their_sources(client, loaded, path):
    html = page(client, path)
    assert 'href="https://open-meteo.com/"' in html
    assert 'href="https://creativecommons.org/licenses/by/4.0/"' in html
    assert "Natural Earth" in html
    assert '<body class="site"' in html
    assert "cdn.jsdelivr.net" not in html


@pytest.mark.parametrize("city", CITIES, ids=lambda city: city["slug"])
def test_every_city_page_opens(client, loaded, city):
    html = page(client, city["path"])
    assert f"<h1>{city['name']}</h1>" in html


def test_city_page_shows_the_details(client, loaded):
    html = page(client, "/weather/karachi")
    for text in ("3:20 pm", "Mostly clear", "Humidity", "55%", "from W", "Sun", "until 7:", "Seven days", "Today"):
        assert text in html, text


@pytest.mark.parametrize("slug", ["nope", "Karachi", "karachi/x", "..%2fhome"])
def test_unknown_cities_are_404(client, slug):
    assert client.get(f"/weather/{slug}").status_code == 404


@pytest.mark.parametrize("path", ["/weather", "/weather/karachi"])
def test_pages_work_with_no_weather_yet(client, at, path):
    assert "Weather is taking a break" in page(client, path)


@pytest.mark.parametrize("path", ["/weather", "/weather/karachi"])
def test_a_first_visit_says_it_is_loading(client, at, monkeypatch, path):
    monkeypatch.setattr(weather, "is_loading", lambda *_: True)
    html = page(client, path)
    assert "Loading the weather" in html and "data-loading" in html


def test_fresh_pages_never_reload_themselves(client, loaded, monkeypatch):
    monkeypatch.setattr(weather, "is_loading", lambda *_: True)
    assert "data-loading" not in page(client, "/weather")


@pytest.mark.parametrize("path", ["/weather", "/weather/karachi"])
def test_old_weather_shows_its_age(client, loaded, at, path):
    assert "Last updated" not in page(client, path)
    at(NOW + 5 * 3600)
    assert "Last updated 5 h ago" in page(client, path)


@pytest.mark.parametrize("days", [1, 3, 9, 400])
def test_very_old_weather_still_opens(client, loaded, at, days):
    at(NOW + days * 86400)
    page(client, "/weather")
    page(client, "/weather/karachi")


@pytest.mark.parametrize("when", [(2026, 3, 8), (2026, 11, 1), (2026, 6, 21), (2026, 12, 21)])
def test_pages_survive_clock_changes_and_long_nights(when):
    now = datetime(*when, 5, 30, tzinfo=timezone.utc).timestamp()
    for slug in ("toronto", "san-francisco", "reykjavik", "helsinki", "sydney"):
        city = BY_SLUG[slug]
        state = {"fetched_at": now, "cities": {slug: weather._parse_city(forecast(city, now), now)}}
        shown = weather_view.city_page(state, city, now)
        assert shown["chart"] and shown["tiles"] and shown["days"]


def test_every_forecast_code_has_words_and_an_icon():
    symbols = (Path(app_module.app.template_folder) / "_weather_symbols.html").read_text()
    for code in range(100):
        for daytime in (True, False):
            icon, sky = weather_view._sky(code, daytime)
            assert sky and f'id="wx-{icon}"' in symbols


def test_other_pages_and_the_health_check_never_ask_for_weather(client, monkeypatch):
    def broken(*_):
        raise AssertionError("asked for weather")

    monkeypatch.setattr(weather, "load", broken)
    monkeypatch.setattr(weather, "snapshot", broken)
    for path in ("/health", "/", "/sitemap.xml", "/search?q=karachi"):
        assert client.get(path).status_code == 200


def test_pages_stay_small(client, loaded):
    headers = {"Accept-Encoding": "gzip"}
    assert len(client.get("/weather", headers=headers).data) < 18_000
    assert len(client.get("/weather/karachi", headers=headers).data) < 8_000


def test_the_map_file_is_small_and_names_its_source():
    svg = (STATIC / "weather-map.svg").read_text()
    assert len(svg) < 50_000
    assert "Natural Earth" in svg and "public domain" in svg.lower()


def test_weather_styles_use_theme_tokens():
    assert not re.search(r"#[0-9a-fA-F]{3,8}\b", (STATIC / "weather.css").read_text())


def test_the_rain_tile_names_snow_from_the_worst_hour_and_old_saves_still_work(client, loaded):
    state = weather.load()
    today = state["cities"]["karachi"]["days"][0]
    today.update(code=1, worst=75)
    assert weather_view.city_page(state, BY_SLUG["karachi"], NOW)["tiles"]["rain_kind"] == "Snow"
    del today["worst"]
    assert weather_view.city_page(state, BY_SLUG["karachi"], NOW)["tiles"]["rain_kind"] == "Rain"
