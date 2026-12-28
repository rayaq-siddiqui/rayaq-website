"""Regenerates backend/jj_server_schemas.json from a jj-server checkout.

Usage: python3 specs/jj-server-tools/gen_schemas.py <path-to-jj-server-checkout>
Check out the commit that UPSTREAM in backend/jj_server_docs.py pins first. Descriptions are
upstream's own comments, unchanged. The script stops on any line it cannot read.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
OUT = Path(__file__).resolve().parents[2] / "backend" / "jj_server_schemas.json"

SERVICES = {
    "BackendService": ("server/src/backend/mod.rs", "daemon/src/service/backend.rs"),
    "OpStoreService": ("server/src/op_store/mod.rs", "daemon/src/service/op_store.rs"),
    "WorkspaceService": ("server/src/workspace/mod.rs", "daemon/src/service/workspace.rs"),
    "Workspaces": ("server/src/workspace_actions/mod.rs", None),
    "Admin": ("server/src/workspace_actions/admin.rs", None),
}
FILES = [
    ("backend", "common/proto/backend.proto"),
    ("op-store", "common/proto/op_store.proto"),
    ("workspace", "common/proto/workspace.proto"),
    ("workspaces", "common/proto/jj_server/v1/workspaces.proto"),
    ("admin", "common/proto/jj_server/v1/admin.proto"),
]
FIELD = re.compile(r"(?:(optional|repeated)\s+)?(map<[^>]+>|[\w.]+)\s+(\w+)\s*=\s*(\d+)\s*(?:\[.*\])?;")
RPC = re.compile(r"rpc (\w+)\((stream )?(\w+)\)\s*returns \((stream )?(\w+)\)(?:;|\s*\{\s*\})")


def join_comment(lines):
    """Undo the line wrapping, keeping one line per paragraph and per list item."""
    joined = []
    for text in lines:
        if not text or not joined or re.match(r"([-*]|\d+\.) ", text) or not joined[-1]:
            joined.append(text)
        else:
            joined[-1] += f" {text}"
    return "\n".join(text for text in joined if text)


def method_span(path, service, rpc):
    """The lines of one RPC's method inside `impl <service> for …`."""
    name = re.sub(r"(?<!^)(?=[A-Z])", "_", rpc).lower()
    lines = (ROOT / path).read_text().splitlines()
    start = next(i for i, line in enumerate(lines) if re.match(rf"impl {service} for ", line))
    first = next(i for i in range(start, len(lines)) if re.match(rf"    async fn {name}\b", lines[i]))
    last = next(i for i in range(first, len(lines)) if lines[i] == "    }")
    return [path, first + 1, last + 1]


def parse(slug, path):
    lines = (ROOT / path).read_text().splitlines()
    result = {"slug": slug, "path": path, "package": None, "services": [], "messages": [], "enums": []}
    stack, comment, i = [], [], 0
    while i < len(lines):
        number, line = i + 1, lines[i].strip()
        i += 1
        if line.startswith("//"):
            comment.append(line.lstrip("/").strip())
            continue
        if not line:
            comment = []
            continue
        while not re.search(r"[;{}]$", line.split(" //")[0].rstrip()):
            line = f"{line} {lines[i].strip()}"
            i += 1
        line, _, trailing = line.partition(" //")
        line = line.rstrip()
        doc = join_comment(comment + ([trailing.strip()] if trailing else []))
        comment = []
        if line.startswith(("syntax", "import", "option ")):
            continue
        if match := re.fullmatch(r"package ([\w.]+);", line):
            result["package"] = match[1]
        elif match := re.fullmatch(r"(service|message|enum|oneof) (\w+) \{(\})?", line):
            kind, name, empty = match.groups()
            if kind == "oneof":
                stack.append(("oneof", {"name": name, "doc": doc}))
                continue
            if any(entry[0] == "message" for entry in stack):
                name = f"{stack[-1][1]['name']}.{name}"
            item = {"name": name, "line": number, "end": number, "doc": doc}
            item["rpcs" if kind == "service" else "values" if kind == "enum" else "fields"] = []
            result[f"{kind}s"].append(item)
            if not empty:
                stack.append((kind, item))
        elif line == "}":
            kind, item = stack.pop()
            if kind != "oneof":
                item["end"] = number
        elif line.startswith("reserved "):
            stack[-1][1].setdefault("reserved", []).append(line[len("reserved "):-1].strip('"'))
        elif match := RPC.fullmatch(line):
            service = stack[-1][1]
            server, daemon = SERVICES[service["name"]]
            service["rpcs"].append({
                "name": match[1], "line": number, "end": i, "doc": doc,
                "request": match[3], "request_stream": bool(match[2]),
                "response": match[5], "response_stream": bool(match[4]),
                "server": method_span(server, service["name"], match[1]),
                "daemon": daemon and method_span(daemon, service["name"], match[1]),
            })
        elif match := re.fullmatch(r"(\w+) = (\d+);", line):
            stack[-1][1]["values"].append({"name": match[1], "number": int(match[2]), "line": number, "doc": doc})
        elif match := FIELD.fullmatch(line):
            field = {"name": match[3], "type": " ".join(filter(None, match.group(1, 2))),
                     "number": int(match[4]), "line": number, "doc": doc}
            if stack[-1][0] == "oneof":
                field["oneof"] = stack[-1][1]["name"]
                stack[-2][1]["fields"].append(field)
            else:
                stack[-1][1]["fields"].append(field)
        else:
            sys.exit(f"{path}:{number}: cannot read {line!r}")
    return result


files = [parse(slug, path) for slug, path in FILES]
OUT.write_text(json.dumps(files, indent=1, ensure_ascii=False) + "\n")
for file in files:
    print(file["path"], *(f"{len(file[key])} {key}" for key in ("services", "messages", "enums")),
          sum(len(message["fields"]) for message in file["messages"]), "fields")
