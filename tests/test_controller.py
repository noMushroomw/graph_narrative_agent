from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from gn_agent.__main__ import main
from gn_agent.contracts import (
    check_graph, check_score, encoded, load, measure, parse, render,
)


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples/queue-input.md"
DEMO = ROOT / "examples/replay.py"

GRAPH = {"nodes": [
    {"id": 1, "parents": [], "source": 1, "quote": "No rates were recorded.",
     "claim": "The trend is open", "actions": ["A | B", "Show the missing count"]},
]}
GUIDE = {"title": "Trial", "sections": [
    {"heading": "Policy", "body": "We need a rate.", "links": []},
    {"heading": "Decision", "body": "The direction is unknown.", "links": [
        {"from": 1, "label": "requires |x|"}]},
]}
ISSUE = {"location": "2", "problem": "Find the missing denominator",
         "source": 1, "quote": "No rates were recorded."}


class TestController(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.job = self.root / "job"
        self.file = self.root / "source.txt"
        self.file.write_text("No rates were recorded.", encoding="utf-8")

    def cli(self, *args, code=0):
        buf = StringIO()
        with redirect_stdout(buf), redirect_stderr(buf):
            got = main(list(map(str, args)))
        self.assertEqual(got, code, buf.getvalue())

    def begin(self):
        self.cli("run", self.file, "--question", "What changed?", "--out", self.job)

    def reply(self, n, value, code=0, ticket=None):
        req = load(next(self.job.glob(f"{n:02d}-*.request.json")))
        path = self.root / "reply.json"
        path.write_text(encoded(dict(ticket=ticket or req["ticket"], output=value)), encoding="utf-8")
        self.cli("resume", self.job, "--reply", path, code=code)

    def test_public_demo_and_isolated_evaluation(self):
        self.cli("run", EXAMPLE, "--question", "Roll out?", "--out", self.job,
                 "--adapter", DEMO, "--limit", 40)
        self.assertTrue(load(self.job / "size.json")["above_preference"])
        self.assertNotIn("reference", load(self.job / "02-draft.request.json")["input"])
        before = (self.job / "guide.md").read_bytes()
        answer = self.root / "answer"
        self.cli("expand", self.job, "--section", 3, "--ask", "Why?", "--out", answer,
                 "--adapter", DEMO)
        follow_up = (answer / "answer.md").read_text(encoding="utf-8").strip()
        self.assertIn("median", follow_up)
        worked = (EXAMPLE.parent / "queue.md").read_text(encoding="utf-8")
        note = EXAMPLE.read_text(encoding="utf-8").split("\n\n", 1)[1].strip()
        guide = (self.job / "guide.md").read_text(encoding="utf-8").strip()
        self.assertIn(note, worked)
        self.assertIn("#" + guide.replace("\n## ", "\n### "), worked)
        self.assertIn(follow_up, worked)
        self.assertNotIn(follow_up, note)
        self.assertEqual(before, (self.job / "guide.md").read_bytes())
        result = self.root / "eval"
        self.cli("evaluate", self.job, "--out", result, "--adapter", DEMO)
        reader = load(result / "01-read.request.json")["input"]
        self.assertEqual(set(reader), {"guide", "task"})
        self.assertNotIn("second operator joined on the day", encoded(reader))
        self.assertEqual(load(result / "scores.json")["counts"]["joint"], 4)
        one, two = [load(result / f"0{i}-judge.request.json") for i in (2, 3)]
        self.assertNotEqual(one.pop("ticket"), two.pop("ticket"))
        self.assertEqual(one, two)
        (self.job / "guide.md").write_bytes(b"changed")
        self.cli("evaluate", self.job, "--out", self.root / "bad", code=2)

    def test_manual_resume_bounded_repair(self):
        self.begin()
        self.reply(1, GRAPH, code=2, ticket="stale")
        self.reply(1, GRAPH)
        self.reply(2, GUIDE)
        self.reply(3, GUIDE)
        repair = {"decision": "repair", "issues": [ISSUE]}
        self.reply(4, repair)
        self.assertFalse((self.job / "guide.md").exists())
        self.reply(5, GUIDE)
        self.reply(6, repair, code=3)
        self.assertFalse((self.job / "guide.md").exists())
        self.assertEqual(load(self.job / "receipt.json")["status"], "blocked")
        self.cli("resume", self.job, code=2)

    def test_accepted_repair(self):
        self.begin()
        for i, obj in enumerate([GRAPH, GUIDE, GUIDE, {"decision": "repair", "issues": [ISSUE]},
                                  GUIDE, {"decision": "accept", "issues": []}], 1):
            self.reply(i, obj)
        self.assertNotIn("reference", load(self.job / "05-repair.request.json")["input"])
        self.assertTrue((self.job / "guide.md").exists())
        self.cli("expand", self.job, "--section", 7, "--ask", "?", "--out", self.root / "bad", code=2)

    def test_data_drift(self):
        self.begin()
        self.reply(1, GRAPH)
        f = self.job / "01-map.result.json"
        data = load(f)
        data["output"]["nodes"][0]["claim"] = "changed"
        f.write_text(encoded(data), encoding="utf-8")
        self.cli("resume", self.job, code=2)

    def test_graph_and_actions(self):
        doc = {"text": "No rates were recorded."}
        check_graph(GRAPH, [doc])
        with self.assertRaises(ValueError):
            check_graph(GRAPH, [{"text": doc["text"] * 2}])
        with self.assertRaises(ValueError):
            render(dict(GUIDE, sections=GUIDE["sections"] * 2))
        with self.assertRaises(ValueError):
            parse('{"nodes":[],"nodes":[1]}')
        self.assertEqual(parse(encoded(GRAPH)), GRAPH)
        row = dict(id=1, guide=[True, False], reader=[True, True], note="scope")
        score = lambda **changes: {"scores": [dict(row, **changes)]}
        for bad in [score(guide=[1, False]), score(reader=[True]), score(id=True)]:
            with self.assertRaises(ValueError):
                check_score(bad, GRAPH)
        self.assertEqual(measure(GRAPH, score(), score(reader=[False, True]))["counts"],
                         {"joint": 0, "guide": 1, "reader": 1, "disputed": 1})

    def test_formal_snapshot(self):
        pkg = self.root / "Project"
        pkg.mkdir()
        lib, src = pkg / "Setup.lean", pkg / "Main.lean"
        lib.write_text("def n := 0", encoding="utf-8")
        head = "theorem result : n = 0"
        src.write_text("/- import Project.Missing -/\nimport Project.Setup\n" + head +
                       " := rfl\n", encoding="utf-8")
        args = ["run", src, "--theorem", "result", "--statement", self.file, "--lean-root",
                self.root, "--question", "Why?", "--out", self.job]
        self.cli(*args, code=2)
        self.file.write_text(head, encoding="utf-8")
        self.cli(*args)
        self.assertEqual(len(load(self.job / "input.json")["documents"]), 2)
        src.write_text("import Project.Missing\n" + head + " := rfl", encoding="utf-8")
        self.cli(*args[:-1], self.root / "bad", code=2)
        self.assertFalse((self.root / "bad").exists())


if __name__ == "__main__":
    unittest.main()
