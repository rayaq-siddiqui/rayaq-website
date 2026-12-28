import re
from datetime import date

import app as app_module
import rml_docs

DECODER_ANCHORS = [
    "config", "weights", "forward-pass", "attention-kv-cache", "rope", "moe", "families",
]


def test_pin_is_well_formed():
    assert re.fullmatch(r"[0-9a-f]{40}", rml_docs.UPSTREAM["commit"])
    date.fromisoformat(rml_docs.UPSTREAM["commit_date"])
    date.fromisoformat(rml_docs.UPSTREAM["analyzed_on"])
    assert re.fullmatch(r"\d+\.\d+\.\d+", rml_docs.UPSTREAM["version"])
    assert rml_docs.UPSTREAM["license"] == "Apache-2.0"
    assert rml_docs.UPSTREAM["repo"] == "https://github.com/rayaq-siddiqui/rml"


def test_titles_and_summaries_are_unique():
    for field in ("title", "summary"):
        values = [page[field] for page in rml_docs.PAGES]
        assert len(values) == len(set(values))


def test_pages_are_in_group_order():
    positions = [rml_docs.GROUPS.index(page["group"]) for page in rml_docs.PAGES]
    assert positions == sorted(positions)


def test_source_and_tree_urls_are_pinned():
    sha = rml_docs.UPSTREAM["commit"]
    base = f"https://github.com/rayaq-siddiqui/rml/blob/{sha}/rml/core/tensor.h"

    assert rml_docs.source_url("rml/core/tensor.h") == base
    assert rml_docs.source_url("rml/core/tensor.h", 3) == f"{base}#L3"
    assert rml_docs.source_url("rml/core/tensor.h", 3, 9) == f"{base}#L3-L9"
    assert rml_docs.tree_url("rml/core") == f"https://github.com/rayaq-siddiqui/rml/tree/{sha}/rml/core"
    assert rml_docs.tree_url() == f"https://github.com/rayaq-siddiqui/rml/tree/{sha}"


def test_ml_models_link_only_links_ready_pages(monkeypatch):
    monkeypatch.setattr(rml_docs.ml_models_docs, "find_page", lambda slug: {"slug": slug} if slug == "a" else None)

    assert str(rml_docs.ml_models_link("a", "A")) == '<a href="/ml-models/a">A</a>'
    assert str(rml_docs.ml_models_link("b", "B<")) == "B&lt;"


def test_page_link_only_links_ready_pages(monkeypatch):
    monkeypatch.setattr(rml_docs, "find_page", lambda slug: {"slug": slug} if slug == "a" else None)

    assert str(rml_docs.page_link("a", "A")) == '<a href="/rml/a">A</a>'
    assert str(rml_docs.page_link("a", "A", "#x")) == '<a href="/rml/a#x">A</a>'
    assert str(rml_docs.page_link("b", "B<")) == "B&lt;"


def test_every_module_and_example_is_claimed_by_a_page():
    for module in rml_docs.MODULES:
        assert rml_docs.pages_for(module), module
    sources = [source for page in rml_docs.PAGES for source in page["sources"]]
    for example in rml_docs.EXAMPLES:
        assert any(
            source == "examples" or source == f"examples/{example}" for source in sources
        ), example


def test_modules_and_examples_are_unique():
    assert len(rml_docs.EXAMPLES) == len(set(rml_docs.EXAMPLES))
    for module, stems in rml_docs.MODULES.items():
        assert module.startswith("rml/")
        assert len(stems) == len(set(stems)), module


def test_index_diagram_is_accessible():
    client = app_module.app.test_client()

    body = client.get("/rml").get_data(as_text=True)

    svg = body[body.index("<svg"):body.index("</svg>")]
    assert 'role="img"' in svg
    assert "<title" in svg
    assert "<desc" in svg


def test_decoder_page_has_its_sections_and_diagrams():
    if rml_docs.find_page("decoder") is None:
        return
    client = app_module.app.test_client()

    body = client.get("/rml/decoder").get_data(as_text=True)

    positions = [body.index(f'<h2 id="{anchor}"') for anchor in DECODER_ANCHORS]
    assert positions == sorted(positions)
    assert body.count("<svg viewBox") >= 2


def test_inference_stack_leads_the_section():
    assert rml_docs.GROUPS[0] == "Inference stack"
    assert rml_docs.PAGES[0]["slug"] == "stack"


def test_stack_page_has_its_layer_diagram():
    if rml_docs.find_page("stack") is None:
        return
    client = app_module.app.test_client()

    body = client.get("/rml/stack").get_data(as_text=True)

    assert "<svg viewBox" in body
