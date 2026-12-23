# Agent architecture

The unit of work is a single question about an immutable source packet. Production and evaluation have separate outputs. The author can finish a guide without running a reader study. An optional length target comes from the user.

```mermaid
flowchart TD
  I["Source snapshot and exact question"] --> M["Private action graph"]
  I --> D["Draft"]
  D --> R["One self-revision"]
  I --> R
  R --> A["Source audit"]
  M --> A
  I --> A
  A -->|accept| G["Frozen guide"]
  A -->|one repair| P["Targeted repair and recheck"]
  P -->|accept| G
  A -->|block| X["Withhold"]
  P -->|unresolved| X
  G -->|actual question| E["Local answer and source audit"]
  G -->|optional measurement| T["Blind retelling"]
  T --> J["Two independent action judgments"]
  M --> J
  G --> J
```

## Context and memory

[Flow](../gn_agent/flow.py) builds explicit input dictionaries. Each backend call starts fresh. The table describes information available to the role, independent of process permissions.

| Role | Receives | Produces |
|---|---|---|
| [Mapper](../gn_agent/roles/map.md) | Task and source documents | A private DAG with literal anchors and atomic actions |
| [Author](../gn_agent/roles/author.md) | Task and sources | Draft sections with incoming links |
| Revision | Same sources, previous draft and its measured size | One self-contained candidate |
| [Auditor](../gn_agent/roles/audit.md) | Task, sources, reference graph and proposed visible content | Accept, repair or block, with specific evidence for each defect |
| Repair | Sources, task, candidate and audit issues only | One replacement candidate |
| [Explainer](../gn_agent/roles/expand.md) | Sources, task, frozen guide, section and actual question | A local answer, separately audited |
| [Reader](../gn_agent/roles/read.md) | Task including public target, visible guide | A reconstruction and any gaps |
| [Judges](../gn_agent/roles/judge.md) | Task, visible guide, one retelling and the same private graph | Two separate ballots, neither sees the other's votes |

Only the draft crosses into self-revision. An audit issue may quote the source. No score, reader answer or hidden graph goes to the author. The graph is a source index and an evaluation instrument. The author independently plans the visible stages. A private node can contain several operations and many nodes may fit into one visible section. The central constraint is that all relevant branches join the original result.

No cross-job learning is performed. Follow-ups and evaluations are separate jobs that load a frozen parent receipt and its exact sources. Source edits after snapshotting do not update the job. Create a new run for a new source version. Parent files are never edited by these commands.

## JSON and stopping rules

The [role cards](../gn_agent/roles) define the wire formats. [Contracts](../gn_agent/contracts.py) validate the fields. Requests contain `ticket`, `role`, `instructions` and `input`. Every task includes a question, audience and output language. Documents contain numeric IDs, filenames, byte hashes and normalized UTF-8 text. The unique anchor is matched inside its document.

```json
{"nodes":[
  {"id":1,"claim":"The metric omits abandoned tickets","parents":[],"source":1,"quote":"excluded from both waiting-time samples","actions":["Identify who is missing from the population."]},
  {"id":2,"claim":"The rollout test is unresolved","parents":[1],"source":1,"quote":"Neither week has a count of abandoned tickets.","actions":["Relate the missing counts to the policy threshold."]}
]}
```

Array elements carry actions directly. No delimiter splits the mathematics in `|x| ≤ 1`. IDs are consecutive. Each parent precedes its child, no parent repeats, and every node reaches the last. These rules also apply to reader-facing section links. The diagram uses its own section numbers. The auditor checks the meaning and completeness which structural validation cannot establish.

`input.json` and `input.sha256` freeze a job. Numbered request and result files record the role handoff and hashes. An accepted result produces a receipt binding the outputs to the completed calls. `resume` replays validated responses and stops at the first unresolved request. It does not rerun completed calls. A reply must match the current ticket. Hashes identify stale data and accidental changes. They do not authenticate a malicious person who can rewrite the entire directory.

| State | Behavior |
|---|---|
| Waiting | Exit 0 and print the pending request path. No receipt yet. |
| Accepted | Exit 0 with a result path and a receipt. |
| Invalid data or backend failure | Exit 2. Correct the pending response or adapter. Use a fresh job for a changed source or task. |
| Substantive block | Exit 3. Preserve issues and withhold the deliverable. |

There is one revision and at most one repair. A second failed review closes the job. Local answers go through one review and cannot change the guide. No rewrites follow evaluation. These are deployment choices. P18 used human-in-the-loop orchestration with the author revising in context. The packaged runner reconstructs that context from the previous draft, adds a bounded rejection path and makes review mandatory. Its exact behavior has separate regression tests.

## Lean input

The [spherical Ramsey walkthrough](../examples/README.md#run-the-spherical-ramsey-example) uses a complete main result. Use a trusted checkout at a known revision. Put the target file first. Place the exact header in a plain text file beginning with `theorem` or `lemma` and ending just before the outer `:=`. Pass the full declaration name, plus additional project files when needed.

```sh
python -m gn_agent run project/MyProof/Main.lean --lean-root project --theorem MyProof.main --statement target.txt --question "Explain every branch of the original proof." --out runs/theorem
```

The loader checks the leaf name and unique literal header against the first module, ignores comments during that check, records hashes and follows conventional project imports inside the source root. External imports such as Mathlib are named, not bundled. It fails on missing modules in known local namespaces. Unusual generated imports, elaboration, namespace resolution and project-specific syntax require independent checking. An input packet can contain explicit supplementary sources.

This CLI is read-only with respect to Lean. It does not execute project code, infer kernel equivalence or certify prose. If formal verification matters, separately compile the unchanged project in its pinned environment, compare the complete elaborated target and relevant definitions against the authoritative statement, and check the proof term, loaded modules and axioms. Retain those logs separately. Do not present source-header validation as compilation.

## Evaluation

Each judge submits parallel Boolean arrays in graph order. The guide bit and reader bit each require both judges. Joint recovery requires both bits. Missing rows, wrong action counts and integers in place of booleans fail validation. See `scores.json` for per-action evidence flags and the two numbered judge results for explanations.

Report all three rates using the same denominator. Across multiple sources, average the per-source rates so that a long proof cannot dominate by having more actions. A gain in joint recovery may reflect stronger source coverage alone. The system does not turn a generated reader into a claim about real people.

## Data boundaries

Each automatic call receives text over stdin in a fresh working directory. The Codex backend uses an ephemeral, read-only session and ignores user configuration. It requires a compatible, authenticated CLI. Settings that exist only in a custom user profile may require an adapter. The role instructions prohibit tools. Context separation does not constitute an operating-system access control boundary. Run only trusted adapters and use an independently isolated environment if stronger separation is required. Inspect generated Markdown before publishing. Never commit jobs containing private material.
