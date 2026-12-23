# xQc’s horror game pitch 😂 · Graph Narrative Agent

Why spend the first two days of a horror game playing boring classroom minigames? Halfway through explaining the walk home, xQc stops to troubleshoot his mouse. By the end, the first lesson matters.

[Hear xQc’s pitch](https://www.youtube.com/watch?v=9Ua34HrWjXc&t=5204s) · [Read his words](https://aivideotranscript.com/video/xqc-vibe-coded-9-games-in-unreal-engine-5-ft-lauren-tan-9Ua34HrWjXc#:~:text=1%3A26%3A44,1%3A34%3A13) · [Original and timestamps](original.md) · [Compare the Skill version](https://github.com/noMushroomw/graph_narrative/tree/main/fun)

We gave both systems the same 7 minutes and 29 seconds of English captions and asked for a brief a game team could use. The text below is the Agent’s rewrite. It contains spoilers.

[Copy the brief](rewrite.md) · [Mermaid source](graph.mmd) · [Same task and source selection](original.md#same-input-for-both-runs)

## The empty classroom

### 1. College routine

Divide the brief into coordinated assignments. Keep dialogue and setting details replaceable. Ignore stream glitches.

Open as the player snaps out of a classroom daydream. For two or three days, make simple minigames, chatter and walks home feel like the whole game. Have Eric ask about Danny’s absence, then vanish himself. Once even the teacher disappears, send the player home from the empty classroom.

### 2. Walk home

Study how horror films sustain tension without jump scares. Keep every walk dark, sometimes rainy. Build dread with low rumbles and harmless rustling. On the final walk, raise those sounds slightly. Let a shadow pass uneventfully. Ease a van past the player, then stop it with a faint brake squeal.

### 3. Abduction and escape

Draft a stranger’s pretext for approaching. Let them speak before an elbow knocks the player out. Wake the player among captives forced to code. Make escape require the minigame skills and a crucial hack taught by the missing teacher.

## Dependency graph

```mermaid
flowchart TD
  N1["College routine"]
  N2["Walk home"]
  N1 -->|Empty classroom| N2
  N3["Abduction and escape"]
  N1 -->|Skills and teacher| N3
  N2 -->|Stopped van| N3
```

## What the Agent kept

**1,256 caption words → 153 words of prose**, excluding headings and diagram labels.

We ran the Python controller with a fresh model context for each of six steps. We supplied a missing timestamp for the last node in the internal source map. The diagram above shows the three sections the team reads.

The first reviewer caught two changes to the brief. The draft dropped the request to split up the work and turned the classroom games into coding exercises. The repair restored the team instruction and left the games open. A second reviewer accepted the result.
