import pytest

from blog_markdown import render, slugify


@pytest.mark.parametrize(
    "source, html",
    [
        ("one\ntwo\n\nthree", "<p>one\ntwo</p>\n<p>three</p>"),
        ("**bold** and *em* and ~~gone~~", "<p><strong>bold</strong> and <em>em</em> and <del>gone</del></p>"),
        ("snake_case_name and 2 * 3 * 4", "<p>snake_case_name and 2 * 3 * 4</p>"),
        ("`a < b` and \\*literal\\*", "<p><code>a &lt; b</code> and *literal*</p>"),
        ("[site](https://rayaq.ca)", '<p><a href="https://rayaq.ca">site</a></p>'),
        ("see https://rayaq.ca/rml.", '<p>see <a href="https://rayaq.ca/rml">https://rayaq.ca/rml</a>.</p>'),
        ("# Title", '<h2 id="title">Title</h2>'),
        ("### Deep", '<h3 id="deep">Deep</h3>'),
        ("## Closed ##", '<h2 id="closed">Closed</h2>'),
        ("## Learning C#", '<h2 id="learning-c">Learning C#</h2>'),
        ("- a\n- b\n  1. c", "<ul><li>a</li><li>b\n<ol><li>c</li></ol></li></ul>"),
        ("3. a\n4. b", '<ol start="3"><li>a</li><li>b</li></ol>'),
        ("> quoted", "<blockquote><p>quoted</p></blockquote>"),
        ("---", "<hr />"),
        ("```cpp\nif (a < b) *x;\n```", '<pre><code class="language-cpp">if (a &lt; b) *x;</code></pre>'),
        ("```\nnever closed", "<pre><code>never closed</code></pre>"),
        ("", ""),
    ],
)
def test_renders_markdown(source, html):
    assert render(source) == html


def test_tables_pad_short_rows():
    html = render("| a | b |\n|---|---|\n| 1 |")
    assert "<th>a</th><th>b</th>" in html
    assert "<td>1</td><td></td>" in html


def test_an_escaped_pipe_stays_inside_its_cell():
    html = render("| a | b |\n|---|---|\n| `x \\| y` | p \\| q |")
    assert "<td><code>x | y</code></td><td>p | q</td>" in html


def test_repeated_headings_get_different_ids():
    html = render("## Same\n\n## Same")
    assert 'id="same"' in html and 'id="same-2"' in html


@pytest.mark.parametrize(
    "source",
    [
        "<script>alert(1)</script>",
        "<img src=x onerror=alert(1)>",
        "[x](javascript:alert(1))",
        "[x](JaVaScRiPt:alert(1))",
        "[x](data:text/html,<script>)",
        "[x](//evil.example)",
        "![x](javascript:alert(1))",
        '![" onerror="alert(1)](https://a.example/i.png)',
        '[x](https://a.example/"onmouseover="alert(1))',
        '```"><script>\nx\n```',
        "| <script> |\n|---|\n| <script> |",
        "## <script>",
    ],
)
def test_nothing_unsafe_reaches_the_page(source):
    html = render(source)
    assert "<script" not in html
    assert "<img src=x" not in html
    assert 'href="javascript' not in html.lower() and 'src="javascript' not in html.lower()
    assert 'href="data' not in html and 'href="//' not in html
    assert '" onerror=' not in html and '"onmouseover' not in html


def test_deep_nesting_does_not_crash():
    assert render(">" * 5000 + " deep")
    assert render("**a *b " * 3000)


def test_slugify():
    assert slugify("Héllo, C++ & World!") == "hello-c-world"
    assert slugify("日本") == ""
