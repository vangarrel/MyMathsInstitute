# Approach Portfolio Protocol

## Unit of diversity

An approach family is determined by its core mathematical mechanism, representation, and intended source of leverage. Different notation, exposition, or ordering does not create a new family.

Examples of genuinely distinct families include:

- a direct construction versus a contradiction/minimal-counterexample argument;
- a cohomological obstruction versus an analytic estimate;
- a deformation to a tractable model versus an intrinsic invariant;
- a probabilistic existence argument versus an explicit combinatorial construction;
- a spectral transform versus a variational principle;
- an algebraic classification versus a geometric compactness argument.

Examples of superficial diversity include:

- two agents proving the same reduction with different symbols;
- changing an induction parameter without a different invariant;
- restating the target as a “key lemma” with nearly identical quantifiers;
- invoking the same source theorem through different terminology.

## Registry schema

Keep a dated assessment with the existing route report, linked to its registry ID. Record origin, hypothesis, prediction, what was actually tried, exact inputs and range, observed outcome, evidence, reason for the assessment, what survives and the test that would reopen or advance the route. Distinguish failed, promising, neutral and fruitful attempts from untried ideas. Preserve earlier assessments when revising a decision. A time limit gives no verdict on the theorem. Keep these assessments separate from the native status fields below.

Each family entry should contain:

```json
{
  "family_id": "F0001",
  "name": "Deformation to a rigid model",
  "core_mechanism": "...",
  "distinguishing_feature": "...",
  "status": "active",
  "maturity": "seed|developing|mechanism_verified|lemma_chain|proof_candidate|solved",
  "created_round": 1,
  "statement_ids": [],
  "allocations": [],
  "evidence_for": [],
  "evidence_against": [],
  "blocking_statement_id": null,
  "block_reason": null,
  "strength_relation_of_blocker": null,
  "new_mechanism_required": false,
  "reopen_history": [],
  "last_material_novelty": "..."
}
```

## Initial portfolio construction

For the initial global portfolio:

1. Map mathematical objects, known structures, and likely failure modes.
2. Propose distinct mechanism-level families supported by the problem. Select the number from useful independent work, without a candidate-count quota.
3. Include one route devoted to obstructions, counterexamples, or sharpness.
4. Include one representation-changing or chaotic route.
5. Check pairwise distinction. If two families would assign the same first three lemmas and use the same essential theorem, merge them.
6. Give each family a falsification test and a condition under which it should be blocked.

## Global diversity and local variants

One active round selects one primary family. Its discovery allocations explore at least two explicit internal variants of that family, with role diversity and independent write paths. Maintain mechanism diversity across active rounds through reviewed proposals. Do not launch a second active round for the same family; add an internal variant or demonstrate a genuinely new mechanism. Elegance, familiarity, or social consensus is not evidence of global portfolio superiority.

## Maturity levels

- `seed`: an idea or analogy with a precise first test.
- `developing`: concrete constructions or candidate statements exist.
- `mechanism_verified`: a new invariant, estimate, construction, or exact identity has been proved to work in a nontrivial scope.
- `lemma_chain`: several verified statements form a dependency path toward the target.
- `proof_candidate`: a canonical proof of a target or load-bearing theorem is ready for criticism.
- `solved`: the family supplies a verified target solution.

Do not equate “reduced to one lemma” with maturity unless the remaining lemma is strictly more tractable and the reduction itself creates a new mechanism.

## Blocking taxonomy

Use precise block states:

- `blocked_local`: a concrete technical lemma is missing, but it is plausibly weaker and has an identified repair test.
- `blocked_source`: a necessary external theorem or precise hypothesis match is unavailable.
- `blocked_resource`: a required computation, formal library, or user datum is unavailable.
- `blocked_equivalent_strength`: the missing lemma is equivalent or essentially as strong as the target.
- `refuted`: an exact counterexample or contradiction defeats the mechanism or its necessary statement.
- `retired_duplicate`: another family subsumes the same mechanism with better evidence.

A route in `blocked_equivalent_strength` receives no further agents until a materially new mechanism appears.

## New-mechanism test for reopening

A reopening proposal must identify something not present before, such as:

- a new invariant with a proved conservation or monotonicity property;
- a new geometric or algebraic construction;
- a sharper estimate with a demonstrable gain;
- a different compactification, degeneration, filtration, or coordinate system;
- a source theorem whose hypotheses now genuinely match;
- a new formal decomposition of the blocker;
- an exact computation revealing a structure that changes the proof burden.

Changing notation, adding more agents, or asserting renewed confidence is not a new mechanism. Two independent evaluators must endorse the proposal before `approach_registry.py reopen` succeeds.

## Cross-pollination timing

Cross-pollinate only after each team has produced:

- at least one exact statement or construction;
- a dependency sketch;
- a falsification attempt;
- a source or example basis;
- a team-level assessment of its real blocker.

This delay preserves independence while allowing mature ideas to transfer later.

## Synthesis obligations

At each round end, record:

- allocations per family;
- new statements and verified theorems;
- concrete novelty since the prior round;
- block status and exact missing lemma;
- whether the blocker is weaker, equivalent, or stronger than the target;
- routes to continue, redirect, merge, retire, or reopen;
- the next independent assignments, without broadcasting a favored route.
