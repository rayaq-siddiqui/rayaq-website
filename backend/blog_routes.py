import io
import json
import zipfile
from functools import wraps
from urllib.parse import urlsplit

from flask import Blueprint, Response, abort, g, make_response, redirect, render_template, request

import blog
import blog_auth
import blog_markdown

SESSION_COOKIE = "blog_session"
MAX_REQUEST_BYTES = 1_000_000
_LOCAL_HOSTS = {"localhost", "127.0.0.1"}

pages = Blueprint("blog", __name__, url_prefix="/blog")


@pages.route("")
def index():
    return render_template("blog/index.html", posts=blog.published_posts())


@pages.route("/feed.xml")
def feed():
    posts = [blog.get_post(post["id"]) for post in blog.published_posts(20)]
    return Response(render_template("blog/feed.xml", posts=posts), mimetype="application/atom+xml")


@pages.route("/<slug>")
def post(slug):
    found = blog.get_published(slug)
    if found is None:
        abort(404)
    current, newer, older = found
    return render_template("blog/post.html", post=current, newer=newer, older=older)


def _client():
    # Caddy appends the address it saw, so only the last entry can be trusted.
    forwarded = request.headers.get("X-Forwarded-For", "")
    return forwarded.split(",")[-1].strip() or request.remote_addr


def _private(response):
    response = make_response(response)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Robots-Tag"] = "noindex"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "same-origin"
    return response


def _is_cross_site():
    origin = request.headers.get("Origin")
    return origin is not None and urlsplit(origin).netloc != request.host


def admin_page(view):
    @wraps(view)
    def guarded(*args, **kwargs):
        if not blog_auth.is_configured():
            abort(404)
        g.csrf_token = blog_auth.csrf_token(request.cookies.get(SESSION_COOKIE))
        if g.csrf_token is None:
            return _private(redirect("/blog/admin/login"))
        if request.method == "POST":
            request.max_content_length = MAX_REQUEST_BYTES
            if _is_cross_site() or not blog_auth.csrf_matches(g.csrf_token, request.form.get("csrf_token", "")):
                abort(403)
        return _private(view(*args, **kwargs))

    return guarded


def _render_admin(template, **context):
    return render_template(template, csrf_token=g.csrf_token, **context)


@pages.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if not blog_auth.is_configured():
        abort(404)
    if request.method == "GET":
        if blog_auth.csrf_token(request.cookies.get(SESSION_COOKIE)):
            return _private(redirect("/blog/admin"))
        return _private(render_template("blog/admin_login.html", error=None, csrf_token=""))

    request.max_content_length = MAX_REQUEST_BYTES
    if _is_cross_site():
        abort(403)
    client = _client()
    token = blog_auth.log_in(request.form.get("password", ""), client)
    if token is None:
        locked = blog_auth.is_locked_out(client)
        error = "Too many attempts. Try again in 15 minutes." if locked else "That password isn't right."
        page = render_template("blog/admin_login.html", error=error, csrf_token="")
        return _private((page, 429 if locked else 401))

    response = redirect("/blog/admin", code=303)
    response.set_cookie(
        SESSION_COOKIE,
        token,
        max_age=blog_auth.SESSION_SECONDS,
        path="/blog",
        secure=urlsplit(request.host_url).hostname not in _LOCAL_HOSTS,
        httponly=True,
        samesite="Strict",
    )
    return _private(response)


@pages.route("/admin/logout", methods=["POST"])
@admin_page
def admin_logout():
    blog_auth.log_out(request.cookies[SESSION_COOKIE])
    response = redirect("/blog/admin/login", code=303)
    response.delete_cookie(SESSION_COOKIE, path="/blog")
    return response


@pages.route("/admin")
@admin_page
def admin_index():
    return _render_admin("blog/admin_index.html", posts=blog.all_posts())


def _editor(post, errors=(), preview_html=None, status=200):
    page = _render_admin("blog/admin_edit.html", post=post, errors=list(errors), preview_html=preview_html)
    return page, status


def _edit(post):
    if request.method == "GET":
        return _editor(post)
    fields = blog.clean(request.form)
    draft = {**post, **fields}
    action = request.form.get("action", "save")
    if action == "preview":
        return _editor(draft, preview_html=blog_markdown.render(fields["body"]))
    try:
        post_id = blog.save_post(post["id"], fields, {"publish": True, "unpublish": False}.get(action))
    except blog.InvalidPost as invalid:
        return _editor(draft, errors=invalid.errors, status=422)
    return redirect(f"/blog/admin/{post_id}/edit", code=303)


@pages.route("/admin/new", methods=["GET", "POST"])
@admin_page
def admin_new():
    return _edit(
        dict(id=None, slug="", title="", summary="", body="", published=False, published_at=None, updated_at=None)
    )


@pages.route("/admin/<int:post_id>/edit", methods=["GET", "POST"])
@admin_page
def admin_edit(post_id):
    return _edit(blog.get_post(post_id) or abort(404))


@pages.route("/admin/<int:post_id>/delete", methods=["POST"])
@admin_page
def admin_delete(post_id):
    if not blog.delete_post(post_id):
        abort(404)
    return redirect("/blog/admin", code=303)


@pages.route("/admin/export")
@admin_page
def admin_export():
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
        for post in blog.all_posts():
            details = {
                "title": post["title"],
                "summary": post["summary"],
                "published": post["published"],
                "published_at": post["published_at"].isoformat() if post["published_at"] else None,
            }
            front_matter = "\n".join(f"{key}: {json.dumps(value)}" for key, value in details.items())
            bundle.writestr(f"{post['slug']}.md", f"---\n{front_matter}\n---\n\n{post['body']}\n")
    return Response(
        archive.getvalue(),
        mimetype="application/zip",
        headers={"Content-Disposition": "attachment; filename=blog-posts.zip"},
    )
