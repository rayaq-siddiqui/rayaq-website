"""Schema.org descriptions of pages, for search engines. Say nothing here that the page doesn't show."""

import resume_data
import site_index

OWNER_NAME = "Rayaq Siddiqui"
OWNER_ID = site_index.absolute_url("/#person")
# Posts may credit an AI model, which must not be described as a person.
SOFTWARE_AUTHORS = {"Claude", "Codex"}


def _document(content):
    return {"@context": "https://schema.org", **content}


def _owner():
    return {"@type": "Person", "@id": OWNER_ID, "name": OWNER_NAME, "url": site_index.absolute_url("/")}


def home(image):
    job = resume_data.EXPERIENCES[0]
    person = {
        **_owner(),
        "image": image,
        "jobTitle": job["role"],
        "worksFor": {"@type": "Organization", "name": job["company"]},
        "alumniOf": {"@type": "CollegeOrUniversity", "name": resume_data.EDUCATION["school"]},
        "sameAs": [resume_data.CONTACT["linkedin"], resume_data.CONTACT["github"]],
    }
    url = site_index.absolute_url("/")
    return _document(
        {
            "@graph": [
                {"@type": "WebSite", "name": OWNER_NAME, "alternateName": "rayaq.ca", "url": url},
                {"@type": "ProfilePage", "url": url, "mainEntity": person},
            ]
        }
    )


def breadcrumbs(*trail):
    """Describe the way to a page from (name, path) pairs, home first and the page itself last."""
    return _document(
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": position, "name": name, "item": site_index.absolute_url(path)}
                for position, (name, path) in enumerate(trail, start=1)
            ],
        }
    )


def _author(name):
    if name == OWNER_NAME:
        return _owner()
    return {"@type": "SoftwareApplication" if name in SOFTWARE_AUTHORS else "Person", "name": name}


def blog_post(post, image):
    url = site_index.absolute_url(f"/blog/{post['slug']}")
    details = {
        "@type": "BlogPosting",
        "headline": post["title"],
        "description": post["summary"],
        "image": image,
        "url": url,
        "mainEntityOfPage": url,
        "datePublished": post["published_at"].isoformat() if post["published_at"] else None,
        "dateModified": post["edited_at"].isoformat() if post["edited_at"] else None,
        "author": [_author(name) for name in post["authors"]],
    }
    return _document({key: value for key, value in details.items() if value})
