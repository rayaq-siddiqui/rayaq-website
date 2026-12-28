"""Made-up answers in the shape Open-Meteo documents for a request with several locations."""

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from weather_cities import CITIES

NOW = datetime(2026, 7, 24, 10, 20, tzinfo=timezone.utc).timestamp()


def forecast(city, now=NOW, temp=20.0, code=1):
    local = datetime.fromtimestamp(now, ZoneInfo(city["timezone"]))
    midnight = local.replace(hour=0, minute=0, second=0, microsecond=0, tzinfo=None)
    hours = [midnight + timedelta(hours=i) for i in range(168)]
    return {
        "latitude": city["lat"],
        "longitude": city["lon"],
        "utc_offset_seconds": int(local.utcoffset().total_seconds()),
        "timezone": city["timezone"],
        "current": {
            "time": local.strftime("%Y-%m-%dT%H:%M"),
            "interval": 900,
            "temperature_2m": temp,
            "apparent_temperature": temp - 2,
            "relative_humidity_2m": 55,
            "weather_code": code,
            "wind_speed_10m": 12.4,
            "wind_direction_10m": 270,
        },
        "hourly": {
            "time": [hour.strftime("%Y-%m-%dT%H:%M") for hour in hours],
            "temperature_2m": [temp + hour.hour / 4 for hour in hours],
            "weather_code": [code] * 168,
            "precipitation_probability": [40] * 168,
            "precipitation": [0.1] * 168,
        },
    }


def forecasts(now=NOW, **changes):
    return [forecast(city, now, **changes) for city in CITIES]
