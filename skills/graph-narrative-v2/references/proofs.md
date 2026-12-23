# Proofs and formal sources

## Pin the exact theorem

Identify the target by file, fully qualified declaration, hypotheses, universe and instance constraints when relevant, quantifiers, conclusion and definitions hidden by wrappers. Expand a named proposition before deciding how many results it contains. An existential statement may require one witness satisfying every clause. A counterexample must meet every premise of the universal statement it refutes.

Read the original proof and follow imported project lemmas to the constructions carrying the result. Use actual terms, definitions, intermediate goals or equations. A top-level application of a lemma is a pointer. Comments and names alone cannot establish the route. If an import or essential proof is unavailable, say where the explanation stops. Do not silently choose another theorem, a special case, a modified hypothesis or a shorter alternative argument.

## Reconstruct the decisive actions

For a local rewrite, identify the expression being changed, the direction, the equality or bound justifying it and where the changed expression is used. A rewrite inside an upper bound may leave the main goal unchanged. For an extremum, say at which point each inequality holds. For a map, give the domain, image, relevant inverse or well-definedness, and how it transfers the required property. Keep the sign before division, multiplication order, boundary cases, normalization, source of constants and both directions of equivalences whenever they matter.

Example. Suppose one must solve `hw = a` and `y²w = b` without assuming `h` is invertible. The identities `rh + qy² = 1` and `y²a = hb` do separate jobs. The first forces any solution to equal `ra + qb`. For this candidate, `hw − a = q(hb − y²a)` and `y²w − b = r(y²a − hb)`. Both vanish by compatibility. This gives existence and uniqueness without division. The two checks are what a bare appeal to Bézout omits.

## Keep verification claims precise

A request to explain Lean grants no need to edit it. When only reading, distinguish reconstructed intermediate states from states actually obtained from Lean. Mention the evidence available. Never assert that compilation establishes prose quality or that a different proof reproduces the original route.

If separately asked to shorten code, preserve the declaration and imports, edit only the proof body in a separate candidate, and verify in the pinned project environment if available. Compare the elaborated target and its defining dependencies, check actual module resolution, placeholders and axioms. Report any missing check. Do not substitute a proof of a local lemma for a requested main declaration or claim success from a compiled excerpt.
