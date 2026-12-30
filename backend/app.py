import time

from flask import Flask, Response, abort, jsonify, redirect, render_template, request, url_for

import blog
import blog_routes
import compression
import family_clock
import rendered_pages
import resume_data
import rml_docs
import security_headers
import site_index
import site_search
import static_assets
import structured_data
import visits
import weather
import weather_cities
import weather_view

app = Flask(
    __name__,
    static_folder="../frontend/static",
    template_folder="../frontend/templates",
)
# Asset URLs carry the file's mtime, so a deploy that changes a file changes its URL.
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = static_assets.MAX_AGE_SECONDS
app.register_blueprint(blog_routes.pages)
app.register_blueprint(family_clock.pages)


@app.before_request
def use_one_address():
    address = site_index.preferred_url(request.url)
    return redirect(address, code=308) if address else None


@app.url_defaults
def version_static_urls(endpoint, values):
    if endpoint == "static":
        static_assets.add_version(app.static_folder, values)


@app.context_processor
def site_context():
    return {
        "site_url": site_index.absolute_url,
        "site_sections": site_index.SECTIONS,
        "reference_paths": site_index.REFERENCE_PATHS,
        "icon_for": site_index.icon_for,
        "preview_for": site_index.preview_for,
        "structured_data": structured_data,
    }


@app.after_request
def compress_response(response):
    return compression.compress_response(request, response)


@app.after_request
def add_security_headers(response):
    return security_headers.add_headers(response)


@app.after_request
def count_page_view(response):
    return visits.count_after(request, response, signed_in=blog_routes.SESSION_COOKIE in request.cookies)


def reference_page(key, build):
    page = rendered_pages.get_gzipped(key, build)
    if page is None:
        abort(404)
    if compression.accepts_gzip(request):
        response = Response(page, mimetype="text/html")
        response.headers["Content-Encoding"] = "gzip"
        return response
    return Response(compression.decompress(page), mimetype="text/html")


def resume_context():
    return dict(
        contact=resume_data.CONTACT,
        headline=resume_data.HEADLINE,
        location=resume_data.LOCATION,
        summary=resume_data.SUMMARY,
        education=resume_data.EDUCATION,
        experiences=resume_data.EXPERIENCES,
        projects=resume_data.PROJECTS,
        leadership=resume_data.LEADERSHIP,
        honors=resume_data.HONORS,
        certifications=resume_data.CERTIFICATIONS,
        skills=resume_data.SKILLS,
    )


@app.route("/")
def home():
    return render_template(
        "home.html",
        highlights=rml_docs.HIGHLIGHTS,
        posts=blog.published_posts(limit=10),
        references=site_index.REFERENCES,
        **resume_context(),
    )


@app.route("/weather", endpoint="weather")
def weather_map():
    now = time.time()
    state = weather.snapshot(now)
    query = request.args.get("q", "").strip()[:100]
    return render_template(
        "weather.html", loading=weather.is_loading(state, now), **weather_view.map_page(state, now, query)
    )


@app.route("/weather/<slug>")
def weather_city(slug):
    city = weather_cities.BY_SLUG.get(slug)
    if city is None:
        abort(404)
    now = time.time()
    state = weather.snapshot(now)
    return render_template(
        "weather_city.html", loading=weather.is_loading(state, now), **weather_view.city_page(state, city, now)
    )


@app.route("/resume")
def resume():
    return render_template("resume.html", **resume_context())


def add_section(path, docs):
    endpoint = docs.__name__.removesuffix("_docs")

    def view(slug):
        return reference_page((endpoint, slug), lambda: docs.render(slug, render_template))

    app.add_url_rule(path, endpoint, view, defaults={"slug": None})
    app.add_url_rule(f"{path}/<slug>", endpoint, view)


for section in site_index.SECTIONS:
    add_section(section["path"], section["docs"])


@app.route("/jj-commit-cloud-poc", defaults={"section": "jj_server"})
@app.route("/jj-commit-cloud-poc/<slug>", defaults={"section": "jj_server"})
@app.route("/jj-vfs-poc", defaults={"section": "jj_vfs"})
@app.route("/jj-vfs-poc/<slug>", defaults={"section": "jj_vfs"})
def renamed_section(section, slug=None):
    return redirect(url_for(section, slug=slug), code=301)


SHORT_LINKS = {"/search", "/cv", "/projects"}


@app.route("/cv")
def cv():
    return redirect(url_for("resume"), code=301)


@app.route("/projects")
def projects():
    return redirect("/#projects")


@app.route("/references")
def references():
    return render_template("references.html", references=site_index.references_with_pages())


@app.route("/search")
def search():
    query = request.args.get("q", "").strip()[: site_search.MAX_QUERY_LENGTH]
    return render_template(
        "search.html",
        query=query,
        results=site_search.search(query, blog.page_entries()),
        sections=site_index.SECTIONS,
    )


@app.route("/search.json")
def search_json():
    return jsonify(results=site_search.search(request.args.get("q", ""), blog.page_entries(), limit=8))


@app.route("/sitemap.xml")
def sitemap():
    xml = render_template("sitemap.xml", entries=[*site_index.ENTRIES, *blog.page_entries()])
    return Response(xml, mimetype="application/xml")


@app.route("/robots.txt")
def robots():
    return Response(render_template("robots.txt"), mimetype="text/plain")


@app.route("/favicon.ico")
def favicon():
    return app.send_static_file("chalk-icon.png")


@app.route("/apple-touch-icon.png")
@app.route("/apple-touch-icon-precomposed.png")
def touch_icon():
    return app.send_static_file("chalk-touch-icon.png")


@app.errorhandler(404)
def page_not_found(_error):
    path = site_index.corrected_path(request.path, {*SHORT_LINKS, *(post["path"] for post in blog.page_entries())})
    if path:
        query = request.query_string.decode()
        return redirect(f"{path}?{query}" if query else path, code=301)
    return render_template("404.html", sections=site_index.SECTIONS), 404


@app.route("/health")
def health():
    return {"status": "ok"}, 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000)
