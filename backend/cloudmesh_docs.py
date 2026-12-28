from markupsafe import Markup, escape

import reference_docs

ANALYZED_ON = "2026-12-28"

UPSTREAMS = {
    "CloudMesh": {
        "repo": "https://github.com/DCP-CloudMesh/CloudMesh",
        "commit": "c37240cb04ed33210b8c31ea56407db1293f8999",
        "commit_date": "2025-09-25",
    },
    "DistributedML": {
        "repo": "https://github.com/DCP-CloudMesh/DistributedML",
        "commit": "45c1de8d9d7bde34c0c8f31b90a9f51df544b009",
        "commit_date": "2025-03-02",
    },
    "PeerToPeer": {
        "repo": "https://github.com/DCP-CloudMesh/PeerToPeer",
        "commit": "0467bb8ef0d60ec676c0018b4d5ca045b6669282",
        "commit_date": "2024-10-22",
    },
}

GROUPS = ["How it works", "Evidence"]

PAGES = [
    {
        "slug": "training-round",
        "title": "A training round",
        "group": "How it works",
        "summary": "From one command to one trained model: split the data, train, average, repeat.",
        "sources": ["CloudMesh:src/Peers", "CloudMesh:ml"],
        "ready": True,
    },
    {
        "slug": "networking",
        "title": "Peers and networking",
        "group": "How it works",
        "summary": "How peers find each other and what they send, and the PeerToPeer prototype it grew from.",
        "sources": ["CloudMesh:src/Networking", "CloudMesh:src/IPC", "CloudMesh:proto", "PeerToPeer:src"],
        "ready": True,
    },
    {
        "slug": "results",
        "title": "Results",
        "group": "Evidence",
        "summary": "What the team measured, where each number comes from, and what it does not show.",
        "sources": ["CloudMesh:CloudMeshPoster.png", "CloudMesh:docs/Final Report.pdf", "DistributedML:CIFAR10"],
        "ready": True,
    },
    {
        "slug": "distributedml",
        "title": "DistributedML",
        "group": "Evidence",
        "summary": "The PyTorch experiments that tested split training before CloudMesh had a network.",
        "sources": ["DistributedML:"],
        "ready": True,
    },
]

RESULTS = [
    {"name": "One machine", "accuracy": 74.52, "f1": 0.7445, "minutes": 10.3},
    {"name": "Central averaging", "accuracy": 80.97, "f1": 0.8091, "minutes": 41.6},
    {"name": "CloudMesh", "accuracy": 73.70, "f1": 0.7357, "minutes": 8.8},
]

# Accuracy (%) of one model and of training split in five, from metrics_final.json in
# CIFAR10/random_shuffle and CIFAR10/random_shuffle_distributed, experiments 1 to 10.
SHUFFLE_RUNS = [
    (73.91, 73.03),
    (73.63, 71.27),
    (74.39, 72.76),
    (73.42, 71.57),
    (73.28, 72.78),
    (73.73, 72.14),
    (73.74, 72.14),
    (74.56, 71.18),
    (74.75, 72.02),
    (73.59, 71.96),
]

HIGHLIGHTS = [
    {
        "value": "8.8 min",
        "label": "to train on 5 peers",
        "detail": "10 epochs of CIFAR-10, against 10.3 minutes on one machine.",
        "page": "results",
        "anchor": "#measured",
        "evidence": "<td>CloudMesh</td><td>73.70%</td><td>0.7357</td><td>8.8 min</td>",
        "chart": {"unit": " min", "bars": [("CloudMesh", 8.8), ("One machine", 10.3)]},
    },
    {
        "value": "73.7%",
        "label": "accuracy on CIFAR-10",
        "detail": "0.8 points below the same network trained on one machine.",
        "page": "results",
        "anchor": "#measured",
        "evidence": "<td>One machine</td><td>74.52%</td><td>0.7445</td><td>10.3 min</td>",
        "chart": {"unit": "%", "bars": [("CloudMesh", 73.7), ("One machine", 74.5)]},
    },
    {
        "value": "1.8 points",
        "label": "lost by splitting the training",
        "detail": "The average of ten DistributedML runs each way.",
        "page": "distributedml",
        "anchor": "#shuffle",
        "evidence": "<td>Mean</td><td>73.9%</td><td>72.1%</td>",
        "chart": {"unit": "%", "bars": [("Split in five", 72.1), ("One model", 73.9)]},
    },
]


def source_url(repo, path, start=None, end=None):
    upstream = UPSTREAMS[repo]
    return reference_docs.pinned(f"{upstream['repo']}/blob/{upstream['commit']}/{path.replace(' ', '%20')}", start, end)


def tree_url(repo, path=""):
    upstream = UPSTREAMS[repo]
    return f"{upstream['repo']}/tree/{upstream['commit']}/{path}".rstrip("/")


def page_link(slug, text, anchor=""):
    if find_page(slug) is None:
        return escape(text)
    return Markup('<a href="/cloudmesh/{}{}">{}</a>').format(slug, anchor, text)


def ready_pages():
    return reference_docs.ready(PAGES)


def find_page(slug):
    return reference_docs.find(PAGES, slug)


def render(slug, render_template):
    return reference_docs.render(
        "cloudmesh",
        PAGES,
        slug,
        render_template,
        groups=GROUPS,
        upstreams=UPSTREAMS,
        analyzed_on=ANALYZED_ON,
        src=source_url,
        tree=tree_url,
        link=page_link,
        highlights=HIGHLIGHTS,
        results=RESULTS,
        shuffle_runs=SHUFFLE_RUNS,
    )
