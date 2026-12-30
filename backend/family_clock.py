"""Serves Still, the family's iPad clock. Its files are a copy of public/ in the ipad-clock-app repo."""

from pathlib import Path

from flask import Blueprint, redirect, send_from_directory, url_for

import security_headers

FOLDER = Path(__file__).resolve().parent.parent / "frontend" / "family-clock-app"
MANIFEST = "offline.appcache"

# Photo import opens each chosen picture from a blob: address, which the rest of the site doesn't allow.
CONTENT_SECURITY_POLICY = security_headers.CONTENT_SECURITY_POLICY.replace(
    "img-src 'self' data: https:", "img-src 'self' data: blob:"
)

pages = Blueprint("family_clock", __name__)


# Flask's own slash redirect is a 308, which browsers as old as iOS 9 may not follow.
@pages.route("/family-clock-app")
def without_slash():
    return redirect(url_for("family_clock.app_file"), code=301)


@pages.route("/family-clock-app/", defaults={"filename": "index.html"})
@pages.route("/family-clock-app/<path:filename>")
def app_file(filename):
    mimetype = "text/cache-manifest" if filename == MANIFEST else None
    # No long caching: these addresses have no version in them, unlike /static.
    response = send_from_directory(FOLDER, filename, mimetype=mimetype, max_age=0)
    response.headers["Content-Security-Policy"] = CONTENT_SECURITY_POLICY
    response.headers["X-Robots-Tag"] = "noindex"
    return response
