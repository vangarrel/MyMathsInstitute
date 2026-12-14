---
name: labyrinth-exploration
description: "Start a mathematics research task by mapping the target, dependencies and earlier failed attempts, then pass the map to Moonshot for competing tests and to Discover Hidden Math Structure for an explanation. Reconstruct or update a proof map in mirror symmetry, enumerative geometry or algebraic geometry."
license: MIT
---

# Labyrinth exploration in geometry

Keep a map from the exact question to the arguments that could settle it. A good entry lets a returning mathematician see what became simpler, which implication still needs a proof, and where to find the evidence.

**Start a new research task here.** After the interview, recover the dependencies and earlier failures. Use [`moonshot-math-research`](../moonshot-math-research/SKILL.md) next to try distinct mechanisms, then [`discover-hidden-math-structure`](../discover-hidden-math-structure/SKILL.md) to explain a revealing test and predict a new case. Return the results to this map. On resuming, reuse the existing interview and trials.

## Recover the question

Start with the current manuscript, checkpoint and project instructions. Quote or transcribe the target with its quantifiers. In a comparison, name the two objects, the map or change of variables, and the ring, space or category in which equality is asserted. Record the choices that change the statement. Recover earlier obstructions before reopening a route.

For new research, begin with the [opening interview](../discover-prove-math/references/steering.md). On resumption, distinguish a recorded proposal from work still active. Tell the researcher which teams actually formed, what each is testing and when to expect news. At agreed intervals report progress by team. When a shared comparison succeeds or fails, promptly identify all affected routes. Ask for feedback before a major redirection, with options and a recommendation. Record the decision, pending questions and revised assignments on the existing map.

Use the project's existing claim labels, TeX proofs, journal and review records. If the workspace has a research-ideas index, follow a nearby successful method and its recorded obstruction back to the source arguments before transferring either to the new setting. One small table in the current checkpoint often suffices. In a new programme that needs a reusable map or a local dashboard, use the [map format and commands](references/map-format.md). A request for an assessment can be answered in chat. Apply the method within the requested project and time horizon.

Maintain [versioned sources and uses](../maths-paper-wiki/references/source-records.md) for every imported result and example. Cite the exact section and labelled result at each application. Link the wiki of each regularly used paper and update it when a correction, new use or changed hypothesis affects the map. Match conjectural inputs in a research article to its [Section 0 and Lean declarations](../formalize-lean-proof/references/section-zero.md).

## Locate the missing implication

Work backwards along each plausible proof. Which lemma would make the conclusion formal? Which hypothesis would let a known theorem supply it? If several approaches all require the same comparison of virtual classes, record that comparison once and link the approaches to it. If two routes are alternatives, keep their hypotheses separate.

For each consequential statement, record its exact scope, mathematical status, evidence and dependencies. Keep the kind of evidence and the history of review visible alongside the status.

| Status | What the entry must establish |
| --- | --- |
| Proved | An argument or applicable theorem with its hypotheses discharged. A certified exact calculation can establish a stated finite claim. |
| Conditional | A derivation of the desired conclusion under named additional assumptions. Give the implication, and track which assumptions remain to be discharged. A proposed strategy alone is unresolved. |
| Refuted | A verified counterexample satisfying the statement's hypotheses, or a contradiction deduced in its stated scope. Record which assertion fails and which approaches still survive. |
| Unresolved | The precise step that remains open in this project. Record a discriminating test for a conjecture, or the observation behind a hunch. A literature-wide open-problem claim needs its own sources. |

Read the proof or evidence at its stated scope before assigning status to a manuscript entry. For a literature input give the version, theorem or equation and the match of hypotheses and conventions. For a computation give the domain, coefficient ring, truncation, method and reproducible output. For a review give the reviewer type, exact version inspected and actual coverage. A review can expose a gap or confirm a check. The argument determines the mathematical status.

## Move the frontier

Choose the step whose outcome would change the argument. Look for a definition, symmetry, universal property or functorial construction that makes several identities consequences of one fact. Before computing, say what the rival explanations predict. Choose the smallest example in which their predictions can differ. When the request includes exploration, carry out the test or proof step and record its outcome. For a map-only request, mark the proposed test as unrun.

Compare the trials before proceeding. Which implication failed, what survives, and what insight justifies the next lemma? If the test is neutral, find a case where the predictions differ. Keep [radical honesty between agents](../discover-prove-math/references/research-loop.md#radical-honesty-between-agents) in the handover. Record the strongest objection, the reply and what remains to check.

Choose geometric checks from [comparisons in geometry](references/geometric-comparisons.md). The [worked plane-period example](examples/plane-period/period.tex) shows how a lattice relation and an A-model theorem settle an all-degree identity. A second Laurent polynomial shows exactly how much a finite comparison would have missed.

Maintain a [dated list of attempts](../discover-prove-math/references/research-loop.md#record-of-approaches). For each route keep the method, prediction, actual test, evidence, evaluation as failed, promising, neutral or fruitful, and the reason to return. Keep untried proposals distinct. Link the assessment to the claims. A neutral test can leave an otherwise promising route unchanged.

When a route fails, distinguish a false assertion from an argument whose proof is missing. Save the witness or obstruction, identify any reusable lemma, and revisit the dependent claims. When a proof succeeds, look again for hypotheses or intermediate lemmas it made unnecessary. Record the substantive change, its source and the next decisive step in the existing journal or map. Report coverage numerically only for a specified finite family, with the denominator and scope.

For a request to develop a long proof, let `discover-prove-math` carry the proof while this map records its dependencies. For one unexplained example, `discover-hidden-math-structure` can supply the mechanism. Where independent review is within scope, give the reviewer the precise claim, underlying argument and raw evidence at a fixed revision. Attribute an AI review, human review or executed formal check to the part actually examined. Follow the project's established choices for repository updates and external sharing.

Adapted from Bartosz Naskręcki's *Labyrinth exploration*, release 1.1.0. [Upstream revision](https://github.com/nasqret/labyrinth-exploration/tree/019a93da59313e697dc6f28bcfe1588a376c7565) · [MIT licence](LICENSE)
