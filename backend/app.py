import time

from flask import Flask, Response, abort, jsonify, render_template, request

import blog
import blog_routes
import cloudmesh_docs
import compression
import jj_docs
import jj_dojo_docs
import jj_vfs_docs
import jj_cloud_docs
import leetcode_docs
import ml_models_docs
import rendered_pages
import rml_docs
import resume_data
import site_index
import site_search
import static_assets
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


@app.url_defaults
def version_static_urls(endpoint, values):
    if endpoint == "static":
        static_assets.add_version(app.static_folder, values)


@app.context_processor
def site_context():
    return {
        "site_url": site_index.absolute_url,
        "site_sections": site_index.SECTIONS,
        "icon_for": site_index.icon_for,
    }


@app.after_request
def compress_response(response):
    return compression.compress_response(request, response)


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


@app.route("/jj", defaults={"slug": None})
@app.route("/jj/<slug>")
def jj(slug):
    return reference_page(("jj", slug), lambda: jj_docs.render(slug, render_template))


@app.route("/jj-dojo", defaults={"slug": None})
@app.route("/jj-dojo/<slug>")
def jj_dojo(slug):
    return reference_page(("jj-dojo", slug), lambda: jj_dojo_docs.render(slug, render_template))


@app.route("/jj-vfs-poc", defaults={"slug": None})
@app.route("/jj-vfs-poc/<slug>")
def jj_vfs(slug):
    return reference_page(("jj-vfs-poc", slug), lambda: jj_vfs_docs.render(slug, render_template))


@app.route("/jj-commit-cloud-poc", defaults={"slug": None})
@app.route("/jj-commit-cloud-poc/<slug>")
def jj_cloud(slug):
    return reference_page(("jj-commit-cloud-poc", slug), lambda: jj_cloud_docs.render(slug, render_template))


@app.route("/cloudmesh", defaults={"slug": None})
@app.route("/cloudmesh/<slug>")
def cloudmesh(slug):
    return reference_page(("cloudmesh", slug), lambda: cloudmesh_docs.render(slug, render_template))


@app.route("/rml", defaults={"slug": None})
@app.route("/rml/<slug>")
def rml(slug):
    return reference_page(("rml", slug), lambda: rml_docs.render(slug, render_template))


@app.route("/ml-models", defaults={"slug": None})
@app.route("/ml-models/<slug>")
def ml_models(slug):
    return reference_page(("ml-models", slug), lambda: ml_models_docs.render(slug, render_template))


@app.route("/leetcode", defaults={"slug": None})
@app.route("/leetcode/<slug>")
def leetcode(slug):
    return reference_page(("leetcode", slug), lambda: leetcode_docs.render(slug, render_template))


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
    return render_template("404.html", sections=site_index.SECTIONS), 404


@app.route("/health")
def health():
    return {"status": "ok"}, 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000)
