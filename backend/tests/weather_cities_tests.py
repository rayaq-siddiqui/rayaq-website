import re
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import pytest

import weather_cities
import weather_sun
from weather_cities import BY_SLUG, CITIES, MAP_HEIGHT, MAP_WIDTH, REGIONS

REQUIRED = ["cambridge", "san-francisco", "toronto", "karachi", "islamabad", "istanbul", "trabzon"]


def test_there_are_exactly_100_cities_with_unique_slugs():
    assert len(CITIES) == 100
    assert len(BY_SLUG) == 100
    assert all(re.fullmatch(r"[a-z]+(-[a-z]+)*", slug) for slug in BY_SLUG)


@pytest.mark.parametrize("slug", REQUIRED)
def test_the_owners_cities_are_covered(slug):
    assert slug in BY_SLUG


def test_cambridge_is_the_one_in_ontario():
    city = BY_SLUG["cambridge"]
    assert "Ontario" in city["place"]
    assert (round(city["lat"]), round(city["lon"])) == (43, -80)


def test_every_city_has_a_real_place_and_sits_on_the_map():
    for city in CITIES:
        assert -90 <= city["lat"] <= 90 and -180 <= city["lon"] <= 180
        assert (city["lat"], city["lon"]) != (0, 0)
        assert 0 < city["x"] < MAP_WIDTH and 0 < city["y"] < MAP_HEIGHT, city["slug"]
    assert len({(city["lat"], city["lon"]) for city in CITIES}) == 100


def test_every_time_zone_loads_and_roughly_matches_the_longitude():
    winter = datetime(2026, 1, 15, tzinfo=timezone.utc)
    for city in CITIES:
        offset = winter.astimezone(ZoneInfo(city["timezone"])).utcoffset().total_seconds() / 3600
        assert abs(offset - city["lon"] / 15) < 3.6, city["slug"]


def test_regions_hold_every_city_once_and_inside_their_zoom():
    listed = [city["slug"] for region in REGIONS for city in region["cities"]]
    assert sorted(listed) == sorted(BY_SLUG)
    for region in REGIONS:
        x, y, width, height = region["box"]
        for city in region["cities"]:
            assert x <= city["x"] <= x + width and y <= city["y"] <= y + height, city["slug"]


@pytest.mark.parametrize(
    "query, slug",
    [("sf", "san-francisco"), ("SAO", "sao-paulo"), ("São Paulo", "sao-paulo"), ("ontario", "cambridge"), ("pakistan", "karachi")],
)
def test_search_finds_a_city_however_it_is_typed(query, slug):
    assert slug in weather_cities.matching(query)


def test_search_with_nothing_typed_shows_everything_and_nonsense_shows_nothing():
    assert len(weather_cities.matching("")) == 100
    assert not weather_cities.matching("zzzz")


def test_nearest_cities_leave_out_the_city_itself():
    nearby = [city["slug"] for city in weather_cities.nearest(BY_SLUG["cambridge"])]
    assert len(nearby) == 4
    assert "cambridge" not in nearby
    assert nearby[0] == "toronto"


def test_sunrise_and_sunset_are_right_for_toronto_in_june():
    zone = ZoneInfo("America/Toronto")
    noon = datetime(2026, 6, 21, 12, tzinfo=zone).timestamp()
    rise, sunset = (datetime.fromtimestamp(t, zone) for t in weather_sun.rise_and_set(43.65, -79.38, noon))
    assert abs(rise - datetime(2026, 6, 21, 5, 36, tzinfo=zone)).total_seconds() < 180
    assert abs(sunset - datetime(2026, 6, 21, 21, 3, tzinfo=zone)).total_seconds() < 180


def test_the_far_north_has_days_without_sunrise_or_sunset():
    june = datetime(2026, 6, 21, 12, tzinfo=timezone.utc).timestamp()
    december = datetime(2026, 12, 21, 12, tzinfo=timezone.utc).timestamp()
    assert weather_sun.rise_and_set(78, 15, june) == "up"
    assert weather_sun.rise_and_set(78, 15, december) == "down"


def test_the_night_path_is_small_and_covers_the_dark_side():
    midnight_utc = datetime(2026, 12, 21, tzinfo=timezone.utc).timestamp()
    path = weather_sun.night_path(midnight_utc)
    assert path.startswith("M-120 -400L") and path.endswith("z")
    assert len(path) < 1200
