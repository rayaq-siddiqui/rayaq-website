"""Copy the blog out of its database and back: `blog_backup.py dump > blog.json`, `blog_backup.py restore < blog.json`."""

import json
import sys

import blog

_COLUMNS = ("slug", "title", "summary", "authors", "body", "published", "published_at", "updated_at")


class BackupError(Exception):
    pass


def dump():
    """Every post, drafts included. The password hash and the sign-in sessions stay on the server."""
    with blog.connect() as connection:
        if connection is None:
            raise BackupError(f"There is no blog at {blog.database_path()}")
        posts = connection.execute(f"SELECT {', '.join(_COLUMNS)} FROM posts ORDER BY slug").fetchall()
        bundled = connection.execute("SELECT key, value FROM settings WHERE key LIKE 'bundled:%' ORDER BY key")
        return {"posts": [dict(post) for post in posts], "bundled": dict(bundled.fetchall())}


def restore(backup):
    """Add the posts that are missing and replace the older ones. Nothing is deleted."""
    changed = []
    with blog.connect(create=True) as connection:
        for post in backup["posts"]:
            row = {column: post[column] for column in _COLUMNS}
            live = connection.execute("SELECT updated_at FROM posts WHERE slug = ?", (row["slug"],)).fetchone()
            if live and live["updated_at"] >= row["updated_at"]:
                continue
            connection.execute(
                f"INSERT INTO posts ({', '.join(_COLUMNS)}) VALUES ({', '.join(f':{c}' for c in _COLUMNS)})"
                f" ON CONFLICT (slug) DO UPDATE SET {', '.join(f'{c} = excluded.{c}' for c in _COLUMNS[1:])}",
                row,
            )
            changed.append(row["slug"])
        # Without these markers the next deploy would try to publish the bundled posts a second time.
        connection.executemany(
            "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
            [item for item in backup["bundled"].items() if item[0].startswith("bundled:")],
        )
    return changed


def main(arguments):
    if arguments == ["dump"]:
        print(json.dumps(dump(), indent=1, ensure_ascii=False))
    elif arguments == ["restore"]:
        changed = restore(json.load(sys.stdin))
        print("\n".join(f"Restored /blog/{slug}" for slug in changed) or "Nothing to restore")
    else:
        raise BackupError("Usage: blog_backup.py dump | restore")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except BackupError as error:
        sys.exit(str(error))
