---
name: discover-prove-math
description: "Discover new mathematics, develop difficult proofs, or repair substantial proof gaps through sustained research."
---

# Discover and prove mathematics

Investigate the exact mathematical problem and produce the strongest justified result. Reuse existing project records and keep one controller for the target, routes, evidence, and final status. A useful result may be a theorem, counterexample, conditional result, or precise unresolved frontier.

Choose the skill by the requested result. A surprising example may need a [structural explanation](../discover-hidden-math-structure/SKILL.md), a supplied manuscript a [validity review](../evidence-backed-paper-review/SKILL.md), and an established proof [mathematical exposition](../write-rising-sea-mathematics/SKILL.md). Use [research curation](../curate-math-research/SKILL.md) to organise existing results and files. A routine proof or small computation can be handled directly.

## Target and scope

Preserve supplied sources and notation. Establish definitions, quantifiers, allowed hypotheses, parameter ranges, and intended deliverable from the request and files. Ask only about missing information that changes the mathematics or requested result; record other choices and continue. Keep stronger statements, special cases, and alternative interpretations as labelled branches. Obtain the user's decision before adopting a material change of target.

Use compact records for small tasks. Substantial programmes need durable claims, dependencies, source mappings, failed routes, and a frontier; reuse their conventions and existing gates. Read [evidence and review](references/evidence-and-review.md) when creating or updating these records. Counts describe coverage; one missing essential bridge still leaves the target unresolved.

## Discovery and proof

Choose mechanisms from the problem. Explore distinct approaches where useful. Each should yield a construction, precise statement, discriminating calculation, proof step or counterexample. When choosing a new viewpoint, use [moonshot research](../moonshot-math-research/SKILL.md) to test where the proposed mechanisms give different predictions. When several existing routes in geometry depend on a comparison, use the [geometry research map](../labyrinth-exploration/SKILL.md) to locate the missing implication. Bring the surviving lemma, counterexample or open comparison back to the same proof record. For sustained route management, read [the research loop](references/research-loop.md).

Where independent work is authorised and useful, assign distinct tasks and output paths. Keep first routes independent, cross-pollinate concrete objects with their assumptions, and preserve tested dissent. Inherit configured model settings unless a supported override is justified and permitted. Names and votes confer no mathematical authority.

Develop an actual proof with load-bearing dependencies exposed. Check source hypotheses and direction, quantifiers, exceptional cases, normalisations, circularity, local-to-global compatibility, and the endpoint object. Computation supports only the claim its method and domain certify. An equivalent reformulation of the hard step is not its solution. Added assumptions belong in a labelled conditional theorem.

## Review, formalisation, and novelty

For an algebraic-geometry or commutative-algebra dependency supported by the Stacks Project, use `stacks-proof-audit` when source applicability or formal correspondence needs checking. Pass the exact claim and available hypotheses; attach its tag/clause, declaration, hypothesis discharge, and execution status to the existing claim record. Source support alone is not formal coverage.

Review a stable proof/source snapshot. Important final claims need independent scrutiny and a fresh critic who has the target, proof, definitions, and necessary sources without favourable summaries or prior votes. Resolve concrete objections and recheck changed claims and their dependencies. Record review provenance; if independent review is unavailable or prohibited, deliver the actual argument with that limitation and leave independent-review acceptance pending. Agreement alone does not prove a theorem.

Use Lean when appropriate or required. For construction, repair, or semantic audit of Lean proofs, use the focused `formalize-lean-proof` skill when available. Read [Lean verification](references/lean-verification.md) for the exact declaration/type, transitive axioms, environment, and natural-to-formal correspondence checks. The bundled helper collects mechanical evidence; it cannot decide alignment or accept a theorem. Report exact coverage and remaining manual bridges. A build failure or timeout does not refute mathematics.

For a claimed new contribution, compare both the statement and mechanism with the closest primary sources. Record the search date and scope, related statements, the precise claimed difference, and novelty status: known result, new proof of known result, proposed new result, or novelty unverified. A complete proof and established novelty are separate conclusions; search silence does not certify originality.

## Completion and delivery

Promote only the exact supported scope: every essential dependency is proved or justified by checked sources; no fatal or major gap remains; required reviews and formal checks concern the current artifacts. Integration of accepted ingredients needs its own argument and review. Preserve immutable accepted snapshots and historical reviews.

Continue while a concrete new route, test, or repair remains within the task's constraints. At a resource boundary or when no justified next step remains, save the mathematical work and precise frontier. Closing a work session does not resolve an open research target.

Deliver the requested proofs, counterexamples, formal sources, or manuscript. State what is proved, conditional, refuted, and unresolved, its relation to the target, review status, Lean coverage, and novelty limits. Use `write-rising-sea-mathematics` for exposition; requested TeX/PDF needs an actual build and proportionate visual verification. Build status stays separate from theorem status.

## Acknowledgement

The `discover-prove-math` skill draws on [Proof Council](https://github.com/eth-sri/proof-council) for its approach to developing proofs through independent authorship and critique.
