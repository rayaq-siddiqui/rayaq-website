import re
from html import unescape

_HEADING = re.compile(r'<h([23]) id="([^"]+)"[^>]*>(.*?)</h\1>', re.S)
_TAG = re.compile(r"<[^>]+>")


def pinned(url, start=None, end=None):
    if start is None:
        return url
    if end is None or end == start:
        return f"{url}#L{start}"
    return f"{url}#L{start}-L{end}"


def ready(pages):
    return [page for page in pages if page["ready"]]


def find(pages, slug):
    return next((page for page in ready(pages) if page["slug"] == slug), None)


def neighbours(pages, slug):
    around = [None, *ready(pages), None]
    for previous, page, following in zip(around, around[1:], around[2:]):
        if page["slug"] == slug:
            return previous, following
    return None, None


def table_of_contents(html):
    return [
        {"level": int(level), "id": anchor, "text": unescape(_TAG.sub("", text)).strip()}
        for level, anchor, text in _HEADING.findall(html)
    ]


def connections(pages, slug):
    by_slug = {page["slug"]: page for page in pages}
    return {
        "prerequisites": [by_slug[entry] for entry in by_slug[slug]["prerequisites"]],
        "leads_to": [page for page in pages if slug in page["prerequisites"]],
    }


def pages_by_area(areas, pages):
    return [
        {"area": area, "pages": [page for page in pages if page["area"] == area["slug"]]}
        for area in areas
    ]


def learning_path(steps, pages):
    by_slug = {page["slug"]: page for page in pages}
    return [
        {"title": step["title"], "pages": [by_slug[slug] for slug in step["slugs"]]}
        for step in steps
    ]


def template_names(module_globals):
    """Everything public in a module, with each CONSTANT also under its lowercase name."""
    public = {name: value for name, value in module_globals.items() if not name.startswith("_")}
    constants = {name.lower(): value for name, value in public.items() if name.isupper()}
    return {**constants, **public}


def render(directory, pages, slug, render_template, /, **extras):
    """Render a section's overview (slug None) or one page; None when the page isn't ready."""
    page = find(pages, slug) if slug is not None else None
    if slug is not None and page is None:
        return None

    previous, following = neighbours(pages, slug)
    context = {
        **extras,
        "page": page,
        "pages": pages,
        "ready_slugs": {entry["slug"] for entry in ready(pages)},
        "previous_page": previous,
        "next_page": following,
    }
    template = page.get("template", f"{directory}/{slug}.html") if page else f"{directory}/index.html"
    content = render_template(template, **context)
    intro, separator, body = content.partition("</header>")
    if not separator:
        intro, body = "", content
    return render_template(
        f"{directory}/base.html",
        section=directory,
        intro=intro + separator,
        content=body,
        toc=table_of_contents(body),
        **context,
    )
