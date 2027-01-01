"""Renders the Markdown subset blog posts use. Everything is escaped, so raw HTML shows as text."""

import re
import unicodedata
from html import escape

_SAFE_URL = re.compile(r"(?:https?://|mailto:|/(?!/)|#)", re.I)
_LINK_TARGET = r"\(\s*(?P<{0}>[^\s()]*(?:\([^\s()]*\)[^\s()]*)*)(?:\s+\"[^\"]*\")?\s*\)"
_INLINE = re.compile(
    r"\\(?P<escaped>[\\`*_{}\[\]()#+\-.!~|<>])"
    r"|(?P<ticks>`+)(?P<code>[^`]|[^`].*?[^`])(?P=ticks)(?!`)"
    r"|!\[(?P<alt>[^\]]*)\]" + _LINK_TARGET.format("src") +
    r"|\[(?P<text>(?:[^\[\]]|\[[^\]]*\])+)\]" + _LINK_TARGET.format("href") +
    r"|\*\*(?P<strong>(?=\S).+?)\*\*(?!\*)"
    r"|(?<!\w)__(?P<strong2>(?=\S).+?)__(?!\w)"
    r"|\*(?P<em>(?=[^\s*]).*?(?<=\S))\*"
    r"|(?<!\w)_(?P<em2>(?=[^\s_]).*?(?<=\S))_(?!\w)"
    r"|~~(?P<deleted>(?=\S).+?)~~"
    r"|(?P<url>https?://[^\s<>\"]*[^\s<>\".,;:!?)'\]*_])",
    re.S,
)
_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})\s*([\w+#.-]*)[^`]*$")
_HEADING = re.compile(r"^(#{1,6})\s+(.*?)(?:\s+#+)?\s*$")
_RULE = re.compile(r"^ {0,3}([-*_])(?:\s*\1){2,}\s*$")
_ITEM = re.compile(r"^( *)([-*+]|\d{1,9}[.)])\s+(.*)$")
_TABLE_RULE = re.compile(r"^\s*\|?\s*:?-+:?\s*(?:\|\s*:?-+:?\s*)*\|?\s*$")
_CELL_SPLIT = re.compile(r"(?<!\\)\|")
_MAX_DEPTH = 12


def slugify(text):
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")


def render(source):
    lines = source.replace("\r\n", "\n").replace("\r", "\n").expandtabs(4).split("\n")
    return _blocks(lines, set(), 0)


def _inline(text, depth=0):
    if depth > _MAX_DEPTH:
        return escape(text)
    out = []
    position = 0
    for match in _INLINE.finditer(text):
        out.append(escape(text[position : match.start()]))
        out.append(_inline_token(match, depth + 1))
        position = match.end()
    out.append(escape(text[position:]))
    return "".join(out)


def _inline_token(match, depth):
    token = match.groupdict()
    if token["escaped"]:
        return escape(token["escaped"])
    if token["code"]:
        return f"<code>{escape(token['code'].strip())}</code>"
    if token["src"] is not None:
        if not _SAFE_URL.match(token["src"]):
            return escape(match.group())
        return f'<img src="{escape(token["src"])}" alt="{escape(token["alt"])}" loading="lazy" />'
    if token["href"] is not None:
        if not _SAFE_URL.match(token["href"]):
            return escape(match.group())
        return f'<a href="{escape(token["href"])}">{_inline(token["text"], depth)}</a>'
    if token["url"]:
        return f'<a href="{escape(token["url"])}">{escape(token["url"])}</a>'
    for name, tag in (("strong", "strong"), ("strong2", "strong"), ("em", "em"), ("em2", "em"), ("deleted", "del")):
        if token[name]:
            return f"<{tag}>{_inline(token[name], depth)}</{tag}>"
    return escape(match.group())


def _heading_id(text, used):
    base = slugify(re.sub(r"[`*_~]|\]\([^)]*\)", "", text)) or "section"
    candidate, number = base, 2
    while candidate in used:
        candidate, number = f"{base}-{number}", number + 1
    used.add(candidate)
    return candidate


def _starts_block(lines, index):
    line = lines[index]
    return bool(
        _FENCE.match(line)
        or _HEADING.match(line)
        or _RULE.match(line)
        or _ITEM.match(line)
        or line.lstrip().startswith(">")
        or _is_table(lines, index)
    )


def _is_table(lines, index):
    return (
        "|" in lines[index]
        and index + 1 < len(lines)
        and "|" in lines[index + 1]
        and _TABLE_RULE.match(lines[index + 1]) is not None
    )


def _cells(line):
    line = line.strip()
    line = line[1:] if line.startswith("|") else line
    line = line[:-1] if line.endswith("|") and not line.endswith("\\|") else line
    return [cell.strip().replace("\\|", "|") for cell in _CELL_SPLIT.split(line)]


def _blocks(lines, used_ids, depth):
    if depth > _MAX_DEPTH:
        return f"<p>{escape(' '.join(lines))}</p>"
    out = []
    index = 0
    while index < len(lines):
        line = lines[index]
        if not line.strip():
            index += 1
            continue

        fence = _FENCE.match(line)
        if fence:
            index, html = _code_block(lines, index, fence)
        elif heading := _HEADING.match(line):
            # The post title is the page's only h1.
            level = min(max(len(heading[1]), 2), 4)
            html = f'<h{level} id="{_heading_id(heading[2], used_ids)}">{_inline(heading[2])}</h{level}>'
            index += 1
        elif _RULE.match(line):
            html = "<hr />"
            index += 1
        elif line.lstrip().startswith(">"):
            quoted = []
            while index < len(lines) and lines[index].lstrip().startswith(">"):
                quoted.append(re.sub(r"^\s*> ?", "", lines[index]))
                index += 1
            html = f"<blockquote>{_blocks(quoted, used_ids, depth + 1)}</blockquote>"
        elif _ITEM.match(line):
            index, html = _list(lines, index, used_ids, depth)
        elif _is_table(lines, index):
            index, html = _table(lines, index)
        else:
            paragraph = [line.strip()]
            index += 1
            while index < len(lines) and lines[index].strip() and not _starts_block(lines, index):
                paragraph.append(lines[index].strip())
                index += 1
            html = f"<p>{_inline(chr(10).join(paragraph))}</p>"
        out.append(html)
    return "\n".join(out)


def _code_block(lines, index, fence):
    marker = fence[1]
    code = []
    index += 1
    while index < len(lines):
        closing = lines[index].strip()
        if closing.startswith(marker) and not closing.strip(marker[0]):
            index += 1
            break
        code.append(lines[index])
        index += 1
    language = f' class="language-{escape(fence[2])}"' if fence[2] else ""
    return index, f"<pre><code{language}>{escape(chr(10).join(code))}</code></pre>"


def _list(lines, index, used_ids, depth):
    first = _ITEM.match(lines[index])
    indent = len(first[1])
    ordered = first[2][0].isdigit()
    items = []
    loose = False
    while index < len(lines):
        match = _ITEM.match(lines[index])
        if not match or len(match[1]) != indent or match[2][0].isdigit() != ordered or _RULE.match(lines[index]):
            break
        content_indent = len(lines[index]) - len(match[3])
        item = [match[3]]
        index += 1
        while index < len(lines):
            line = lines[index]
            if not line.strip():
                following = next((later for later in lines[index:] if later.strip()), "")
                if len(following) - len(following.lstrip()) <= indent:
                    break
                item.append("")
            elif len(line) - len(line.lstrip()) > indent:
                item.append(line[min(content_indent, len(line) - len(line.lstrip())) :])
            elif _starts_block(lines, index):
                break
            else:
                item.append(line.strip())
            index += 1
        items.append(item)
        after_gap = index
        while after_gap < len(lines) and not lines[after_gap].strip():
            after_gap += 1
        if after_gap > index and after_gap < len(lines):
            following = _ITEM.match(lines[after_gap])
            if following and len(following[1]) == indent and following[2][0].isdigit() == ordered:
                loose = True
                index = after_gap

    rendered = []
    for item in items:
        html = _blocks(item, used_ids, depth + 1)
        if not loose and "" not in item:
            html = re.sub(r"^<p>(.*?)</p>", r"\1", html, count=1, flags=re.S)
        rendered.append(f"<li>{html}</li>")
    tag = "ol" if ordered else "ul"
    start = int(first[2][:-1]) if ordered else 1
    attribute = f' start="{start}"' if start != 1 else ""
    return index, f"<{tag}{attribute}>{''.join(rendered)}</{tag}>"


def _table(lines, index):
    header = _cells(lines[index])
    index += 2
    head = "".join(f"<th>{_inline(cell)}</th>" for cell in header)
    rows = []
    while index < len(lines) and lines[index].strip() and "|" in lines[index]:
        cells = (_cells(lines[index]) + [""] * len(header))[: len(header)]
        rows.append("<tr>" + "".join(f"<td>{_inline(cell)}</td>" for cell in cells) + "</tr>")
        index += 1
    return index, f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table>"
