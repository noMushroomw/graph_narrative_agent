from .contracts import (
    check_audit, check_graph, check_score, measure, render, require, shape, text,
)
from .session import Blocked


def _one(field):
    def validate(value):
        shape(value, field)
        text(value[field])
    return validate


def _review(session, graph, proposal):
    data = session.input
    payload = dict(task=data["task"], documents=data["documents"],
                   reference=graph, proposal=proposal)
    return session.call("audit", payload, lambda v: check_audit(v, data["documents"]))


def _gate(session, review):
    if review["decision"] != "accept":
        session.finish({"issues.json": review}, "blocked")
        raise Blocked("Source review blocked release. Inspect issues.json.")


def length(body):
    return len("".join(body.split()))


def run(session):
    data = session.input
    source = dict(task=data["task"], documents=data["documents"])
    graph = session.call("map", source, lambda v: check_graph(v, data["documents"]))
    draft = session.call("draft", source, render)
    revise = dict(**source, draft=draft, draft_nonspace_characters=length(render(draft)))
    final = session.call("revise", revise, render)
    review = _review(session, graph, {"guide": render(final)})
    if review["decision"] == "repair":
        final = session.call("repair", dict(**source, guide=final, issues=review["issues"]), render)
        review = _review(session, graph, {"guide": render(final)})
    _gate(session, review)
    guide = render(final)
    n = length(guide)
    limit = data["task"].get("preferred_nonspace_characters")
    stats = {"nonspace_characters": n, "above_preference": limit is not None and n > limit,
             "draft_nonspace_characters": length(render(draft)), "nodes": len(graph["nodes"]),
             "actions": sum(len(node["actions"]) for node in graph["nodes"])}
    session.finish({"guide.md": guide, "sections.json": final, "graph.json": graph, "size.json": stats})
    return "guide.md"


def expand(session):
    data = session.input
    require(1 <= data["section"] <= len(data["sections"]["sections"]), "Section outside guide")
    payload = {key: data[key] for key in ("task", "documents", "guide", "section", "ask")}
    response = session.call("expand", payload, _one("answer"))
    proposal = {key: data[key] for key in ("guide", "section", "ask")}
    review = _review(session, data["graph"], dict(**proposal, **response))
    _gate(session, review)
    session.finish({"answer.md": response["answer"].strip() + "\n"})
    return "answer.md"


def evaluate(session):
    data = session.input
    visible = dict(task=data["task"], guide=data["guide"])
    if "retelling" in data:
        answer = text(data["retelling"])
    else:
        answer = session.call("read", visible, _one("retelling"))["retelling"]
    packet = dict(**visible, retelling=answer, reference=data["graph"])
    ballots = [session.call("judge", packet, lambda v: check_score(v, data["graph"]))
               for _ in range(2)]
    scores = measure(data["graph"], *ballots)
    scores["reader_origin"] = "supplied" if "retelling" in data else "generated"
    session.finish({"retelling.md": answer, "scores.json": scores})
    return "scores.json"
