import math
from datetime import datetime, time as clock_time
from functools import lru_cache
from zoneinfo import ZoneInfo

import weather_sun
from weather_cities import CITIES, MAP_HEIGHT, MAP_WIDTH, REGIONS, matching, nearest

STALE_SECONDS = 2 * 60 * 60
_OBSERVATION_SECONDS = 60 * 60
_CHART_HOURS = 24
_FEWEST_CHART_HOURS = 6
_SMALLEST_TEMPERATURE_RANGE = 8
_SMALLEST_RAIN_CHANCE = 10

_SKIES = {
    0: ("clear", "Clear sky"),
    1: ("clear", "Mostly clear"),
    2: ("partly", "Partly cloudy"),
    3: ("cloud", "Overcast"),
    45: ("fog", "Fog"),
    48: ("fog", "Freezing fog"),
    51: ("rain", "Light drizzle"),
    53: ("rain", "Drizzle"),
    55: ("rain", "Heavy drizzle"),
    56: ("rain", "Freezing drizzle"),
    57: ("rain", "Freezing drizzle"),
    61: ("rain", "Light rain"),
    63: ("rain", "Rain"),
    65: ("rain", "Heavy rain"),
    66: ("rain", "Freezing rain"),
    67: ("rain", "Freezing rain"),
    71: ("snow", "Light snow"),
    73: ("snow", "Snow"),
    75: ("snow", "Heavy snow"),
    77: ("snow", "Snow grains"),
    80: ("rain", "Light showers"),
    81: ("rain", "Showers"),
    82: ("rain", "Heavy showers"),
    85: ("snow", "Snow showers"),
    86: ("snow", "Heavy snow showers"),
    95: ("storm", "Thunderstorm"),
    96: ("storm", "Storm with hail"),
    99: ("storm", "Storm with hail"),
}
_PREVIEW_KEYS = ("slug", "name", "timezone", "temp", "band", "icon", "sky", "high", "low", "old")
_DIRECTIONS = ("N", "NE", "E", "SE", "S", "SW", "W", "NW")
_NUMBER_WORDS = ("No", "One", "Two", "Three", "Four", "Five", "Six", "Seven")

_zone = lru_cache(maxsize=None)(ZoneInfo)


def _whole(value):
    return math.floor(value + 0.5)


def _clock(moment):
    return moment.strftime("%-I:%M %p").lower()


def _hour(moment):
    return moment.strftime("%-I %p").lower()


def _band(temperature):
    if temperature is None:
        return "none"
    if temperature <= 0:
        return "freeze"
    if temperature < 15:
        return "cool"
    return "warm" if temperature < 28 else "hot"


def _sky(code, daytime):
    icon, name = _SKIES.get(code, ("cloud", "Unknown"))
    if icon in ("clear", "partly"):
        icon += "-day" if daytime else "-night"
    return icon, name


def _age(seconds):
    minutes = max(0, int(seconds // 60))
    if minutes < 1:
        return "just now"
    if minutes < 60:
        return f"{minutes} min ago"
    hours = minutes // 60
    if hours < 48:
        return f"{hours} h ago"
    return f"{hours // 24} days ago"


def _now(city, record, now):
    """What to show for a city now. An old reading gives way to the forecast saved with it."""
    local = datetime.fromtimestamp(now, _zone(city["timezone"]))
    shown = {
        "slug": city["slug"],
        "path": city["path"],
        "name": city["name"],
        "place": city["place"],
        "timezone": city["timezone"],
        "time": _clock(local),
        "band": "none",
        "temp": None,
    }
    if record is None:
        return shown
    age = now - record["at"]
    hour = max(0, int((now - record["hours_from"]) // 3600))
    temperature, code, feels = record["temp"], record["code"], _whole(record["feels"])
    if age > _OBSERVATION_SECONDS and hour < len(record["hours"]):
        temperature, code, _ = record["hours"][hour]
        feels = None
    icon, sky = _sky(code, weather_sun.is_up(city["lat"], city["lon"], now))
    today = next((day for day in record["days"] if day["date"] == local.date().isoformat()), None)
    temperature = _whole(temperature)
    return {
        **shown,
        "temp": temperature,
        "band": _band(temperature),
        "feels": feels,
        "icon": icon,
        "sky": sky,
        "high": max(_whole(today["high"]), temperature) if today else None,
        "low": min(_whole(today["low"]), temperature) if today else None,
        "old": _age(age) if age > STALE_SECONDS else None,
    }


def _updated(state, now):
    fetched_at = state.get("fetched_at")
    if fetched_at is None:
        return {"updated": None, "stale": False}
    return {"updated": _age(now - fetched_at), "stale": now - fetched_at > STALE_SECONDS}


def map_page(state, now, query=""):
    records = state.get("cities", {})
    matches = matching(query)
    cities = [
        {
            **_now(city, records.get(city["slug"]), now),
            "left": round(city["x"] / MAP_WIDTH * 100, 2),
            "top": round(city["y"] / MAP_HEIGHT * 100, 2),
            "search": city["search"],
            "shown": city["slug"] in matches,
        }
        for city in CITIES
    ]
    by_slug = {city["slug"]: city for city in cities}
    return {
        "cities": cities,
        "groups": [
            {
                "name": region["name"],
                "cities": [by_slug[city["slug"]] for city in region["cities"]],
                "shown": any(city["slug"] in matches for city in region["cities"]),
            }
            for region in REGIONS
        ],
        "regions": REGIONS,
        "found": len(matches),
        "city_query": query,
        "night": state.get("night"),
        "empty": not records,
        "previews": [
            {key: city[key] for key in _PREVIEW_KEYS if city.get(key) is not None}
            for city in cities
        ],
        **_updated(state, now),
    }


def city_page(state, city, now):
    records = state.get("cities", {})
    record = records.get(city["slug"])
    shown = _now(city, record, now)
    page = {
        "city": shown,
        "nearby": [_now(other, records.get(other["slug"]), now) for other in nearest(city)],
        "empty": not records,
        "chart": None,
        "days": [],
        "days_heading": "",
        "tiles": None,
        **_updated(state, now),
    }
    if record is None:
        return page
    page.update(updated=_age(now - record["at"]), stale=now - record["at"] > STALE_SECONDS)
    page["chart"] = _chart(city, record, shown, now)
    page["days"] = _days(city, record, shown, now)
    page["days_heading"] = "Today" if len(page["days"]) == 1 else f"{_NUMBER_WORDS[len(page['days'])]} days"
    if page["chart"]:
        page["tiles"] = _tiles(city, record, now)
    return page


def _chart(city, record, shown, now):
    first = max(0, int((now - record["hours_from"]) // 3600))
    hours = record["hours"][first : first + _CHART_HOURS + 1]
    if len(hours) <= _FEWEST_CHART_HOURS:
        return None
    zone = _zone(city["timezone"])
    start = record["hours_from"] + first * 3600
    last = len(hours) - 1
    is_measured = now - record["at"] <= _OBSERVATION_SECONDS
    temperatures = [record["temp"] if is_measured else hours[0][0], *(hour[0] for hour in hours[1:])]
    high, low = max(temperatures), min(temperatures)
    span = max(high - low, _SMALLEST_TEMPERATURE_RANGE)
    middle = (high + low) / 2

    rows = []
    for i, (_, code, chance) in enumerate(hours):
        moment = datetime.fromtimestamp(start + i * 3600, zone)
        icon, sky = _sky(code, weather_sun.is_up(city["lat"], city["lon"], start + i * 3600 + 1800))
        rows.append(
            {
                "x": round(i / last * 100, 2),
                "y": round(52 - (temperatures[i] - middle) / span * 52, 2),
                "hour": moment.hour,
                "label": "Now" if i == 0 else _hour(moment),
                "temp": _whole(temperatures[i]),
                "icon": shown["icon"] if i == 0 else icon,
                "sky": shown["sky"] if i == 0 else sky,
                "chance": chance,
            }
        )

    highest, lowest = temperatures.index(high), temperatures.index(low)
    labels = []
    if highest > 2 and lowest != 0:
        labels.append({**rows[0], "side": "below" if temperatures[1] > temperatures[0] else "above"})
    labels.append({**rows[highest], "side": "above"})
    if _whole(low) != _whole(high):
        labels.append({**rows[lowest], "side": "below"})

    chances = [row["chance"] or 0 for row in rows[:-1]]
    peak = chances.index(max(chances))
    return {
        "rows": rows,
        "line": " ".join(f"{row['x']},{row['y']}" for row in rows),
        "labels": labels,
        "ticks": [row for i, row in enumerate(rows) if i == 0 or row["hour"] % 3 == 0 and 1 < i < last],
        "nights": _nights(city, start, last),
        "rain": chances if chances[peak] >= _SMALLEST_RAIN_CHANCE else None,
        "peak": {
            "chance": chances[peak],
            "kind": "snow" if rows[peak]["icon"] == "snow" else "rain",
            "x": round((peak + 0.5) / last * 100, 2),
        },
    }


def _nights(city, start, hours):
    step = 600
    nights, began = [], None
    for i in range(hours * 6 + 1):
        dark = not weather_sun.is_up(city["lat"], city["lon"], start + i * step)
        if dark and began is None:
            began = i
        if began is not None and (not dark or i == hours * 6):
            if i > began:
                nights.append({"x": round(began / hours / 6 * 100, 2), "width": round((i - began) / hours / 6 * 100, 2)})
            began = None
    return nights


def _tiles(city, record, now):
    zone = _zone(city["timezone"])
    local = datetime.fromtimestamp(now, zone)
    today = next((day for day in record["days"] if day["date"] == local.date().isoformat()), None)
    if today is None:
        return None
    midnight = datetime.combine(local.date(), clock_time(), zone).timestamp()
    sun = weather_sun.rise_and_set(city["lat"], city["lon"], midnight + 43200)
    heights = [weather_sun.height(city["lat"], city["lon"], midnight + i * 3600) for i in range(25)]
    day_part = min(1, max(0, (now - midnight) / 86400))
    tiles = {
        "wind": _whole(record["wind"]),
        "wind_from": _DIRECTIONS[_whole(record["wind_from"] / 45) % 8],
        "wind_to": _whole(record["wind_from"] + 180) % 360,
        "humidity": _whole(record["humidity"]),
        "rain": today["rain"],
        "rain_kind": "Snow" if _sky(today.get("worst", today["code"]), True)[0] == "snow" else "Rain",
        "rain_chance": today["chance"],
        "sun_line": " ".join(f"{i * 10},{30 - height * 26:.1f}" for i, height in enumerate(heights)),
        "sun_x": round(day_part * 240, 1),
        "sun_y": round(30 - weather_sun.height(city["lat"], city["lon"], now) * 26, 1),
        "sun_up": weather_sun.is_up(city["lat"], city["lon"], now),
        "sunrise": None,
    }
    if sun == "up":
        tiles["sun_words"] = "Up all day"
    elif sun == "down":
        tiles["sun_words"] = "Doesn't rise today"
    else:
        tiles["sunrise"], tiles["sunset"] = (_clock(datetime.fromtimestamp(moment, zone)) for moment in sun)
    return tiles


def _days(city, record, shown, now):
    today = datetime.fromtimestamp(now, _zone(city["timezone"])).date()
    days = [day for day in record["days"] if day["date"] >= today.isoformat()]
    if not days:
        return []
    rows = []
    for day in days:
        is_today = day["date"] == today.isoformat()
        icon, sky = _sky(day["code"], True)
        rows.append(
            {
                "name": "Today" if is_today else datetime.fromisoformat(day["date"]).strftime("%a"),
                "icon": icon,
                "sky": sky,
                "high": shown["high"] if is_today else _whole(day["high"]),
                "low": shown["low"] if is_today else _whole(day["low"]),
                "now": shown["temp"] if is_today else None,
                "chance": day["chance"],
            }
        )
    bottom, top = min(row["low"] for row in rows), max(row["high"] for row in rows)
    span = max(1, top - bottom)
    for row in rows:
        row["from"] = round((row["low"] - bottom) / span * 100, 1)
        row["to"] = round((top - row["high"]) / span * 100, 1)
        if row["now"] is not None:
            row["now_at"] = round((row["now"] - bottom) / span * 100, 1)
    return rows
