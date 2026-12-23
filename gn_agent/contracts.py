import hashlib
import json
import re
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def _unique(items):
    result = {}
    for key, value in items:
        require(key not in result, f"Duplicate JSON key {key}")
        result[key] = value
    return result


def _invalid(value):
    raise ValueError(f"Invalid JSON constant {value}")


def parse(text):
    return json.loads(text, object_pairs_hook=_unique, parse_constant=_invalid)


def load(path):
    return parse(Path(path).read_text(encoding="utf-8-sig"))


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False, indent=2) + "\n"


def digest(value):
    if not isinstance(value, bytes):
        value = encoded(value).encode("utf-8")
    return hashlib.sha256(value).hexdigest()


def shape(obj, keys):
    require(type(obj) is dict and set(obj) == set(keys.split()), f"Expected fields {keys}")


def items(seq, empty=False):
    require(type(seq) is list and (empty or seq), "Expected a JSON array of the required length")
    return seq


def text(value, inline=False):
    require(type(value) is str and value.strip(), "Expected nonempty text")
    require(not inline or len(value.splitlines()) == 1, "Use one line for labels")
    return value


def anchor(node, docs):
    pos = node["source"]
    require(type(pos) is int and 1 <= pos <= len(docs), "Unknown document ID")
    quote = text(node["quote"])
    source = docs[pos - 1]["text"]
    require(source.find(quote) >= 0 and source.find(quote) == source.rfind(quote),
            f"Quote must occur exactly once in document {pos}: {quote[:55]!r}")


def check_edges(edges):
    seen = set()
    for i, parents in enumerate(edges, 1):
        require(all(type(p) is int and 0 < p < i for p in parents),
                f"Dependency must precede node {i}")
        require(len(set(parents)) == len(parents), f"Duplicate parent at {i}")
        seen.update(parents)
    require(seen == set(range(1, len(edges))), "Every branch must reach the final result")


def check_graph(data, docs):
    shape(data, "nodes")
    edges = []
    for i, node in enumerate(items(data["nodes"]), 1):
        shape(node, "id claim source quote parents actions")
        require(type(node["id"]) is int and node["id"] == i, "Expected consecutive node IDs")
        anchor(node, docs)
        text(node["claim"])
        actions = [text(a).strip() for a in items(node["actions"])]
        require(len(set(actions)) == len(actions), f"Duplicate action in node {i}")
        edges.append(items(node["parents"], empty=True))
    check_edges(edges)


def label(value):
    value = text(value, inline=True).strip()
    return re.sub(r'["|<>#\[\]{}%\x60&\\]', lambda m: f"#{ord(m[0])};", value)


def render(data):
    shape(data, "title sections")
    prose = ["# " + text(data["title"], inline=True)]
    chart = ["flowchart TD"]
    edges = []
    for i, part in enumerate(items(data["sections"]), 1):
        shape(part, "heading body links")
        heading = label(part["heading"])
        prose.extend([f"## {i}. {part['heading']}", text(part["body"]).strip()])
        chart.append(f'  N{i}["{heading}"]')
        parents = []
        for link in items(part["links"], empty=True):
            shape(link, "from label")
            parents.append(link["from"])
            chart.append(f'  N{link["from"]} -->|{label(link["label"])}| N{i}')
        edges.append(parents)
    check_edges(edges)
    if len(edges) > 1:
        prose.append("\x60\x60\x60mermaid\n" + "\n".join(chart) + "\n\x60\x60\x60")
    return "\n\n".join(prose) + "\n"


def check_audit(data, docs):
    shape(data, "decision issues")
    issues = items(data["issues"], empty=True)
    require(data["decision"] in ("accept", "repair", "block"), "Invalid decision")
    require((data["decision"] == "accept") == (not issues), "Inconsistent audit")
    for issue in issues:
        shape(issue, "location problem source quote")
        text(issue["location"])
        text(issue["problem"])
        anchor(issue, docs)


def check_score(data, graph):
    shape(data, "scores")
    for n, row in zip(graph["nodes"], items(data["scores"]), strict=True):
        shape(row, "id guide reader note")
        require(type(row["id"]) is int and row["id"] == n["id"], "Score order changed")
        text(row["note"])
        for field in ("guide", "reader"):
            votes = items(row[field])
            require(len(votes) == len(n["actions"]) and all(type(v) is bool for v in votes),
                    f"Need one boolean per action in node {n['id']}")


def measure(graph, first, second):
    check_score(first, graph)
    check_score(second, graph)
    rows = []
    for node, a, b in zip(graph["nodes"], first["scores"], second["scores"], strict=True):
        for j, action in enumerate(node["actions"]):
            g = [v["guide"][j] for v in (a, b)]
            r = [v["reader"][j] for v in (a, b)]
            rows.append(dict(node=node["id"], action=action, guide=all(g), reader=all(r),
                             joint=all(g + r), disputed=g[0] != g[1] or r[0] != r[1]))
    counts = {k: sum(row[k] for row in rows) for k in ("guide", "reader", "joint", "disputed")}
    return {"actions": len(rows), "counts": counts, "rows": rows}
