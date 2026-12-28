import sqlite3
from datetime import timedelta

import pytest

import app as app_module
import blog
import blog_auth
import visits

PASSWORD = "correct horse battery"
BROWSER = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/140.0.0.0 Safari/537.36"


@pytest.fixture
def client(blog_data_dir):
    blog_data_dir.mkdir()
    return app_module.app.test_client()


def view(client, path, **headers):
    response = client.get(path, headers={"User-Agent": BROWSER, **{k.replace("_", "-"): v for k, v in headers.items()}})
    response.close()
    return response


def stored():
    if not visits.database_path().exists():
        return {}
    with sqlite3.connect(visits.database_path()) as connection:
        return dict(connection.execute("SELECT path, SUM(count) FROM views GROUP BY path"))


def publish(title):
    return blog.save_post(None, blog.clean({"title": title, "body": "Hello"}), published=True)


def test_public_pages_are_counted_by_path(client):
    publish("First post")
    for path in ["/", "/resume", "/rml", "/rml", "/jj/revsets", "/weather/tokyo", "/blog", "/blog/first-post"]:
        assert view(client, path).status_code == 200
    assert stored() == {
        "/": 1, "/resume": 1, "/rml": 2, "/jj/revsets": 1, "/weather/tokyo": 1, "/blog": 1, "/blog/first-post": 1,
    }


def test_the_query_string_is_never_stored(client):
    view(client, "/weather?q=my+home+town")
    assert stored() == {"/weather": 1}


@pytest.mark.parametrize(
    "path", ["/nope", "/blog/nope", "/search?q=jj", "/health", "/sitemap.xml", "/blog/feed.xml", "/blog/admin/login"]
)
def test_anything_else_is_not_counted(client, path):
    view(client, path)
    assert stored() == {}


@pytest.mark.parametrize(
    "agent",
    [
        "",
        "curl/8.5.0",
        "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 HeadlessChrome/140.0.0.0 Safari/537.36",
    ],
)
def test_bots_are_not_counted(client, agent):
    view(client, "/", User_Agent=agent)
    assert stored() == {}


def test_prefetches_and_background_requests_are_not_counted(client):
    view(client, "/", Sec_Purpose="prefetch")
    view(client, "/", Sec_Fetch_Dest="empty")
    client.head("/", headers={"User-Agent": BROWSER}).close()
    assert stored() == {}


def test_counting_sets_no_cookie_and_stores_only_day_path_and_count(client):
    assert "Set-Cookie" not in view(client, "/").headers
    with sqlite3.connect(visits.database_path()) as connection:
        assert [column[1] for column in connection.execute("PRAGMA table_info(views)")] == ["day", "path", "count"]
    assert visits.database_path().stat().st_mode & 0o777 == 0o600


def test_a_broken_database_never_breaks_a_page(client):
    visits.database_path().write_text("this is not a database, just some text that is long enough")
    assert view(client, "/").status_code == 200
    assert visits.report()["month"] == 0


def test_nothing_is_written_without_a_blog_directory(blog_data_dir):
    view(app_module.app.test_client(), "/")
    assert not blog_data_dir.exists()


def add(path, days_ago, count):
    day = (visits._today() - timedelta(days=days_ago)).isoformat()
    connection = visits._connect()
    with connection:
        connection.execute("INSERT INTO views VALUES (?, ?, ?)", (day, path, count))
    connection.close()


def test_report_groups_pages_into_sections_and_windows(client):
    add("/jj", 0, 2)
    add("/jj/revsets", 6, 3)
    add("/jj/revsets", 7, 4)
    add("/rml", 29, 5)
    add("/rml", 30, 100)
    report = visits.report()
    assert (report["today"], report["week"], report["month"]) == (2, 5, 14)
    assert len(report["days"]) == 30
    assert report["busiest"]["count"] == 5
    sections = {section["path"]: (section["week"], section["month"]) for section in report["sections"]}
    assert sections["/jj"] == (5, 9)
    assert sections["/rml"] == (0, 5)
    assert sections["/leetcode"] == (0, 0)
    assert [section["path"] for section in report["sections"]][:2] == ["/jj", "/rml"]
    assert [page["path"] for page in report["pages"]] == ["/jj/revsets", "/rml", "/jj"]


def test_only_the_signed_in_owner_sees_the_counts(client):
    blog_auth._failures.clear()
    blog_auth.set_password(PASSWORD)
    assert client.get("/blog/admin/visits").status_code == 302
    client.post("/blog/admin/login", data={"password": PASSWORD})
    assert "Nothing counted yet" in client.get("/blog/admin/visits").get_data(as_text=True)
    add("/jj/revsets", 0, 1234)
    page = client.get("/blog/admin/visits").get_data(as_text=True)
    assert "1,234 views" in page
    assert 'href="/jj/revsets"' in page
    view(client, "/blog")
    assert "/blog" not in stored()
