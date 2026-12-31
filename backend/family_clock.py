"""Serves Still, the family's iPad clock, and its weather. Its files copy public/ in the ipad-clock-app repo."""

import time
from pathlib import Path

from flask import Blueprint, jsonify, redirect, send_from_directory, url_for

import security_headers
import weather
import weather_cities
import weather_view

FOLDER = Path(__file__).resolve().parent.parent / "frontend" / "family-clock-app"
MANIFEST = "offline.appcache"
WEATHER_CITY = weather_cities.BY_SLUG["cambridge"]

# Photo import opens each chosen picture from a blob: address, which the rest of the site doesn't allow.
CONTENT_SECURITY_POLICY = security_headers.CONTENT_SECURITY_POLICY.replace(
    "img-src 'self' data: https:", "img-src 'self' data: blob:"
)

pages = Blueprint("family_clock", __name__)


# Flask's own slash redirect is a 308, which browsers as old as iOS 9 may not follow.
@pages.route("/family-clock-app")
def without_slash():
    return redirect(url_for("family_clock.app_file"), code=301)


# The forecast the weather pages already hold, so the clock adds no request of its own to Open-Meteo.
@pages.route("/family-clock-app/weather.json")
def weather_json():
    now = time.time()
    state = weather.snapshot(now)
    page = weather_view.city_page(state, WEATHER_CITY, now)
    city, days = page["city"], page["days"]
    data = {"now": None}
    if city["temp"] is not None and days and page["chart"]:
        data = {
            "now": {key: city.get(key) for key in ("temp", "feels", "icon", "sky", "high", "low")},
            "hours": [
                {key: row[key] for key in ("label", "temp", "icon", "sky", "chance")} for row in page["chart"]["rows"][:24]
            ],
            "days": days,
            "today": page["tiles"],
            "age": round(now - state["cities"][WEATHER_CITY["slug"]]["at"]),
        }
    response = jsonify(data)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Robots-Tag"] = "noindex"
    return response


@pages.route("/family-clock-app/", defaults={"filename": "index.html"})
@pages.route("/family-clock-app/<path:filename>")
def app_file(filename):
    mimetype = "text/cache-manifest" if filename == MANIFEST else None
    # No long caching: these addresses have no version in them, unlike /static.
    response = send_from_directory(FOLDER, filename, mimetype=mimetype, max_age=0)
    response.headers["Content-Security-Policy"] = CONTENT_SECURITY_POLICY
    response.headers["X-Robots-Tag"] = "noindex"
    return response
