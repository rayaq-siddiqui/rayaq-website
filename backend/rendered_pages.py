import compression

# Reference pages are a pure function of their slug for the life of the process: templates and
# static assets only change on a deploy, which restarts it. Only successful renders are kept, so
# the cache is bounded by the number of ready pages and unknown slugs never grow it.
# Pages are kept gzipped: nearly every client accepts gzip, so a request costs no compression, and
# the cache takes a fraction of the memory. The rare client without gzip pays for a decompress.
_pages = {}


def get_gzipped(key, build):
    page = _pages.get(key)
    if page is None:
        html = build()
        if html is not None:
            page = compression.compress(html.encode())
            _pages[key] = page
    return page


def clear():
    _pages.clear()
