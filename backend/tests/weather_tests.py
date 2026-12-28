import copy
import json
import multiprocessing
import os
import threading
import time

import pytest
import requests

import weather
import weather_samples
from weather_cities import CITIES
from weather_samples import NOW, forecasts

MINUTE = 60
start_refresh = weather.start_refresh


@pytest.fixture
def upstream(monkeypatch):
    """Stands in for Open-Meteo: counts requests and answers with whatever `answer` holds."""

    class Upstream:
        requests = 0
        answer = forecasts()

    def request():
        Upstream.requests += 1
        if isinstance(Upstream.answer, Exception):
            raise Upstream.answer
        return Upstream.answer

    monkeypatch.setattr(weather, "_request", request)
    return Upstream


def forget_this_process(monkeypatch):
    monkeypatch.setattr(weather, "_cached", (None, {}))
    monkeypatch.setattr(weather, "_last_attempt_here", float("-inf"))


def test_one_refresh_loads_every_city(upstream):
    assert weather.refresh(NOW)
    state = weather.load()
    assert upstream.requests == 1
    assert set(state["cities"]) == {city["slug"] for city in CITIES}
    assert state["fetched_at"] == NOW and state["failures"] == 0 and state["night"]
    record = state["cities"]["karachi"]
    assert record["temp"] == 20.0 and record["wind_from"] == 270
    assert len(record["hours"]) == weather.HOURS_KEPT and len(record["days"]) == weather.FORECAST_DAYS
    assert record["hours_from"] == NOW // 3600 * 3600


def test_a_day_shows_its_usual_daytime_weather_and_keeps_its_worst(monkeypatch):
    answer = forecasts()
    codes = answer[0]["hourly"]["weather_code"]
    codes[3] = 75
    codes[24 + 8:24 + 11] = [61] * 3
    codes[48:72] = [0] * 8 + [2] * 5 + [61] * 5 + [0] * 6
    monkeypatch.setattr(weather, "_request", lambda: answer)
    weather.refresh(NOW)
    days = weather.load()["cities"][CITIES[0]["slug"]]["days"]
    assert [(day["code"], day["worst"]) for day in days[:3]] == [(1, 75), (1, 61), (61, 61)]


def test_half_hour_time_zones_start_at_their_own_hour(upstream):
    weather.refresh(NOW)
    assert (weather.load()["cities"]["delhi"]["hours_from"] + 5.5 * 3600) % 3600 == 0


def test_nothing_is_loaded_again_for_30_minutes(upstream):
    weather.refresh(NOW)
    for minutes in (0, 1, 15, 29.9):
        assert not weather.refresh(NOW + minutes * MINUTE)
    assert upstream.requests == 1
    assert weather.refresh(NOW + 30 * MINUTE)
    assert upstream.requests == 2


def test_the_limit_survives_a_restart(upstream, monkeypatch):
    weather.refresh(NOW)
    forget_this_process(monkeypatch)
    assert not weather.refresh(NOW + 10 * MINUTE)
    assert upstream.requests == 1


def test_a_whole_day_of_constant_visits_stays_under_the_free_limit(upstream, monkeypatch):
    monkeypatch.setattr(weather, "start_refresh", lambda: weather.refresh(clock[0]))
    clock = [NOW]
    for minute in range(24 * 60):
        clock[0] = NOW + minute * MINUTE
        weather.snapshot(clock[0])
    assert upstream.requests == 48
    assert 48 * len(CITIES) <= 10_000 / 2


def test_a_request_keeps_each_city_at_one_call():
    assert len(weather.CURRENT_VARIABLES) + len(weather.HOURLY_VARIABLES) <= 10
    assert weather.FORECAST_DAYS <= 14


def test_failures_back_off_to_two_hours(upstream):
    upstream.answer = requests.ConnectionError("down")
    tried = []
    for minute in range(12 * 60):
        before = upstream.requests
        weather.refresh(NOW + minute * MINUTE)
        if upstream.requests > before:
            tried.append(minute)
    assert tried == [0, 30, 90, 210, 330, 450, 570, 690]


def test_failure_keeps_the_last_good_weather(upstream):
    weather.refresh(NOW)
    upstream.answer = requests.Timeout("slow")
    assert not weather.refresh(NOW + 31 * MINUTE)
    state = weather.load()
    assert state["failed"] and state["failures"] == 1
    assert state["fetched_at"] == NOW
    assert state["cities"]["karachi"]["temp"] == 20.0


def test_success_after_failures_clears_the_backoff(upstream):
    upstream.answer = requests.ConnectionError("down")
    weather.refresh(NOW)
    weather.refresh(NOW + 30 * MINUTE)
    upstream.answer = forecasts()
    assert weather.refresh(NOW + 90 * MINUTE)
    assert weather.load()["failures"] == 0
    assert weather.refresh(NOW + 120 * MINUTE)


def test_a_crash_during_a_refresh_counts_as_a_failure_and_blocks_nothing(upstream, monkeypatch):
    upstream.answer = MemoryError()
    with pytest.raises(MemoryError):
        weather.refresh(NOW)
    forget_this_process(monkeypatch)
    upstream.answer = forecasts()
    assert not weather.refresh(NOW + 29 * MINUTE)
    assert weather.refresh(NOW + 30 * MINUTE)


def test_a_full_disk_never_turns_into_a_request_per_visit(upstream, monkeypatch):
    def no_space(_state):
        raise OSError("disk full")

    monkeypatch.setattr(weather, "_save", no_space)
    started = []

    def start():
        started.append(1)
        with pytest.raises(OSError):
            weather.refresh(NOW)

    monkeypatch.setattr(weather, "start_refresh", start)
    for minute in range(29):
        weather.snapshot(NOW + minute * MINUTE)
    assert len(started) == 1
    assert upstream.requests == 0


@pytest.mark.parametrize("text", ["", "{", "[]", '{"cities": 3}'])
def test_an_unreadable_file_is_replaced(upstream, blog_data_dir, text):
    blog_data_dir.mkdir()
    (blog_data_dir / "weather.json").write_text(text)
    assert weather.snapshot(NOW) == {}
    assert weather.refresh(NOW)
    assert weather.load()["cities"]


def test_a_clock_set_back_does_not_stop_refreshes(upstream):
    weather.refresh(NOW)
    assert weather.refresh(NOW - 86400)


@pytest.mark.parametrize(
    "answer",
    [
        {"error": True, "reason": "Daily API request limit exceeded."},
        [],
        forecasts()[:99],
        forecasts(NOW - 30 * 86400),
        [None] * 100,
        [{}] * 100,
        "nonsense",
        None,
    ],
)
def test_malformed_answers_are_failures(upstream, answer):
    weather.refresh(NOW)
    upstream.answer = answer
    assert not weather.refresh(NOW + 30 * MINUTE)
    assert weather.load()["failures"] == 1
    assert weather.load()["cities"]["karachi"]["temp"] == 20.0


def spoil(path, value):
    def change(forecast):
        for key in path[:-1]:
            forecast = forecast[key]
        forecast[path[-1]] = value

    return change


@pytest.mark.parametrize(
    "change",
    [
        spoil(["current", "temperature_2m"], None),
        spoil(["current", "temperature_2m"], "20"),
        spoil(["current", "temperature_2m"], 900),
        spoil(["current", "temperature_2m"], float("nan")),
        spoil(["current", "weather_code"], True),
        spoil(["utc_offset_seconds"], None),
        spoil(["hourly", "time"], ["2026-07-24T00:00"]),
        spoil(["hourly", "temperature_2m"], [None] * 168),
        spoil(["hourly", "time"], ["soon"] * 168),
        spoil(["hourly"], None),
    ],
)
def test_one_bad_city_keeps_its_old_weather_and_spoils_no_other(upstream, change):
    weather.refresh(NOW)
    later = NOW + 30 * MINUTE
    answer = copy.deepcopy(forecasts(later, temp=5.0))
    change(answer[0])
    upstream.answer = answer
    assert weather.refresh(later)
    cities = weather.load()["cities"]
    assert (cities[CITIES[0]["slug"]]["temp"], cities[CITIES[0]["slug"]]["at"]) == (20.0, NOW)
    assert (cities[CITIES[1]["slug"]]["temp"], cities[CITIES[1]["slug"]]["at"]) == (5.0, later)


def test_visitors_never_wait_and_threads_share_one_request(upstream, monkeypatch):
    release = threading.Event()
    answer = forecasts(time.time())
    asked = []

    def slow():
        asked.append(1)
        release.wait(10)
        return answer

    monkeypatch.setattr(weather, "_request", slow)
    threads = []
    monkeypatch.setattr(weather, "start_refresh", lambda: threads.append(start_refresh()))
    started = time.monotonic()
    visitors = [threading.Thread(target=weather.snapshot) for _ in range(20)]
    for visitor in visitors:
        visitor.start()
    for visitor in visitors:
        visitor.join(5)
    assert time.monotonic() - started < 5
    release.set()
    for thread in filter(None, threads):
        thread.join(10)
    assert len(asked) == 1
    assert len(weather.load()["cities"]) == 100
    assert not weather._refreshing.locked()


def test_a_failed_background_refresh_frees_its_lock(upstream):
    upstream.answer = RuntimeError("unexpected")
    start_refresh().join(10)
    assert not weather._refreshing.locked()


def _refresh_in_a_process(directory, barrier):
    os.environ["BLOG_DATA_DIR"] = directory

    def request():
        with open(os.path.join(directory, "requests"), "a") as log:
            log.write("x")
        time.sleep(0.3)
        return forecasts()

    weather._request = request
    barrier.wait(20)
    weather.refresh(NOW)


def test_processes_share_one_request(blog_data_dir):
    blog_data_dir.mkdir()
    fork = multiprocessing.get_context("fork")
    barrier = fork.Barrier(4)
    workers = [fork.Process(target=_refresh_in_a_process, args=(str(blog_data_dir), barrier)) for _ in range(4)]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join(30)
    assert [worker.exitcode for worker in workers] == [0] * 4
    assert (blog_data_dir / "requests").read_text() == "x"
    assert len(weather.load()["cities"]) == 100


def _hang_while_refreshing(directory, asked):
    os.environ["BLOG_DATA_DIR"] = directory

    def request():
        asked.set()
        time.sleep(60)

    weather._request = request
    weather.refresh(NOW)


def test_a_killed_process_leaves_no_lock_behind(upstream, blog_data_dir):
    fork = multiprocessing.get_context("fork")
    asked = fork.Event()
    worker = fork.Process(target=_hang_while_refreshing, args=(str(blog_data_dir), asked))
    worker.start()
    assert asked.wait(20)
    assert not weather.refresh(NOW + 31 * MINUTE)
    assert upstream.requests == 0
    worker.kill()
    worker.join(10)
    assert weather.refresh(NOW + 31 * MINUTE)


class FakeResponse:
    def __init__(self, body):
        self.raw = self
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def raise_for_status(self):
        pass

    def read1(self, size, decode_content):
        chunk, self.body = self.body[:size], self.body[size:]
        return chunk


def test_the_request_asks_for_all_cities_at_once_and_says_nothing_personal(monkeypatch):
    calls = []

    def get(url, **options):
        calls.append((url, options))
        return FakeResponse(json.dumps(forecasts()).encode())

    monkeypatch.setattr(weather.requests, "get", get)
    assert weather.refresh(NOW)
    [(url, options)] = calls
    assert url == "https://api.open-meteo.com/v1/forecast"
    assert len(options["params"]["latitude"].split(",")) == 100
    assert len(options["params"]["longitude"].split(",")) == 100
    assert set(options) == {"params", "timeout", "stream"}
    assert "rayaq" not in json.dumps(options["params"]).lower()


def test_an_endless_answer_is_cut_off(monkeypatch):
    monkeypatch.setattr(weather, "_MAX_BYTES", 1000)
    monkeypatch.setattr(weather.requests, "get", lambda *_, **__: FakeResponse(b" " * 5000))
    assert not weather.refresh(NOW)
    assert weather.load()["failed"]


def test_samples_match_the_city_order():
    assert [round(f["latitude"], 2) for f in weather_samples.forecasts()] == [round(c["lat"], 2) for c in CITIES]
