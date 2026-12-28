import re

import app as app_module
import jj_docs


def all_urls():
    return ["/jj"] + [f"/jj/{page['slug']}" for page in jj_docs.ready_pages()]


def test_every_page_has_a_unique_slug_summary_and_sources():
    slugs = [page["slug"] for page in jj_docs.PAGES]
    assert len(slugs) == len(set(slugs))
    for page in jj_docs.PAGES:
        assert re.fullmatch(r"[a-z][a-z-]*", page["slug"])
        assert page["kind"] in ("topic", "command")
        assert page["title"].strip()
        assert page["summary"].strip()
        assert page["sources"]


def test_a_page_can_name_its_own_template():
    assert jj_docs.page_template({"slug": "rebase"}) == "jj/rebase.html"
    index = next(page for page in jj_docs.PAGES if page["slug"] == "index")
    assert jj_docs.page_template(index) == "jj/commit-index.html"


def test_proto_messages_cover_seven_files():
    assert len(jj_docs.PROTO_MESSAGES) == 7
    assert all(names for names in jj_docs.PROTO_MESSAGES.values())


def test_protobufs_page_names_every_message_and_enum():
    if jj_docs.find_page("protobufs") is None:
        return
    client = app_module.app.test_client()

    body = client.get("/jj/protobufs").get_data(as_text=True)

    for filename, names in jj_docs.PROTO_MESSAGES.items():
        assert filename in body
        for name in names:
            leaf = name.split(".")[-1]
            assert re.search(rf"\b(message|enum) {re.escape(leaf)}\b", body), (filename, name)


def test_render_places_the_header_before_the_table_of_contents():
    def fake_render(template, **context):
        if template == "jj/base.html":
            return f"{context['intro']}|TOC|{context['content']}"
        return '<header><h1>T</h1></header><h2 id="a">A</h2><h2 id="b">B</h2>'

    html = jj_docs.render(None, fake_render)

    assert html.index("<h1>") < html.index("|TOC|") < html.index('id="a"')


def test_index_has_an_accessible_architecture_diagram():
    client = app_module.app.test_client()

    body = client.get("/jj").get_data(as_text=True)

    assert 'role="img"' in body
    assert '<title id="arch-title">' in body
    assert '<desc id="arch-desc">' in body


def test_diagram_titles_and_descriptions_are_plain_text():
    client = app_module.app.test_client()

    for url in all_urls():
        body = client.get(url).get_data(as_text=True)
        for tag, text in re.findall(r"<(title|desc)\b[^>]*>(.*?)</\1>", body, re.S):
            assert "<" not in text, (url, tag, text[:80])


def test_every_command_has_a_registry_page():
    slugs = {page["slug"] for page in jj_docs.PAGES if page["kind"] == "command"}

    for entry in jj_docs.COMMANDS:
        assert jj_docs.command_slug(entry["command"]) in slugs, entry["command"]
        assert entry["category"] in jj_docs.COMMAND_CATEGORIES
        assert entry["tier"] in ("A", "B", "C")
        assert entry["summary"].strip()


def test_command_slug_uses_dashes():
    assert jj_docs.command_slug("operation log") == "operation-log"
    assert jj_docs.command_slug("workspace update-stale") == "workspace-update-stale"
    assert jj_docs.command_slug("simplify_parents") == "simplify-parents"


def test_index_groups_commands_by_category():
    client = app_module.app.test_client()

    body = client.get("/jj").get_data(as_text=True)

    for number, category in enumerate(jj_docs.COMMAND_CATEGORIES, start=1):
        assert f'<h3 id="commands-{number}">{category}</h3>' in body


def test_ready_tier_a_command_pages_cover_every_section():
    tiers = {jj_docs.command_slug(entry["command"]): entry["tier"] for entry in jj_docs.COMMANDS}
    client = app_module.app.test_client()

    for page in jj_docs.ready_pages():
        if page["kind"] != "command" or tiers[page["slug"]] != "A" or page["slug"] == "fix":
            continue
        body = client.get(f"/jj/{page['slug']}").get_data(as_text=True)
        for anchor in ["cli", "configuration", "flow", "touchpoints", "transaction", "algorithm", "errors", "example"]:
            assert f'<h2 id="{anchor}"' in body, (page["slug"], anchor)
        assert body.count('role="img"') >= 2, page["slug"]


def test_ready_tier_b_command_pages_cover_every_section():
    tiers = {jj_docs.command_slug(entry["command"]): entry["tier"] for entry in jj_docs.COMMANDS}
    client = app_module.app.test_client()

    for page in jj_docs.ready_pages():
        if page["kind"] != "command" or tiers[page["slug"]] != "B":
            continue
        body = client.get(f"/jj/{page['slug']}").get_data(as_text=True)
        for anchor in ["cli", "configuration", "flow", "touchpoints", "reads", "algorithm", "errors", "example"]:
            assert f'<h2 id="{anchor}"' in body, (page["slug"], anchor)
        assert 'role="img"' in body, page["slug"]


def test_ready_tier_c_command_pages_cover_every_section():
    tiers = {jj_docs.command_slug(entry["command"]): entry["tier"] for entry in jj_docs.COMMANDS}
    client = app_module.app.test_client()

    for page in jj_docs.ready_pages():
        if page["kind"] != "command" or tiers[page["slug"]] != "C":
            continue
        body = client.get(f"/jj/{page['slug']}").get_data(as_text=True)
        for anchor in ["cli", "flow", "touchpoints"]:
            assert f'<h2 id="{anchor}"' in body, (page["slug"], anchor)
        assert 'role="img"' in body, page["slug"]
