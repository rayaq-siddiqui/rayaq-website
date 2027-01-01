import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

import blog
import blog_backup

SCRIPT = Path(__file__).resolve().parents[2] / "tools" / "backup_blog.sh"
PASSPHRASE = "a long test passphrase, not a real one"


def add_post(slug, body="Words", published=True):
    form = {"title": slug, "summary": "Short", "authors": "Claude", "slug": slug, "body": body}
    return blog.save_post(None, blog.clean(form), published)


def start_again():
    blog.database_path().unlink()


def test_a_backup_brings_back_every_post_on_a_new_server():
    blog.add_bundled_posts()
    add_post("public", "Café ☕ \\| | `x`")
    add_post("draft", published=False)
    backup = json.loads(json.dumps(blog_backup.dump()))
    start_again()
    assert set(blog_backup.restore(backup)) == {post["slug"] for post in backup["posts"]}
    assert blog_backup.dump() == backup
    assert blog.add_bundled_posts() == []
    assert blog_backup.restore(backup) == []


def test_restoring_keeps_whichever_copy_is_newer():
    add_post("edited-since", "Old")
    add_post("older-here", "New")
    backup = blog_backup.dump()
    with blog.connect() as connection:
        connection.execute("UPDATE posts SET body = 'Newest', updated_at = '2999-01-01' WHERE slug = 'edited-since'")
        connection.execute("UPDATE posts SET body = 'Stale', updated_at = '2001-01-01' WHERE slug = 'older-here'")
    assert blog_backup.restore(backup) == ["older-here"]
    assert {post["slug"]: post["body"] for post in blog_backup.dump()["posts"]} == {
        "edited-since": "Newest",
        "older-here": "New",
    }


def test_a_backup_leaves_out_everything_about_signing_in():
    add_post("public")
    with blog.connect() as connection:
        connection.execute("INSERT INTO settings VALUES ('password_hash', 'very-secret')")
        connection.execute("INSERT INTO sessions VALUES ('token-secret', 'csrf-secret', 1)")
    assert "secret" not in json.dumps(blog_backup.dump())


def test_a_missing_blog_is_an_error_and_not_an_empty_backup():
    with pytest.raises(blog_backup.BackupError):
        blog_backup.dump()
    assert not blog.database_path().exists()


@pytest.fixture
def backups(tmp_path):
    if not shutil.which("gpg"):
        pytest.skip("gpg is not installed")
    origin, clone = tmp_path / "origin.git", tmp_path / "clone"
    env = {**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}

    def git(*arguments, cwd=clone):
        return subprocess.run(["git", *arguments], cwd=cwd, env=env, check=True, capture_output=True).stdout

    git("init", "-q", "--bare", str(origin), cwd=tmp_path)
    git("clone", "-q", str(origin), str(clone), cwd=tmp_path)
    (clone / "code.py").write_text("code")
    git("add", ".")
    git("-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "-m", "start")

    def run(content, passphrase=PASSPHRASE):
        dump = tmp_path / "blog.json"
        dump.write_text(content)
        return subprocess.run(
            [str(SCRIPT), str(dump)],
            cwd=clone,
            env={**env, "BLOG_BACKUP_PASSPHRASE": passphrase},
            capture_output=True,
            text=True,
            timeout=60,
        )

    def saved():
        return git("show", "blog-backups:blog.json.gpg", cwd=origin)

    run.saved = saved
    run.count = lambda: int(git("rev-list", "--count", "blog-backups", cwd=origin))
    run.files = lambda: git("ls-tree", "-r", "--name-only", "blog-backups", cwd=origin).decode().split()
    run.branches = lambda: git("branch", "--list", "blog-backups", cwd=origin)
    return run


def test_the_script_saves_only_encrypted_changes(backups, tmp_path):
    first, second = '{"posts": ["first words"]}', '{"posts": ["second words"]}'
    for content, count in [(first, 1), (first, 1), (second, 2)]:
        result = backups(content)
        assert result.returncode == 0, result.stderr
        assert "words" not in result.stdout + result.stderr
        assert backups.count() == count
    assert backups.files() == ["blog.json.gpg"]
    assert b"words" not in backups.saved()
    opened = subprocess.run(
        ["gpg", "--homedir", str(tmp_path), "--batch", "--pinentry-mode", "loopback", "--passphrase", PASSPHRASE, "-d"],
        input=backups.saved(),
        capture_output=True,
    )
    assert opened.stdout.decode() == second


@pytest.mark.parametrize(
    "content, passphrase",
    [('{"posts": ["a"]}', ""), ('{"posts": ["a"]}', "short"), ('{"posts": []}', PASSPHRASE), ("", PASSPHRASE)],
)
def test_the_script_refuses_to_save_a_bad_backup(backups, content, passphrase):
    assert backups(content, passphrase).returncode == 1
    assert backups.branches() == b""
