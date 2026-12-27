import logging
import os
import re
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import blog_markdown

MAX_TITLE = 200
MAX_SUMMARY = 400
MAX_BODY = 200_000
WORDS_PER_MINUTE = 220
RESERVED_SLUGS = {"admin"}
_SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
_SCHEMA = """
CREATE TABLE IF NOT EXISTS posts (
  id INTEGER PRIMARY KEY,
  slug TEXT NOT NULL UNIQUE,
  title TEXT NOT NULL,
  summary TEXT NOT NULL,
  body TEXT NOT NULL,
  published INTEGER NOT NULL DEFAULT 0,
  published_at TEXT,
  updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS sessions (
  token_hash TEXT PRIMARY KEY,
  csrf_token TEXT NOT NULL,
  expires_at REAL NOT NULL
);
"""

try:
    DISPLAY_ZONE = ZoneInfo("America/Los_Angeles")
except ZoneInfoNotFoundError:
    DISPLAY_ZONE = timezone.utc


class InvalidPost(Exception):
    def __init__(self, errors):
        super().__init__("; ".join(errors))
        self.errors = errors


def database_path():
    # Outside the git checkout, so a deploy never touches posts.
    directory = os.environ.get("BLOG_DATA_DIR") or Path.home() / ".rayaq-website"
    return Path(directory) / "blog.db"


@contextmanager
def connect(create=False):
    """Yield a connection, or None when no database exists and create is false."""
    path = database_path()
    if not path.exists():
        if not create:
            yield None
            return
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        path.touch(mode=0o600)
    connection = sqlite3.connect(path, timeout=5)
    connection.row_factory = sqlite3.Row
    try:
        with connection:
            connection.executescript(_SCHEMA)
            yield connection
    finally:
        connection.close()


def _now():
    return datetime.now(timezone.utc)


def _post(row):
    words = len(row["body"].split())
    return {
        "id": row["id"],
        "slug": row["slug"],
        "title": row["title"],
        "summary": row["summary"],
        "body": row["body"],
        "published": bool(row["published"]),
        "published_at": _local(row["published_at"]),
        "updated_at": _local(row["updated_at"]),
        "reading_minutes": max(1, -(-words // WORDS_PER_MINUTE)),
    }


def _local(value):
    return datetime.fromisoformat(value).astimezone(DISPLAY_ZONE) if value else None


def _with_html(post):
    return {**post, "html": blog_markdown.render(post["body"])}


def _select(where, parameters=()):
    with connect() as connection:
        if connection is None:
            return []
        return [_post(row) for row in connection.execute(f"SELECT * FROM posts {where}", parameters)]


def published_posts(limit=-1):
    # The homepage, search and sitemap show these, and must work even if the database doesn't.
    try:
        return _select("WHERE published = 1 ORDER BY published_at DESC, id DESC LIMIT ?", (limit,))
    except (sqlite3.Error, OSError):
        logging.exception("Could not read blog posts")
        return []


def all_posts():
    return _select("ORDER BY published, COALESCE(published_at, updated_at) DESC, id DESC")


def get_post(post_id):
    posts = _select("WHERE id = ?", (post_id,))
    return _with_html(posts[0]) if posts else None


def get_published(slug):
    """Return (post, newer, older), or None when nothing published has this slug."""
    posts = published_posts()
    for index, post in enumerate(posts):
        if post["slug"] == slug:
            newer = posts[index - 1] if index else None
            older = posts[index + 1] if index + 1 < len(posts) else None
            return _with_html(post), newer, older
    return None


def clean(form):
    title = " ".join(form.get("title", "").split())
    slug = blog_markdown.slugify(form.get("slug", "")) or blog_markdown.slugify(title)[:80].strip("-")
    return {
        "title": title,
        "slug": slug,
        "summary": " ".join(form.get("summary", "").split()),
        "body": form.get("body", "").replace("\r\n", "\n").strip("\n"),
    }


def _validate(connection, fields, post_id, publish):
    errors = []
    if not fields["title"]:
        errors.append("Add a title.")
    elif len(fields["title"]) > MAX_TITLE:
        errors.append(f"Keep the title under {MAX_TITLE} characters.")
    if fields["title"] and not _SLUG.fullmatch(fields["slug"]):
        errors.append("Add an address using letters, numbers and dashes.")
    elif fields["slug"] in RESERVED_SLUGS:
        errors.append("That address is reserved. Choose another one.")
    elif connection.execute(
        "SELECT 1 FROM posts WHERE slug = ? AND id IS NOT ?", (fields["slug"], post_id)
    ).fetchone():
        errors.append("Another post already uses that address.")
    if len(fields["summary"]) > MAX_SUMMARY:
        errors.append(f"Keep the summary under {MAX_SUMMARY} characters.")
    if len(fields["body"]) > MAX_BODY:
        errors.append("The post is too long to save.")
    if publish and not fields["body"].strip():
        errors.append("Write something before publishing.")
    return errors


def save_post(post_id, fields, published=None):
    """Create or update a post and return its id. published=None keeps the current state."""
    with connect(create=True) as connection:
        current = connection.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
        live = published if published is not None else bool(current and current["published"])
        errors = _validate(connection, fields, post_id, live)
        if errors:
            raise InvalidPost(errors)
        now = _now().isoformat()
        # Unpublishing and publishing again keeps the original date.
        published_at = (current["published_at"] if current else None) or (now if live else None)
        values = (fields["slug"], fields["title"], fields["summary"], fields["body"], live, published_at, now)
        if current:
            connection.execute(
                "UPDATE posts SET slug = ?, title = ?, summary = ?, body = ?, published = ?, published_at = ?,"
                " updated_at = ? WHERE id = ?",
                (*values, post_id),
            )
            return post_id
        return connection.execute(
            "INSERT INTO posts (slug, title, summary, body, published, published_at, updated_at)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            values,
        ).lastrowid


def delete_post(post_id):
    with connect() as connection:
        if connection is None:
            return False
        return connection.execute("DELETE FROM posts WHERE id = ?", (post_id,)).rowcount > 0


def page_entries():
    """Published posts in the shape site_index.ENTRIES uses."""
    return [
        {"path": f"/blog/{post['slug']}", "title": post["title"], "summary": post["summary"], "section": "Blog"}
        for post in published_posts()
    ]
