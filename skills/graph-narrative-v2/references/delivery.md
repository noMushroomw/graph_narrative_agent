# Delivery and one revision

Begin with the answer and its strongest supported scope. If the result is open, say what remains undecided and why. Introduce a roadmap only when it saves the reader effort. Paragraphs can follow constructions or decisions. A new heading should tell the reader what is gained at that point.

State transitions in terms of what is carried forward. “The denominator counts completed requests, so this percentage cannot bound abandonment” is useful even after deleting the word “so”. If a reader cannot tell why a transition holds without the connective, name the missing premise.

## Diagram

When relationships matter, close with a small Mermaid flowchart or a plain-text dependency map. Use the user's language in labels. Show meaningful stages, not every action. Name what passes across the edges. Use a join to show simultaneous requirements, a separate route for alternatives and a label for unresolved evidence. Keep long equations in prose. In a client without Mermaid, a short indented list can preserve a fork and a join. Omit the diagram when the user wants only prose or it just repeats a short linear explanation.

```mermaid
flowchart TD
  A["Completed tickets"] -->|median wait fell| D["Observed improvement"]
  B["Staffing changed too"] -->|limits attribution| D
  C["Abandonments unmeasured"] -->|criterion untested| E["Rollout remains open"]
  D -->|insufficient alone| E
```

## Inspect the draft in two directions

Read forward as the intended audience. Can they attach each pronoun, symbol and comparison to a known object? Could they reproduce the actual substitution or inference at a difficult join? Check across the whole text before adding a reason that appears elsewhere. If the reason is hard to find, move or point to it.

Then read backward from the exact original target. For each conclusion check the witnesses or evidence, conditions, countercases and last step. Compare decisive quantities, quantifiers and directions with their anchors. Check the diagram for the same scope. When repairing one gap, recheck the input it consumes and every immediately dependent conclusion. Remove duplicated explanation before removing a necessary bridge. Disclose partial coverage and uncertainty wherever the reader needs them.
