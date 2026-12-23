"""Offline protocol demonstration for queue-input.md only. No model calls."""

import json
import sys
from pathlib import Path

packet = json.load(sys.stdin)
data = packet["input"]
if "documents" in data:
    source = Path(__file__).with_name("queue-input.md").read_text(encoding="utf-8")
    if [f["text"] for f in data["documents"]] != [source]:
        sys.exit("This recorded example supports only queue-input.md")

nodes = [
    {"id": 1, "claim": "Completed tickets were faster", "parents": [], "source": 1,
     "quote": "fell from 12 minutes to 8",
     "actions": ["Subtract the two medians for completed tickets."]},
    {"id": 2, "claim": "The queue's own effect remains unknown", "parents": [1], "source": 1,
     "quote": "a second operator joined on the day the queue changed",
     "actions": ["Connect simultaneous staffing and queue changes to the attribution limit."]},
    {"id": 3, "claim": "Abandonment cannot be checked", "parents": [], "source": 1,
     "quote": "Neither week has a count of abandoned tickets.",
     "actions": ["Distinguish completed tickets from all arrivals.",
                 "Identify the missing abandonment counts."]},
    {"id": 4, "claim": "Rollout remains undecided", "parents": [2, 3], "source": 1,
     "quote": "requires the abandonment rate to stay flat or fall",
     "actions": ["Apply the policy to the missing comparison."]},
]
guide = {"title": "The pilot leaves rollout undecided", "sections": [
    {"heading": "Completed tickets", "links": [],
     "body": "Among tickets that reached service, the median wait fell by four minutes, from 12 to 8."},
    {"heading": "Two changes at once", "links": [{"from": 1, "label": "observed saving"}],
     "body": "A second operator joined when the queue changed. We cannot separate their effects."},
    {"heading": "Missing arrivals", "links": [],
     "body": "People who left early never entered either wait sample. Neither week counted them."},
    {"heading": "Rollout remains open", "links": [
        {"from": 2, "label": "cause uncertain"}, {"from": 3, "label": "criterion untested"}],
     "body": "Even if the queue caused the full saving, the policy still requires abandonment to stay flat or fall. We cannot check that condition."},
]}
if packet["role"] == "draft":
    guide["sections"][0]["body"] = "Waits were four minutes shorter."
scores = [{"id": n["id"], "guide": [True] * len(n["actions"]),
           "reader": [True] * len(n["actions"]), "note": "Supported in both texts."}
          for n in nodes]
scores[2].update(reader=[False, True], note="The reader did not explain the exclusion.")
answers = {
    "map": {"nodes": nodes}, "draft": guide, "revise": guide,
    "audit": {"decision": "accept", "issues": []},
    "read": {"retelling": "The completed-ticket median dropped from 12 to 8, a four-minute gain. Staffing rose too, so attribution is unresolved. Rollout needs stable or lower abandonment but neither week's count exists."},
    "judge": {"scores": scores},
    "expand": {"answer": "An arrival who leaves before service has no completed ticket. The median over completed tickets can therefore fall even while a larger fraction of arrivals gives up."},
}
print(json.dumps(answers[packet["role"]]))
