# Graph Narrative Agent

Turn a dense answer, a long argument or a Lean proof into a short, source-grounded explanation. The guide shows the decisive steps and where the branches meet. A reader can ask about a particular step later.

[Examples](examples/README.md) · [Architecture](docs/architecture.md) · [Evidence from 18 pilots](docs/evidence.md) · [Graph Narrative Skill](https://github.com/noMushroomw/graph_narrative)

## Examples

- [**Did the new queue work?**](examples/queue.md) The median wait for completed tickets fell from 12 minutes to 8. Read the original note, the answer and its reasoning graph, or [replay the example offline](#try-it-offline).
- 😂 [**xQc’s seven-minute horror game pitch**](fun/README.md) became a 153-word brief after one round of repairs.
- **A complete Lean proof.** [Twelve points on a circle defeat fifty colors](https://github.com/noMushroomw/openai-lean-results/blob/main/proofs/GrahamSpherical/README.md) traces one theorem through 18 project modules. The [walkthrough](examples/README.md#run-the-spherical-ramsey-example) shows how to load the original statement and its dependencies.

Browse [OpenAI Math proof guides](https://github.com/noMushroomw/openai-lean-results) for English explanations, graphs and the corresponding Lean files. Main results and individual lemmas are listed separately.

## How it works

The controller freezes the source and question. A mapper records the decisive operations in a private graph. An author drafts and revises the guide using only the source and the request. An independent review checks the guide against both. If a correction is needed, the author gets one attempt and the reviewer checks again. Unresolved guides are withheld.

A follow-up answers one question without changing the accepted guide. Optional evaluation compares a blind retelling with the source graph. It reports what the guide supports, what the reader recovered and where the two agree.

## Try it offline

Use Python 3.10+ from the checkout. The runner uses the standard library. The following **scripted example** reads the [input alone](examples/queue-input.md) and replays fixed responses for the [worked queue example](examples/queue.md). It needs no credentials and makes no model calls.

```sh
python -m gn_agent run examples/queue-input.md --question "Should we roll out the queue?" --out runs/demo --adapter examples/replay.py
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

## Development

```sh
python -m unittest discover -s tests -v
```

Optional installation with `python -m pip install .` provides the `gn` command. The public `tests/` directory contains small regression tests. Historical runs in `test/`, local jobs in `runs/` and environment files stay out of Git. A job contains original documents, prompts and model outputs. Share only the reviewed files you intend to distribute.
