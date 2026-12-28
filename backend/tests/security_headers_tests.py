import re
from pathlib import Path

import pytest

import security_headers
import site_index
from app import app

TEMPLATES = Path(app.root_path).parent / "frontend" / "templates"


@pytest.mark.parametrize("path", ["/", "/weather", "/jj", "/blog", "/health", "/search.json", "/static/style.css", "/nope"])
def test_every_response_carries_the_headers(path):
    response = app.test_client().get(path)
    for name, value in security_headers.HEADERS.items():
        assert response.headers.getlist(name) == [value]


def test_a_page_can_set_a_stricter_header():
    response = app.response_class()
    response.headers["Referrer-Policy"] = "same-origin"
    assert security_headers.add_headers(response).headers["Referrer-Policy"] == "same-origin"


def test_policy_does_not_allow_inline_or_outside_scripts():
    assert "script-src 'self';" in security_headers.CONTENT_SECURITY_POLICY


# The policy blocks these silently in the browser, so catch them here.
@pytest.mark.parametrize("path", [entry["path"] for entry in site_index.ENTRIES])
def test_pages_hold_nothing_the_policy_blocks(path):
    page = app.test_client().get(path).get_data(as_text=True)
    page = re.sub(r"<pre.*?</pre>|<code.*?</code>", "", page, flags=re.S)
    for tag in re.findall(r"<script\b[^>]*>", page):
        assert 'src="/static/' in tag or re.search(r'type="application/(ld\+)?json"', tag)
    assert not re.search(r"<[a-z][^>]*\son[a-z]+=", page)
    assert "javascript:" not in page
