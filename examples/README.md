# Examples

## A queue trial

[Read the original note, the answer, the graph and a follow-up](queue.md). The median covers only completed tickets, while the rollout rule concerns people who left before service. The [offline demo](../README.md#try-it-offline) replays this example with fixed responses. Use [the input alone](queue-input.md) to run it without credentials.

## A game pitch from a livestream

[Read xQc’s pitch and the team brief](../fun/README.md). Follow the walk home from harmless noises to an abduction, then compare the result with the standalone Skill on the same captions.

## OpenAI Math proof guides

Explore the [openai-lean-results collection](https://github.com/noMushroomw/openai-lean-results). Each entry pairs the original Lean file with an English guide and a Mermaid graph. These three examples follow full main declarations.

| Guide | What to look for | Source and diagram |
|---|---|---|
| [Twelve points on a circle](https://github.com/noMushroomw/openai-lean-results/blob/main/proofs/GrahamSpherical/README.md) | How one configuration and a family of avoiding colorings disprove a Ramsey property | [Lean](https://github.com/noMushroomw/openai-lean-results/blob/main/proofs/GrahamSpherical/Main.lean#L23-L27) · [Graph](https://github.com/noMushroomw/openai-lean-results/blob/main/proofs/GrahamSpherical/narrative.mmd) |
| [Two-way machines and liveness](https://github.com/noMushroomw/openai-lean-results/blob/main/proofs/OneWayLiveness/README.md) | Why the lower bound depends on the acceptance convention | [Lean](https://github.com/noMushroomw/openai-lean-results/blob/main/proofs/OneWayLiveness/Main.lean#L10-L16) · [Graph](https://github.com/noMushroomw/openai-lean-results/blob/main/proofs/OneWayLiveness/narrative.mmd) |
| [Sensitivity of a polynomial threshold](https://github.com/noMushroomw/openai-lean-results/blob/main/proofs/GotsmanLinial/README.md) | How degree and dimension control average sensitivity | [Lean](https://github.com/noMushroomw/openai-lean-results/blob/main/proofs/GotsmanLinial/Main.lean#L123-L125) · [Graph](https://github.com/noMushroomw/openai-lean-results/blob/main/proofs/GotsmanLinial/narrative.mmd) |

## Run the spherical Ramsey example

The target is `OAI.GrahamSpherical.full_main`. Its type is a named specification. Reading the last five lines alone would miss the construction. The agent follows the imports from the original [OpenAI Math project](https://github.com/openai/math/tree/25d68c071b4859f800ddbe07a3d51f37830104d2/lean). The gallery contains reading copies of the main files. Use the project checkout for the complete import tree.

From the agent repository root, put a fresh copy of the project in the ignored `runs/` directory. Skip the first two commands if you already have that checkout at the indicated path and revision.

```sh
git clone --filter=blob:none --no-checkout https://github.com/openai/math.git runs/openai-math
git -C runs/openai-math checkout --detach 25d68c071b4859f800ddbe07a3d51f37830104d2
python -m gn_agent run runs/openai-math/lean/OAI/Combinatorics/SphericalRamsey/Main.lean --lean-root runs/openai-math/lean --theorem OAI.GrahamSpherical.full_main --statement examples/graham-spherical.txt --question "Explain how the twelve-point set and the coloring rule together prove the full result. Follow the original construction." --out runs/spherical
```

This command prepares a request and pauses before a model call. Check `runs/spherical/input.json` for the [exact declaration header](graham-spherical.txt) and 18 project modules including `Main.lean`. With a configured Codex CLI, continue with `python -m gn_agent resume runs/spherical --codex`. This sends the materials to the model and may incur charges. Alternatively, [supply replies manually](../README.md#no-model-configured).

Compare the accepted `guide.md` to the linked proof guide. Check whether the same set works in every positive dimension and why one color count suffices. The runner checks the source header and loads imports. Compiling Lean is a [separate check](../docs/architecture.md#lean-input).
