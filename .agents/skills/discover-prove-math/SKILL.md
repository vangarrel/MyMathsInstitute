---
name: discover-prove-math
description: "Discover new mathematics, develop difficult proofs or repair substantial gaps. Map the problem, test competing approaches and seek an explanation before committing to a proof."
---

# Discover and prove mathematics

Investigate the exact mathematical problem and produce the strongest justified result. Reuse existing project records and keep one controller for the target, routes, evidence, and final status. A useful result may be a theorem, counterexample, conditional result, or precise unresolved frontier.

Choose the skill by the requested result. A surprising example may need a [structural explanation](../discover-hidden-math-structure/SKILL.md), a supplied manuscript a [validity review](../evidence-backed-paper-review/SKILL.md), and an established proof [mathematical exposition](../write-rising-sea-mathematics/SKILL.md). Use [research curation](../curate-math-research/SKILL.md) to organise existing results and files. A routine proof or small computation can be handled directly.

## Target and scope

Preserve supplied sources and notation. Establish definitions, quantifiers, allowed hypotheses, parameter ranges, and intended deliverable from the request and files. Keep stronger statements, special cases, and alternative interpretations as labelled branches. Obtain the user's decision before adopting a material change of target.

For a new programme, hold a short [opening interview](references/steering.md) before choosing routes. Restate the aim, ask what would count as success and clarify the most consequential uncertainty first. Reflect the answer in the brief. Use settled decisions on resumption. One coordinator speaks to the user throughout.

Announce teams in the main chat when formed or changed. Give each lead’s assignment, current test and expected result. At agreed intervals and round ends, report what each team has found, what is blocked and what comes next. Mark unconfirmed work as assigned and awaiting a report. Report milestones and reversals promptly with evidence and their effect on the target. Ask for feedback before a consequential change of direction, giving options and a recommendation. Continue independent checks while awaiting the decision, then record the answer and update assignments. See [teams and decisions](references/steering.md#teams-and-milestones).

Use compact records for small tasks. Substantial programmes need durable claims, dependencies, source mappings, failed routes, and a frontier; reuse their conventions and existing gates. Read [evidence and review](references/evidence-and-review.md) when creating or updating these records. Counts describe coverage; one missing essential bridge still leaves the target unresolved.

Maintain a [source record](../maths-paper-wiki/references/source-records.md) from first use. Prefer checked journal versions, or cite the precise arXiv version, textbook edition or Stacks tag. Give the exact section and labelled result at each use, check its hypotheses and update the wikis of regularly used papers. Keep a dated [record of attempts](references/research-loop.md#record-of-approaches) including failed, promising and neutral ones, with tests, evidence, lessons and any reusable result.

## Begin a research task

After clarifying the question, use **these three skills in order at the start of every new research task**, including a difficult new gap in an existing programme. Do this even when a proof strategy looks obvious.

1. Use [`labyrinth-exploration`](../labyrinth-exploration/SKILL.md) to recover earlier attempts, map what each argument needs and identify the first unsupported implication.
2. Use [`moonshot-math-research`](../moonshot-math-research/SKILL.md) to find genuinely different ways through it. Make rival predictions and **try** small decisive cases before investing in a long proof. Compare actual outcomes, including failures, in the same record.
3. Use [`discover-hidden-math-structure`](../discover-hidden-math-structure/SKILL.md) to explain a revealing example or obstruction. Reproduce the phenomenon, derive a new prediction and test it on a different case. Identify what still needs a proof.

[Decide what to pursue](references/research-loop.md#before-a-sustained-proof). Explain what the tests taught us, which obstacle remains, why the leading approach could overcome it and what would change your mind. Seek feedback on key choices. If the evidence is inconclusive, improve the test or the definitions. On resumption, use the existing evidence and check what has changed.

## Working on the proof

Where independent work is authorised and useful, assign distinct tasks and output paths. Use permitted channels for mathematical discussion. Require [radical honesty between agents](references/research-loop.md#radical-honesty-between-agents) in every brief. Once independent reports are in, have agents challenge one another's weakest steps directly, answer objections with evidence and recheck repairs. Preserve unresolved dissent and mark any missing reply pending. Inherit configured model settings unless a supported override is justified and permitted. Names and votes confer no mathematical authority.

Develop an actual proof with load-bearing dependencies exposed. Check source hypotheses and direction, quantifiers, exceptional cases, normalisations, circularity, local-to-global compatibility, and the endpoint object. Computation supports only the claim its method and domain certify. An equivalent reformulation of the hard step is not its solution. Added assumptions belong in a labelled conditional theorem.

## Review, formalisation, and novelty

For an algebraic-geometry or commutative-algebra dependency supported by the Stacks Project, use `stacks-proof-audit` when source applicability or formal correspondence needs checking. Pass the exact claim and available hypotheses; attach its tag/clause, declaration, hypothesis discharge, and execution status to the existing claim record. Source support alone is not formal coverage.

Use the [ProofCouncil author and critic checks](references/author-critic.md) on a stable proof and source snapshot. Keep a continuing critic’s list of objections, repairs and rechecks distinct from the independent final reading. Important final claims need independent scrutiny and a fresh critic who has the target, proof, definitions, and necessary sources without favourable summaries or prior votes. Resolve concrete objections and recheck changed claims and their dependencies. Record review provenance; if independent review is unavailable or prohibited, deliver the actual argument with that limitation and leave independent-review acceptance pending. Agreement alone does not prove a theorem.

For every TeX research note or article, state all input conjectures in [Section 0 and auto-formalise the remaining deductions](../formalize-lean-proof/references/section-zero.md) from those and the checked literature. For other tasks use Lean at the requested or appropriate scope. For construction, repair, or semantic audit of Lean proofs, use the focused `formalize-lean-proof` skill when available. Read [Lean verification](references/lean-verification.md) for the exact declaration/type, transitive axioms, environment, and natural-to-formal correspondence checks. The bundled helper collects mechanical evidence; it cannot decide alignment or accept a theorem. Report exact coverage and remaining manual bridges. A build failure or timeout does not refute mathematics.

For a claimed new contribution, compare both the statement and mechanism with the closest primary sources. Record the search date and scope, related statements, the precise claimed difference, and novelty status: known result, new proof of known result, proposed new result, or novelty unverified. A complete proof and established novelty are separate conclusions; search silence does not certify originality.

## Completion and delivery

Promote only the exact supported scope: every essential dependency is proved or justified by checked sources; no fatal or major gap remains; required reviews and formal checks concern the current artifacts. Integration of accepted ingredients needs its own argument and review. Preserve immutable accepted snapshots and historical reviews.

Continue while a concrete new route, test, or repair remains within the task's constraints. At a resource boundary or when no justified next step remains, save the mathematical work and precise frontier. Closing a work session does not resolve an open research target.

Deliver the requested proofs, counterexamples, formal sources, or manuscript. State what is proved, conditional, refuted, and unresolved, its relation to the target, review status, Lean coverage, and novelty limits. Use `write-rising-sea-mathematics` for exposition; requested TeX/PDF needs an actual build and proportionate visual verification. Build status stays separate from theorem status.

## Acknowledgement

The `discover-prove-math` skill draws on [Proof Council](https://github.com/eth-sri/proof-council) for its approach to developing proofs through independent authorship and critique.
