import re

import site_index
from weather_cities import without_accents

MAX_QUERY_LENGTH = 100
_WORDS = re.compile(r"[a-z0-9+#]+")


def _words(text):
    return _WORDS.findall(without_accents(text))


def _prepare(entry):
    return entry, " ".join(_words(entry["title"])), _words(entry["title"]), _words(entry["summary"]), _words(
        entry["section"]
    )


_PREPARED = [_prepare(entry) for entry in site_index.ENTRIES]


def _term_score(term, title, summary, section):
    if term in title:
        return 12
    if any(word.startswith(term) for word in title):
        return 8
    if len(term) > 2 and any(term in word for word in title):
        return 5
    if term in summary:
        return 4
    if any(word.startswith(term) for word in summary):
        return 3
    if any(word.startswith(term) for word in section):
        return 2
    return 0


def search(query, extra_entries=(), limit=30):
    terms = _words(query[:MAX_QUERY_LENGTH])
    if not terms:
        return []
    phrase = " ".join(terms)
    scored = []
    prepared = [*_PREPARED, *map(_prepare, extra_entries)]
    for position, (entry, title_text, title, summary, section) in enumerate(prepared):
        scores = [_term_score(term, title, summary, section) for term in terms]
        if not all(scores):
            continue
        score = sum(scores)
        if title_text == phrase:
            score += 30
        elif title_text.startswith(phrase):
            score += 10
        if entry["section"] in ("Section", "Site"):
            score += 4
        scored.append((-score, position, entry))
    scored.sort(key=lambda item: item[:2])
    return [entry for _, _, entry in scored[:limit]]
