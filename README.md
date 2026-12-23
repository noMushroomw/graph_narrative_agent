# Graph Narrative Agent

Turn a dense answer, a long argument or a Lean proof into a short, source-grounded explanation. The guide shows the decisive steps and where the branches meet. A reader can ask about a particular step later.

[中文快速开始](README.zh-CN.md) · [How the controller works](docs/architecture.md) · [What 18 pilots changed](docs/evidence.md) · [Standalone skill](skills/graph-narrative-v2/SKILL.md)

This repository offers two independent ways to work.

| Use | What you get |
|---|---|
| Python controller | Separate source mapping, writing, revision and review calls. Optional questions and blind evaluation. |
| `graph-narrative-v2` skill | The writing method, references and revision checks in one context. Copy just its directory. |

The runner never loads the skill. The skill never invokes the runner. Both work without any pilot files. The quantitative results describe the pilot, not a benchmark of these newly packaged releases.

## Try it offline

Use Python 3.10+ from the checkout. The runner uses the standard library. The following **scripted example** replays fixed responses for one queue trial. It needs no credentials and makes no model calls.

```sh
python -m gn_agent run examples/queue.md --question "Should we roll out the queue?" --out runs/demo --adapter examples/replay.py
python -m gn_agent expand runs/demo --section 3 --ask "Why can the median miss abandonments?" --out runs/detail --adapter examples/replay.py
python -m gn_agent evaluate runs/demo --out runs/measure --adapter examples/replay.py
```

Open `runs/demo/guide.md`, `runs/detail/answer.md` and `runs/measure/scores.json`. The example's five actions include one which the simulated reader misses. Always use a fresh output directory. The included replay adapter is a protocol fixture for the commands above.

## Use your own material

For a direct run with a configured Codex CLI that supports the flags in [the model adapter](gn_agent/session.py), choose `--codex`. The provider receives the supplied material and may charge for calls. Supply only material you are allowed to send. A run normally takes four calls. Review can request one repair and one further check.

```sh
python -m gn_agent run article.md appendix.txt --question "Why does the author reject the proposed rollout?" --reader "An engineer new to the project" --limit 2800 --out runs/article --codex
python -m gn_agent expand runs/article --section 2 --ask "Which comparison is missing?" --out runs/question --codex
python -m gn_agent evaluate runs/article --out runs/reader --codex
```

Pass plain UTF-8 text or Markdown in source order. The guide defaults to the question's language. Use `--language` to override it. The optional limit is a soft target in non-whitespace characters including diagram source. No automated truncation occurs. The full packet must fit your model. For formal proofs see [the Lean input contract](docs/architecture.md#lean-input).

### No model configured

Omit both backend flags. The runner writes the next role request and pauses. Give only that JSON packet to a fresh model context. Save its raw JSON result under `output` alongside the exact ticket from the packet.

```json
{"ticket":"copy-the-current-ticket","output":{"nodes":[{"id":1,"parents":[],"source":1,"claim":"The criterion cannot be checked","quote":"Neither week has a count of abandoned tickets.","actions":["Explain why missing abandonment counts block the comparison."]}]}}
```

```sh
python -m gn_agent resume runs/article --reply reply.json
```

Use the new packet and ticket for each step. A trusted Python adapter can automate the same exchange with `--adapter path/to/adapter.py`. It receives the whole packet as UTF-8 JSON on stdin and emits just the role's JSON object on stdout. The controller attaches the ticket. Each call starts a process in an empty temporary working directory. This is context separation only. The adapter runs with your permissions.

## Install the skill

Copy [`skills/graph-narrative-v2/`](skills/graph-narrative-v2) including its references to your host's skills directory. For Codex the default location is `~/.codex/skills/graph-narrative-v2/`. Invoke it with a document and a request such as this one.

> Use $graph-narrative-v2 to explain the original proof to a graduate student. Keep the hypotheses and proof route. Show how the local calculation gives the global bound.

The new name lets it coexist with [the original Graph Narrative skill](https://github.com/noMushroomw/graph_narrative). The old skill informed the early experiments. This version consolidates the later agent workflow into one portable skill.

## Development

```sh
python -m unittest discover -s tests -v
```

Optional installation with `python -m pip install .` provides the `gn` command. Install the skill separately. The public `tests/` directory contains small regression tests. Historical runs in `test/`, local jobs in `runs/` and environment files stay out of Git. A job contains original documents, prompts and model outputs. Share only the reviewed files you intend to distribute.
