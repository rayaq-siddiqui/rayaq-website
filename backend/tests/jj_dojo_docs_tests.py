import re

import app as app_module
import jj_dojo_docs


def test_protocol_types_are_unique_identifiers():
    assert len(jj_dojo_docs.PROTOCOL_TYPES) == len(set(jj_dojo_docs.PROTOCOL_TYPES))
    for name in jj_dojo_docs.PROTOCOL_TYPES:
        assert re.fullmatch(r"[A-Z]\w*", name)


def test_graph_protocol_names_every_protocol_type():
    if jj_dojo_docs.find_page("graph-protocol") is None:
        return
    client = app_module.app.test_client()

    body = client.get("/jj-dojo/graph-protocol").get_data(as_text=True)

    for name in jj_dojo_docs.PROTOCOL_TYPES:
        assert re.search(rf"\b{name}\b", body), name


def test_graph_layout_covers_every_required_section_with_diagrams():
    if jj_dojo_docs.find_page("graph-layout") is None:
        return
    client = app_module.app.test_client()

    body = client.get("/jj-dojo/graph-layout").get_data(as_text=True)

    for anchor in ["input", "pipeline", "lanes", "drawing", "ranges", "focus-mode", "worked-example", "invariants"]:
        assert f'<h2 id="{anchor}">' in body, anchor
    assert body.count('<svg viewBox') >= 2
    assert "preprocess_test.ts" in body


def test_graph_webview_covers_every_required_section_with_diagrams():
    if jj_dojo_docs.find_page("graph-webview") is None:
        return
    client = app_module.app.test_client()

    body = client.get("/jj-dojo/graph-webview").get_data(as_text=True)

    for anchor in ["shell", "rows", "top-bar", "search", "drag-and-drop", "context-menus", "resize", "safe-html", "styles"]:
        assert f'<h2 id="{anchor}">' in body, anchor
    assert body.count('<svg viewBox') >= 2
    for name in ["search_box_state", "search_highlighter", "safeHTML", "JjResizeController", "isNoopInsert"]:
        assert name in body, name


def test_icon_theme_covers_lookup_parsing_model_and_caching():
    if jj_dojo_docs.find_page("icon-theme") is None:
        return
    client = app_module.app.test_client()

    body = client.get("/jj-dojo/icon-theme").get_data(as_text=True)

    for anchor in ["locate", "parse", "model", "service", "caching", "tests", "gaps"]:
        assert f'<h2 id="{anchor}">' in body, anchor
    for name in ["IconTheme", "IconThemeDocument", "IconDefinition", "ThemeFont", "FileIcon", "FileFont", "jsonc-parser"]:
        assert name in body, name


def test_utils_covers_every_helper():
    if jj_dojo_docs.find_page("utils") is None:
        return
    client = app_module.app.test_client()

    body = client.get("/jj-dojo/utils").get_data(as_text=True)

    for anchor in ["hashmap", "hashset", "check", "dispose", "time", "gaps"]:
        assert f'<h2 id="{anchor}">' in body, anchor


def test_build_and_test_covers_bazel_tests_and_ci():
    if jj_dojo_docs.find_page("build-and-test") is None:
        return
    client = app_module.app.test_client()

    body = client.get("/jj-dojo/build-and-test").get_data(as_text=True)

    for anchor in ["module", "targets", "deps", "rules", "testing", "ci", "gaps"]:
        assert f'<h2 id="{anchor}">' in body, anchor
    for name in ["//:extension", "//:vsix", "jasmine_test", "installVscode", "addlicense"]:
        assert name in body, name


def test_roadmap_marks_planned_layers_and_landed_pieces():
    if jj_dojo_docs.find_page("roadmap") is None:
        return
    client = app_module.app.test_client()

    body = client.get("/jj-dojo/roadmap").get_data(as_text=True)

    for anchor in ["layers", "milestones", "subprocess-client", "file-system-watcher", "design", "gaps"]:
        assert f'<h2 id="{anchor}">' in body, anchor
    for name in ["ActionsQueue", "LocalFileSystemWatcher", "--no-integrate-operation", "--ignore-working-copy"]:
        assert name in body, name
    assert "dojo-planned-badge" in body
    assert "d-planned" in body
