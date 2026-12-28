import io
import re
import sqlite3
import xml.etree.ElementTree as ElementTree
import zipfile

import pytest

import app as app_module
import blog
import blog_auth

PASSWORD = "correct horse battery"
ADMIN_PATHS = [
    "/blog/admin",
    "/blog/admin/login",
    "/blog/admin/new",
    "/blog/admin/1/edit",
    "/blog/admin/visits",
    "/blog/admin/export",
]


@pytest.fixture(autouse=True)
def clear_failures():
    blog_auth._failures.clear()


@pytest.fixture
def client():
    return app_module.app.test_client()


@pytest.fixture
def admin(client):
    blog_auth.set_password(PASSWORD)
    assert client.post("/blog/admin/login", data={"password": PASSWORD}).status_code == 303
    return client


def csrf(client):
    return re.search(r'name="csrf_token" value="([^"]+)"', client.get("/blog/admin/new").get_data(as_text=True))[1]


def submit(client, path, **fields):
    return client.post(path, data={"csrf_token": csrf(client), **fields})


def publish(title="First post", body="Hello **there**", **fields):
    return blog.save_post(None, blog.clean({"title": title, "body": body, **fields}), published=True)


def test_reading_never_creates_the_database(client, blog_data_dir):
    for path in ["/", "/blog", "/blog/feed.xml", "/search?q=rml", "/sitemap.xml"]:
        assert client.get(path).status_code == 200
    assert not blog_data_dir.exists()


def test_public_pages_survive_a_broken_database(client, blog_data_dir):
    blog_data_dir.mkdir()
    (blog_data_dir / "blog.db").write_text("this is not a database, just some text that is long enough")
    for path in ["/", "/blog", "/search?q=rml", "/sitemap.xml"]:
        assert client.get(path).status_code == 200


def test_database_is_private(blog_data_dir):
    publish()
    assert (blog_data_dir / "blog.db").stat().st_mode & 0o077 == 0
    assert blog_data_dir.stat().st_mode & 0o077 == 0


@pytest.mark.parametrize("path", ADMIN_PATHS)
def test_admin_does_not_exist_until_a_password_is_set(client, path):
    assert client.get(path).status_code == 404


@pytest.mark.parametrize("path", [path for path in ADMIN_PATHS if not path.endswith("login")])
def test_admin_needs_a_login(client, path):
    blog_auth.set_password(PASSWORD)
    publish()
    response = client.get(path)
    assert response.status_code == 302
    assert response.headers["Location"] == "/blog/admin/login"


@pytest.mark.parametrize("path", ["/blog/admin/new", "/blog/admin/1/edit", "/blog/admin/1/delete"])
def test_writes_need_a_login(client, path):
    blog_auth.set_password(PASSWORD)
    publish()
    client.post(path, data={"title": "Changed", "body": "x", "action": "publish"})
    assert [post["title"] for post in blog.all_posts()] == ["First post"]


def test_password_is_hashed_and_long_enough(blog_data_dir):
    with pytest.raises(ValueError):
        blog_auth.set_password("short")
    blog_auth.set_password(PASSWORD)
    assert PASSWORD.encode() not in (blog_data_dir / "blog.db").read_bytes()


def test_login_cookie_is_locked_down(client):
    blog_auth.set_password(PASSWORD)
    response = client.post("https://rayaq.ca/blog/admin/login", data={"password": PASSWORD})
    cookie = response.headers["Set-Cookie"]
    for attribute in ["Secure", "HttpOnly", "SameSite=Strict", "Path=/blog"]:
        assert attribute in cookie


def test_wrong_passwords_lock_out_one_address(client):
    blog_auth.set_password(PASSWORD)
    here, elsewhere = {"X-Forwarded-For": "6.6.6.6, 1.1.1.1"}, {"X-Forwarded-For": "2.2.2.2"}
    statuses = [
        client.post("/blog/admin/login", data={"password": "wrong"}, headers=here).status_code
        for _ in range(blog_auth.MAX_FAILURES)
    ]
    assert statuses == [401] * 4 + [429]
    spoofed = {"X-Forwarded-For": "7.7.7.7, 1.1.1.1"}
    assert client.post("/blog/admin/login", data={"password": PASSWORD}, headers=spoofed).status_code == 429
    assert client.post("/blog/admin/login", data={"password": PASSWORD}, headers=elsewhere).status_code == 303


def test_lockout_ends(client, monkeypatch):
    blog_auth.set_password(PASSWORD)
    for _ in range(blog_auth.MAX_FAILURES):
        blog_auth.log_in("wrong", "1.1.1.1")
    assert blog_auth.log_in(PASSWORD, "1.1.1.1") is None
    now = blog_auth.time.time()
    monkeypatch.setattr(blog_auth.time, "time", lambda: now + blog_auth.FAILURE_WINDOW_SECONDS + 1)
    assert blog_auth.log_in(PASSWORD, "1.1.1.1")


def test_changing_the_password_and_logging_out_end_sessions(admin):
    blog_auth.set_password("another long password")
    assert admin.get("/blog/admin").status_code == 302
    admin.post("/blog/admin/login", data={"password": "another long password"})
    token = admin.get_cookie("blog_session", path="/blog").value
    assert submit(admin, "/blog/admin/logout").status_code == 303
    assert blog_auth.csrf_token(token) is None


def test_sessions_expire(admin, monkeypatch):
    now = blog_auth.time.time()
    monkeypatch.setattr(blog_auth.time, "time", lambda: now + blog_auth.SESSION_SECONDS + 1)
    assert admin.get("/blog/admin").status_code == 302


def test_forged_requests_are_refused(admin):
    fields = {"title": "Forged", "body": "x", "action": "publish"}
    assert admin.post("/blog/admin/new", data=fields).status_code == 403
    assert admin.post("/blog/admin/new", data={**fields, "csrf_token": "é"}).status_code == 403
    signed = {**fields, "csrf_token": csrf(admin)}
    assert admin.post("/blog/admin/new", data=signed, headers={"Origin": "https://evil.example"}).status_code == 403
    login = {"password": PASSWORD}
    assert admin.post("/blog/admin/login", data=login, headers={"Origin": "null"}).status_code == 403
    assert blog.all_posts() == []
    assert admin.post("/blog/admin/new", data=signed, headers={"Origin": "http://localhost"}).status_code == 303


def test_admin_pages_are_not_cached_indexed_or_framed(admin):
    for path in ["/blog/admin", "/blog/admin/new"]:
        response = admin.get(path)
        assert response.headers["Cache-Control"] == "no-store"
        assert response.headers["X-Robots-Tag"] == "noindex"
        assert response.headers["X-Frame-Options"] == "DENY"


def test_public_pages_do_not_reveal_the_admin(client):
    publish()
    for path in ["/", "/blog", "/blog/first-post", "/robots.txt", "/sitemap.xml", "/search?q=admin"]:
        assert "/blog/admin" not in client.get(path).get_data(as_text=True)


def test_writing_publishing_and_deleting_a_post(admin):
    response = submit(admin, "/blog/admin/new", title="My draft", body="Some *text*", action="save")
    assert response.status_code == 303
    edit = response.headers["Location"]
    assert admin.get(edit).status_code == 200
    assert admin.get("/blog/my-draft").status_code == 404
    assert "My draft" not in admin.get("/blog").get_data(as_text=True)

    submit(admin, edit, title="My draft", slug="my-draft", body="Some *text*", action="publish")
    assert "Some <em>text</em>" in admin.get("/blog/my-draft").get_data(as_text=True)
    first_published = blog.published_posts()[0]["published_at"]

    submit(admin, edit, title="Renamed", slug="my-draft", body="New", action="save")
    assert "Renamed" in admin.get("/blog/my-draft").get_data(as_text=True)

    submit(admin, edit, title="Renamed", slug="my-draft", body="New", action="unpublish")
    assert admin.get("/blog/my-draft").status_code == 404
    submit(admin, edit, title="Renamed", slug="my-draft", body="New", action="publish")
    assert blog.published_posts()[0]["published_at"] == first_published

    assert submit(admin, edit.replace("/edit", "/delete")).status_code == 303
    assert blog.all_posts() == []
    assert admin.get(edit).status_code == 404


def test_preview_does_not_save(admin):
    response = submit(admin, "/blog/admin/new", title="T", body="**strong**", action="preview")
    assert response.status_code == 200
    assert "<strong>strong</strong>" in response.get_data(as_text=True)
    assert blog.all_posts() == []


@pytest.mark.parametrize(
    "fields, message",
    [
        ({"title": "", "body": "x"}, "Add a title."),
        ({"title": "日本", "body": "x"}, "Add an address"),
        ({"title": "Admin", "body": "x"}, "reserved"),
        ({"title": "First post", "body": "x"}, "already uses"),
        ({"title": "New", "body": " "}, "Write something"),
        ({"title": "New", "body": "x" * (blog.MAX_BODY + 1)}, "too long"),
    ],
)
def test_invalid_posts_keep_what_was_typed(admin, fields, message):
    publish()
    response = submit(admin, "/blog/admin/new", action="publish", **fields)
    assert response.status_code == 422
    assert message in response.get_data(as_text=True)
    assert len(blog.all_posts()) == 1


def test_published_posts_appear_across_the_site(client):
    publish("Older", "a")
    publish("Newer & <better>", "b", summary="About quokkas")
    blog.save_post(None, blog.clean({"title": "Secret draft", "body": "x"}))
    for path in ["/", "/blog", "/sitemap.xml", "/search?q=quokkas", "/blog/feed.xml"]:
        html = client.get(path).get_data(as_text=True)
        assert "/blog/newer-better" in html
        assert "<better>" not in html
        assert "secret-draft" not in html and "Secret draft" not in html
    assert client.get("/search.json?q=quokkas").json["results"][0]["path"] == "/blog/newer-better"
    assert "/blog/older" in client.get("/blog/newer-better").get_data(as_text=True)


@pytest.mark.parametrize("count", [1, 9, 10, 11, 16])
def test_homepage_shows_the_ten_latest_posts(client, count):
    for number in range(count):
        publish(f"Entry {number:02}")
    html = client.get("/").get_data(as_text=True)
    shown = re.findall(r'href="/blog/entry-(\d+)"', html)
    assert shown == [f"{number:02}" for number in reversed(range(count))][:10]


def test_posts_credit_their_authors(client):
    publish("Solo post")
    publish("Joint post", authors="Claude,  Rayaq Siddiqui")
    assert "By Rayaq Siddiqui<" in client.get("/blog/solo-post").get_data(as_text=True)
    assert "By Claude, co-authored by Rayaq Siddiqui<" in client.get("/blog/joint-post").get_data(as_text=True)
    feed = client.get("/blog/feed.xml").get_data(as_text=True)
    assert "<name>Claude</name>" in feed and "<name>Rayaq Siddiqui</name>" in feed


def test_authors_are_escaped(client):
    publish(authors="<b>Eve</b>")
    for path in ["/", "/blog/first-post", "/blog/feed.xml"]:
        assert "<b>Eve" not in client.get(path).get_data(as_text=True)


def test_authors_can_be_edited_in_the_admin(admin):
    submit(admin, "/blog/admin/new", title="Joint", body="Hi", authors="Claude, Rayaq Siddiqui", action="publish")
    post = blog.published_posts()[0]
    assert post["authors"] == ["Claude", "Rayaq Siddiqui"]
    form = admin.get(f"/blog/admin/{post['id']}/edit").get_data(as_text=True)
    assert 'value="Claude, Rayaq Siddiqui"' in form


def test_databases_from_before_authors_still_work(client):
    publish()
    with sqlite3.connect(blog.database_path()) as connection:
        connection.execute("ALTER TABLE posts DROP COLUMN authors")
    assert "By Rayaq Siddiqui<" in client.get("/blog/first-post").get_data(as_text=True)


def test_exported_posts_can_be_read_back():
    publish(title='A "quoted": title', body="Line one\n---\nLine two", authors="Claude, Rayaq Siddiqui")
    post = blog.published_posts()[0]
    form, published_at = blog.parse_export(blog.export_text(post))
    assert form["title"] == post["title"]
    assert form["authors"] == "Claude, Rayaq Siddiqui"
    assert form["body"].strip() == post["body"]
    assert published_at == post["published_at"].isoformat()


def test_bundled_posts_are_published_once(client):
    slugs = [path.stem for path in blog.BUNDLED_POSTS.glob("*.md")]
    assert "redesigning-this-site" in slugs
    assert blog.add_bundled_posts() == [f"Published /blog/{slug}" for slug in sorted(slugs)]
    for slug in slugs:
        assert client.get(f"/blog/{slug}").status_code == 200
    assert blog.add_bundled_posts() == []


def test_bundled_posts_stay_deleted():
    blog.add_bundled_posts()
    for post in blog.published_posts():
        blog.delete_post(post["id"])
    assert blog.add_bundled_posts() == []
    assert blog.published_posts() == []


@pytest.fixture
def ship(monkeypatch, tmp_path):
    """Ship a version of one bundled post, as a deploy would."""
    folder = tmp_path / "bundled"
    folder.mkdir()
    monkeypatch.setattr(blog, "BUNDLED_POSTS", folder)

    def deploy(body):
        (folder / "shipped.md").write_text(
            '---\ntitle: "Shipped"\nsummary: "Short"\nauthors: "Claude"\npublished: true\n'
            f'published_at: "2026-12-27T20:30:00-08:00"\n---\n\n{body}\n',
            encoding="utf-8",
        )
        return blog.add_bundled_posts()

    return deploy


def test_an_untouched_bundled_post_is_updated_once(ship):
    publish()
    other = blog.get_published("first-post")[0]
    assert ship("Old words") == ["Published /blog/shipped"]
    before = blog.get_published("shipped")[0]
    assert ship("New words") == ["Updated /blog/shipped"]
    assert blog.get_published("shipped")[0] == {**before, "body": "New words", "html": "<p>New words</p>"}
    assert ship("New words") == []
    assert blog.get_published("first-post")[0] == other


@pytest.mark.parametrize("change", [{"body": "Owner's words"}, {"title": "Owner's title"}, {"slug": "moved"}, {}])
def test_a_bundled_post_saved_in_the_admin_is_never_overwritten(ship, change):
    ship("Old words")
    form = {"title": "Shipped", "summary": "Short", "authors": "Claude", "slug": "shipped", "body": "Old words"}
    saved = {**form, **change}
    blog.save_post(blog.get_published("shipped")[0]["id"], blog.clean(saved), published=True)
    before = blog.published_posts()
    assert ship("New words") == []
    assert blog.published_posts() == before


def test_unpublished_and_deleted_bundled_posts_are_left_alone(ship):
    ship("Old words")
    post_id = blog.get_published("shipped")[0]["id"]
    form = {"title": "Shipped", "summary": "Short", "authors": "Claude", "slug": "shipped", "body": "Old words"}
    blog.save_post(post_id, blog.clean(form), published=False)
    assert ship("New words") == []
    assert blog.published_posts() == []
    blog.delete_post(post_id)
    assert ship("Newer words") == []


def test_post_page_has_link_preview_tags(client):
    publish(summary="A short summary")
    html = client.get("/blog/first-post").get_data(as_text=True)
    assert '<link rel="canonical" href="https://rayaq.ca/blog/first-post" />' in html
    assert '<meta name="description" content="A short summary"' in html
    assert html.count("<h1") == 1


def test_feed_is_valid_atom(client):
    publish(body="a < b & **c**")
    response = client.get("/blog/feed.xml")
    assert response.mimetype == "application/atom+xml"
    atom = "{http://www.w3.org/2005/Atom}"
    entry = ElementTree.fromstring(response.data).find(f"{atom}entry")
    assert entry.find(f"{atom}content").text == "<p>a &lt; b &amp; <strong>c</strong></p>"


def test_export_has_every_post(admin):
    publish()
    blog.save_post(None, blog.clean({"title": "A draft", "body": "x"}))
    archive = zipfile.ZipFile(io.BytesIO(admin.get("/blog/admin/export").data))
    assert sorted(archive.namelist()) == ["a-draft.md", "first-post.md"]
    assert "Hello **there**" in archive.read("first-post.md").decode()


def test_slugs_stay_unique_in_the_database():
    publish()
    with pytest.raises(sqlite3.IntegrityError), blog.connect() as connection:
        connection.execute("INSERT INTO posts (slug, title, summary, body, updated_at) VALUES ('first-post','','','','')")
