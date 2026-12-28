import fcntl
import json
import logging
import math
import os
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path

import requests
import urllib3

import weather_sun
from weather_cities import CITIES

REFRESH_SECONDS = 30 * 60
MAX_BACKOFF_SECONDS = 2 * 60 * 60
HOURS_KEPT = 48
FORECAST_DAYS = 7

_API_URL = "https://api.open-meteo.com/v1/forecast"
# Open-Meteo counts a location as one call up to ten variables, so keep these at ten in total.
CURRENT_VARIABLES = (
    "temperature_2m",
    "apparent_temperature",
    "relative_humidity_2m",
    "weather_code",
    "wind_speed_10m",
    "wind_direction_10m",
)
HOURLY_VARIABLES = ("temperature_2m", "weather_code", "precipitation_probability", "precipitation")

_CONNECT_TIMEOUT = 5
_READ_TIMEOUT = 15
_TOTAL_SECONDS = 40
_MAX_BYTES = 6_000_000

_log = logging.getLogger(__name__)
_refreshing = threading.Lock()
_cached = (None, {})
_last_attempt_here = -math.inf


def _data_dir():
    return Path(os.environ.get("BLOG_DATA_DIR") or Path.home() / ".rayaq-website")


def _state_path():
    return _data_dir() / "weather.json"


def load():
    """The last saved state, re-read only when another thread or process has replaced the file."""
    global _cached
    path = _state_path()
    try:
        stat = path.stat()
        signature = (str(path), stat.st_ino, stat.st_mtime_ns, stat.st_size)
        if _cached[0] != signature:
            state = json.loads(path.read_text())
            if not isinstance(state, dict) or not isinstance(state.get("cities"), dict):
                raise ValueError("not a weather file")
            _cached = (signature, state)
        return _cached[1]
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        _log.warning("Ignoring an unreadable weather file")
        return {}


def _save(state):
    path = _state_path()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(state, separators=(",", ":")))
    os.replace(temporary, path)


def _wait_seconds(state):
    failures = max(0, state.get("failures", 0) - 1)
    return min(REFRESH_SECONDS * 2 ** min(failures, 4), MAX_BACKOFF_SECONDS)


def is_due(state, now):
    attempted = state.get("attempted_at", 0)
    clock_went_back = attempted > now + 60
    return clock_went_back or now - attempted >= _wait_seconds(state)


def is_loading(state, now):
    """Whether an answer may still be on its way, in this process or another one."""
    unfinished = state.get("failures", 0) > 0 and not state.get("failed")
    return _refreshing.locked() or unfinished and 0 <= now - state["attempted_at"] < _TOTAL_SECONDS


def snapshot(now=None):
    """Saved weather, returned at once. A refresh that is due runs in a thread behind it."""
    now = time.time() if now is None else now
    state = load()
    tried_lately = 0 <= now - _last_attempt_here < REFRESH_SECONDS
    if is_due(state, now) and not tried_lately:
        start_refresh()
    return state


def start_refresh():
    if not _refreshing.acquire(blocking=False):
        return None
    try:
        thread = threading.Thread(target=_refresh_and_release, name="weather-refresh", daemon=True)
        thread.start()
    except RuntimeError:
        _refreshing.release()
        return None
    return thread


def _refresh_and_release():
    try:
        refresh()
    except Exception:
        _log.exception("Weather refresh failed")
    finally:
        _refreshing.release()


def refresh(now=None):
    """Load every city once, if it is due and no other thread or process is already doing it."""
    global _last_attempt_here
    now = time.time() if now is None else now
    directory = _data_dir()
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    # The kernel drops this lock when its process ends, so a crash can't leave it held.
    with open(directory / "weather.lock", "w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return False
        state = load()
        if not is_due(state, now):
            return False
        _last_attempt_here = now
        # Saved before the request: a crash or a full disk then counts as a failed attempt.
        attempt = {
            "cities": {},
            **state,
            "attempted_at": now,
            "failures": state.get("failures", 0) + 1,
            "failed": False,
        }
        _save(attempt)
        try:
            fresh = _parse(_request(), now)
        except (requests.RequestException, urllib3.exceptions.HTTPError, OSError, ValueError) as error:
            _log.warning("Open-Meteo refresh failed: %s", type(error).__name__)
            _save({**attempt, "failed": True})
            return False
        _save(
            {
                "attempted_at": now,
                "failures": 0,
                "fetched_at": now,
                "night": weather_sun.night_path(now),
                "cities": {**attempt["cities"], **fresh},
            }
        )
        return True


def _request():
    started = time.monotonic()
    with requests.get(
        _API_URL,
        params={
            "latitude": ",".join(f"{city['lat']:.2f}" for city in CITIES),
            "longitude": ",".join(f"{city['lon']:.2f}" for city in CITIES),
            "current": ",".join(CURRENT_VARIABLES),
            "hourly": ",".join(HOURLY_VARIABLES),
            "forecast_days": FORECAST_DAYS,
            "timezone": "auto",
        },
        timeout=(_CONNECT_TIMEOUT, _READ_TIMEOUT),
        stream=True,
    ) as response:
        response.raise_for_status()
        body = bytearray()
        while chunk := response.raw.read1(65536, decode_content=True):
            body += chunk
            if len(body) > _MAX_BYTES or time.monotonic() - started > _TOTAL_SECONDS - _READ_TIMEOUT:
                raise ValueError("Open-Meteo's answer was too big or too slow")
    return json.loads(body)


def _parse(data, now):
    if not isinstance(data, list) or len(data) != len(CITIES):
        raise ValueError("Open-Meteo's answer doesn't match the city list")
    fresh = {}
    for city, forecast in zip(CITIES, data):
        try:
            fresh[city["slug"]] = _parse_city(forecast, now)
        except (AttributeError, IndexError, KeyError, OverflowError, TypeError, ValueError):
            _log.warning("Skipping unusable weather for %s", city["slug"])
    if not fresh:
        raise ValueError("Open-Meteo sent no usable city")
    return fresh


def _number(value, low, high):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
        raise ValueError("not a plausible number")
    return value


def _optional_number(value, low, high):
    return None if value is None else _number(value, low, high)


def _parse_city(forecast, now):
    current = forecast["current"]
    offset = _number(forecast["utc_offset_seconds"], -50400, 50400)
    hourly = forecast["hourly"]
    columns = [hourly["time"], *(hourly[name] for name in HOURLY_VARIABLES)]
    if len({len(column) for column in columns}) != 1:
        raise ValueError("uneven hourly columns")
    hours = [
        (
            datetime.fromisoformat(local_time),
            round(_number(temperature, -95, 65), 1),
            int(_number(code, 0, 99)),
            _optional_number(chance, 0, 100),
            _optional_number(rain, 0, 2000),
        )
        for local_time, temperature, code, chance, rain in zip(*columns)
        if temperature is not None and code is not None
    ]
    if any(later[0] - earlier[0] != timedelta(hours=1) for earlier, later in zip(hours, hours[1:])):
        raise ValueError("hours are missing")

    this_hour = math.floor((now + offset) / 3600) * 3600
    first = next((i for i, hour in enumerate(hours) if _as_utc(hour[0]) >= this_hour), len(hours))
    kept = hours[first : first + HOURS_KEPT]
    if len(kept) < 24:
        raise ValueError("less than a day of hours")
    return {
        "at": now,
        "temp": round(_number(current["temperature_2m"], -95, 65), 1),
        "feels": _number(current["apparent_temperature"], -130, 90),
        "humidity": _number(current["relative_humidity_2m"], 0, 100),
        "code": int(_number(current["weather_code"], 0, 99)),
        "wind": _number(current["wind_speed_10m"], 0, 500),
        "wind_from": _number(current["wind_direction_10m"], 0, 360),
        "hours_from": _as_utc(kept[0][0]) - offset,
        "hours": [[temperature, code, chance] for _, temperature, code, chance, _ in kept],
        "days": _days(hours),
    }


def _as_utc(local_time):
    return int((local_time - datetime(1970, 1, 1)).total_seconds())


def _daytime_code(day):
    codes = [hour[2] for hour in day if 8 <= hour[0].hour < 19] or [hour[2] for hour in day]
    return max(codes, key=lambda code: (codes.count(code), code))


def _days(hours):
    by_date = {}
    for hour in hours:
        by_date.setdefault(hour[0].date().isoformat(), []).append(hour)
    return [
        {
            "date": date,
            "high": max(hour[1] for hour in day),
            "low": min(hour[1] for hour in day),
            "code": _daytime_code(day),
            "worst": max(hour[2] for hour in day),
            "chance": max((hour[3] for hour in day if hour[3] is not None), default=None),
            "rain": round(sum(hour[4] or 0 for hour in day), 1),
        }
        for date, day in by_date.items()
    ]
