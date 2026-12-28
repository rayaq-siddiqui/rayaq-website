"""Page view counts: one number per page per day, and nothing about who viewed it."""

import logging
import re
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta

import blog
import site_index

DAYS_SHOWN = 30
TOP_PAGES = 20
_BOT = re.compile(
    r"bot|crawl|spider|slurp|scan|preview|headless|lighthouse|monitor|uptime|externalhit|"
    r"python|curl|wget|okhttp|http-client|httpclient|axios|node|java/|ruby|perl",
    re.IGNORECASE,
)
_PUBLIC_PATHS = {entry["path"] for entry in site_index.ENTRIES}
_TITLES = {entry["path"]: entry["title"] for entry in site_index.ENTRIES} | {"/": "Homepage"}
_SCHEMA = """
CREATE TABLE IF NOT EXISTS views (
  day TEXT NOT NULL,
  path TEXT NOT NULL,
  count INTEGER NOT NULL,
  PRIMARY KEY (day, path)
) WITHOUT ROWID
"""


def database_path():
    return blog.database_path().with_name("visits.db")


def _today():
    return datetime.now(blog.DISPLAY_ZONE).date()


def _connect():
    path = database_path()
    path.touch(mode=0o600)
    connection = sqlite3.connect(path, timeout=1)
    connection.execute(_SCHEMA)
    return connection


def is_page_view(request, response, signed_in):
    # Only paths this site publishes are ever stored, so nobody can fill the table with made-up ones.
    agent = request.headers.get("User-Agent", "")
    return (
        request.method == "GET"
        and response.status_code == 200
        and response.mimetype == "text/html"
        and (request.path in _PUBLIC_PATHS or request.endpoint == "blog.post")
        and not signed_in
        and request.headers.get("Sec-Fetch-Dest", "document") == "document"
        and "prefetch" not in request.headers.get("Sec-Purpose", request.headers.get("Purpose", ""))
        and agent.startswith("Mozilla/")
        and not _BOT.search(agent)
    )


def record(path):
    # The blog's directory exists only where there is a blog to run, so local checkouts write nothing.
    if not database_path().parent.exists():
        return
    try:
        with closing(_connect()) as connection, connection:
            connection.execute(
                "INSERT INTO views VALUES (?, ?, 1) ON CONFLICT (day, path) DO UPDATE SET count = count + 1",
                (_today().isoformat(), path),
            )
    except (sqlite3.Error, OSError):
        logging.exception("Could not count a page view")


def count_after(request, response, signed_in):
    """Count the view once the response has been sent, so no reader waits for it."""
    if is_page_view(request, response, signed_in):
        path = request.path
        response.call_on_close(lambda: record(path))
    return response


def _rows(first_day):
    if not database_path().exists():
        return []
    try:
        with closing(_connect()) as connection:
            return connection.execute("SELECT day, path, count FROM views WHERE day >= ?", (first_day,)).fetchall()
    except (sqlite3.Error, OSError):
        logging.exception("Could not read page views")
        return []


def _root(path):
    return "/" + path.strip("/").split("/")[0]


def _ranked(items):
    return sorted(items, key=lambda item: (-item["month"], item["title"].lower()))


def report():
    today = _today()
    days = [today - timedelta(days=back) for back in reversed(range(DAYS_SHOWN))]
    week_start = days[-7].isoformat()
    by_day, pages = {}, {}
    for day, path, count in _rows(days[0].isoformat()):
        by_day[day] = by_day.get(day, 0) + count
        page = pages.setdefault(path, {"path": path, "week": 0, "month": 0})
        page["month"] += count
        page["week"] += count if day >= week_start else 0

    titles = {**_TITLES, **{entry["path"]: entry["title"] for entry in blog.page_entries()}}
    for page in pages.values():
        page["title"] = titles.get(page["path"], page["path"])

    sections = [{"path": page["path"], "title": _TITLES[page["path"]]} for page in site_index.STANDALONE_PAGES]
    sections += [{"path": section["path"], "title": section["name"]} for section in site_index.SECTIONS]
    for section in sections:
        inside = [page for page in pages.values() if _root(page["path"]) == section["path"]]
        section["week"] = sum(page["week"] for page in inside)
        section["month"] = sum(page["month"] for page in inside)

    counts = [{"day": day, "count": by_day.get(day.isoformat(), 0)} for day in days]
    return {
        "days": counts,
        "busiest": max(counts, key=lambda item: item["count"]),
        "today": counts[-1]["count"],
        "week": sum(item["count"] for item in counts[-7:]),
        "month": sum(item["count"] for item in counts),
        "sections": _ranked(sections),
        "pages": _ranked(pages.values())[:TOP_PAGES],
    }
