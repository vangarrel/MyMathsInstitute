---
name: proof-council
description: "Run an explicitly requested multi-agent proof council with independent review and precise proof provenance."
---

# Proof council

Use this explicitly requested workflow for independent proof development and criticism with durable provenance. Preserve an existing council's state and gates. Within a larger research programme, provide bounded proof and review artifacts under its single controller.

Fix the exact statement, assumptions, notation, sources, and requested deliverable. Source-level checking must cover each load-bearing claim, theorem direction and hypotheses, quantifiers, exceptional cases, circularity, and the endpoint of the argument. Preserve immutable supplied sources. Separate theorem truth, review status, build status, formal coverage, and novelty.

Allocate workers to distinct mathematical tasks. Inherit settings by default, keep first author routes independent, and give each worker separate output paths. Use additional experts, source auditors, or lateral thinkers only where they can resolve a concrete uncertainty. Team chairs serialize shared writes. Names and votes confer no authority. The native archived profile preserves at least two independent author routes and distinct continuity/independent critic coverage; it does not require three workers inside every team or fixed round quotas.

After initial work, cross-pollinate actual lemmas, constructions, counterexamples, and assumptions. Preserve incompatible routes and tested dissent. Build a canonical argument, freeze its source bundle, and review it claim by claim. Critics report exact locations, failed inferences, consequences, and repair tests. Recheck affected claims after changes. A separate fresh critic receives the final proof, target, definitions, and needed sources without prior votes or favourable summaries.

Use Lean for suitable or requested obligations. For construction or repair use `formalize-lean-proof` when available; for native gate integration read [Lean protocol](references/lean-protocol.md). Formal acceptance checks the actual declaration, type, transitive axioms, pinned environment, and independent correspondence to the informal claim. Do not substitute compilation or a weakened statement for the requested theorem.

Ask a concise question directly when an unavailable datum changes the theorem, interpretation, permitted assumptions, or deliverable. Continue independent work while the answer is pending. A council discussion or mathematical TeX memo is useful only for a complex decision or explicit request; it is not a prerequisite for asking or resuming work. Read [questions](references/council-questions.md) for those cases. Required answers remain required; elapsed time does not supply them.

Read [setup](references/setup.md) for native initialisation, [round protocol](references/round-protocol.md) for phase artifacts, [artifact contract](references/artifact-contract.md) for schemas, and [architecture](references/architecture.md) for state transitions. Read [agent roster](references/agent-roster.md) only when selecting role templates, or [Wolfram computation](references/compute-wolfram.md) for an actual compute task.

Use `scripts/validate_round.py` and `scripts/promote_round.py` for native acceptance. Preserve source/build/formal hashes and exact proof scope. Unavailable independent review leaves independent acceptance pending, without preventing delivery of useful mathematics. Continue concrete repairs within the user's constraints; at a stopping boundary preserve failed routes and the smallest unresolved obligation. Deliver the actual argument, its status, precise review findings, and requested source/rendered artifacts.
