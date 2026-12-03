---
name: evidence-backed-paper-review
description: "Review a manuscript's claims against its proofs, sources, data, and figures, or revise it when requested. Use for substantive validity and integration reviews; use the mathematics writing skill for exposition alone."
---

# Evidence-backed paper review

Audit or revise the manuscript against the evidence supporting its claims. Preserve supplied sources and notation. Infer scope from the request: a narrow edit needs a narrow check; a substantive proof, methods, or results revision needs evidence review and an integration check.

Establish the paper's intended contribution and the relevant manuscript, proofs, citations, data, figures, scripts, and build process. Reuse existing records. For each load-bearing claim, identify its proof dependencies, checked source, reproducible computation, explicit assumption, or unresolved obligation. Mathematical truth, empirical support, novelty, build quality, and review status remain separate.

If the paper has a [reading companion](../maths-paper-wiki/SKILL.md), reuse its proof-step identifiers and check the passage in the manuscript under review. For a change of variables, coefficient extraction or uniqueness from a period equation use the [series comparison](../compare-enumerative-series/SKILL.md). For a claimed pushforward or identification of virtual cycles use the [virtual-class audit](../audit-virtual-class-comparisons/SKILL.md). Return the equality obtained and any missing identification to that proof step.

For a review-only request, review the supplied snapshot and return findings without editing the manuscript. When revision is requested, first inspect the original argument, make the supported changes, then review the revised snapshot. A target may span several sections when their dependencies require a coordinated change. Check affected claims, supporting evidence, and dependent conclusions. Carry forward still-applicable review of unchanged material with explicit provenance.

For substantive uncertainty, use independent specialist review when available and authorised. Select remits from actual risks: proof validity, source applicability, statistical methodology, novelty, or integration. Keep first independent findings free of favourable summaries. Reviewers return precise locations, failed inferences or evidence mismatches, downstream consequences, and checkable repairs. Agreement does not establish a theorem.

For comments only, give the failed inference, its consequence and a checkable correction where one exists. In an authorised revision, apply the correction and recheck the affected claims. Preserve any review process the user requested and state the coverage of the completed checks.

Use [evidence and delivery checks](references/evidence-delivery.md) selectively for empirical recomputation, figures, or manuscript production. Use `write-rising-sea-mathematics` for mathematical exposition and proof architecture, `stacks-proof-audit` for a requested Stacks-supported audit, and `formalize-lean-proof` for Lean construction or correspondence checks. These supply focused checks under the same review, not additional controllers.

Before delivery, check source hypotheses and exact theorem strength; recompute material empirical claims when relevant data are available. For changed or requested rendered artifacts, build with the project toolchain and inspect affected references, equations, tables, and figures. A report on an unchanged argument need not rebuild the paper. Integration review must cover how the ingredients yield the final claims. State what was checked, any authorized changes, and substantive gaps. Do not turn missing evidence into a polished assertion or claim that compilation proves mathematics.
