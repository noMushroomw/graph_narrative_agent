# How 18 pilots informed the release

The pilots explored how to explain dense answers and formal proofs while preserving the source's question, conditions and reasoning. The central design choice was to separate the author from the people or models checking the work. A source review can detect drift. A reader who sees only the guide can reveal a missing explanation.

These were iterative development pilots with changing materials, models, prompts, measures and budgets. The table records design decisions. It is not a pooled estimate. Private source packets, partial attempts, generated variants and model logs are excluded from this release.

| Pilot | Observation | Decision |
|---|---|---|
| P01 | A corrected rationale helped a feedback item without establishing an overall advantage. | Track attribution and protect other reasons during a local correction. |
| P02 | Free retelling revealed joins that short answers missed. | Make the reader reconstruct a line of reasoning. |
| P03 | Clarifying one ambiguous question removed apparent gains. | Avoid arithmetic proxies and do not treat close scores as module effects. |
| P04 | Repeated whole-guide editing did not beat self-revision. | Give the author one revision and bound further repairs. |
| P05 | A plausible explanation still omitted decision-changing conditions. | Protect who, when, which quantity and which exception matters. |
| P06 | Readers could repeat an unsupported stronger statement. | Check fidelity independently of fluency and reader recall. |
| P07 | Naming the exact location and direction of a Lean rewrite helped. A broad mandatory comparison checklist hurt the tested AI explanations. | Preserve local rewrite direction. Check metrics selectively when they affect scope. |
| P08 | Fixing a local defect could displace a different necessary step. | Recheck the repaired action, its inputs and first consumers. |
| P09 | A valid proof might take another route. Extra passes showed no consistent advantage. | Preserve the original proof route and keep policy changes outside a live job. |
| P10 | A syntax error or missing label could masquerade as misunderstanding. | Look for a wrong object, operation or condition before diagnosing a reasoning gap. |
| P11 | A reader could complete a proof while missing a specific extremum argument. | Say which points carry the bounds and how they combine. |
| P12 | Definition-only answers saturated the retained questions. | Stop treating isolated answer success as evidence of understanding. |
| P13 | Missing source dependencies created avoidable difficulties. | Include essential definitions and project dependencies from the start. |
| P14 | Passing formal checks and reducing proof length did not determine explanatory quality. | Keep source identity, compilation and reader evidence separate. |
| P15 | Readers could recover two hidden reasons while coarse measures were saturated. | Unpack constructions behind named lemmas. |
| P16 | Expanded guides cost 65.7% more reading in the tested comparison. Gains could be traced to main-text details. | Make the main guide sufficient without a mandatory appendix. |
| P17 | On one hard merge, equal whole-node scores hid 2/5, 2/5 and 5/5 action recovery. | Break a decisive step into separately checkable operations. |
| P18 | Tighter guides improved joint recovery on three proofs. The local supplement comparison showed no extra reader actions overall. | Keep compact self-revision. Separate material coverage, reader recovery and joint evidence. |

## P18 in numbers

Three previously unused main targets were selected from [OpenAI Math at the fixed revision](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/lean/formalization.yaml). They concern commuting derivations, the full dual of a forest space and the projection-body ratio in dimension twenty. The pilots used 93 project modules. Eleven supporting modules were shared with an earlier algebra example. The formal source checks were local to the experiment.

| Three-source average across two reader rounds | Full single-context baseline with self-revision | Independent short guide |
|---|---:|---:|
| Joint action recovery | 80.46% | 83.52% |
| Reader actions alone | 84.75% | 85.95% |
| Guide support alone | 80.96% | 85.48% |
| Visible tokens including diagrams, three guides once | 9,788 | 9,208 |
| Body characters excluding whitespace | 11,234 | 11,276 |

The main comparison uses the delayed-question condition as the short-guide arm. There were 18 full retellings across three arms. In the third arm nobody requested immediate help. One question arose in the delayed arm. Both short-guide arms therefore received identical material. There was no direct estimate of the benefit of voluntary expansion.

A separate follow-up used declared difficulties and 12 local retellings. Joint recovery was 76.83% for rereading and 82.51% for rereading with a supplement. Reader actions alone were 82.51% in both conditions. Each reader saw one assisted and one unassisted topic. The task changed from a complete retelling to local explanation. Treat this as exploratory.

A delimiter error affected 15 records in one private graph. The primary calculation excluded the damaged fields and retained 557 actions. Replaying the original fields yielded 591 actions and a 2.86 percentage point gap in the same direction. The released protocol uses JSON arrays throughout. Common model families, only one authored guide per condition and source, and no human readers limit generalization.

## What the controller carries forward

Each guide gets one self-revision and an independent source check. A repair is limited to one pass. A reader sees the guide without the source graph. The controller records actions in arrays so a mathematical symbol cannot split a field. The reader can request a local explanation after publication.

The comparison used the full [Graph Narrative](https://github.com/noMushroomw/graph_narrative) instructions available at the time, with self-revision. These figures describe pilot runs. They do not measure the current software against the current instructions.
