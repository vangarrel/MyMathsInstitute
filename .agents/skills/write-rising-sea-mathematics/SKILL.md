---
name: write-rising-sea-mathematics
description: "Write or revise mathematical exposition and proofs, or review their clarity and logical structure. Preserve notation and make the decisive argument visible."
---

# Write rising-sea mathematics

Write for the reader who wants to know which construction makes a theorem true. Preserve the author's notation, hypotheses, attribution and mathematical intent. In a research article use the established house style described in the [article voice guide](references/article-voice.md). For a local edit, consult the surrounding definitions, macros and argument and make the requested change at that scale.

## Find the structure

Outline the argument before drafting. Put the mathematical outline in the article itself when the user asks for the finished text. The introduction should tell the reader the obstacle, the construction that removes it, and how the intermediate results give the theorem. Open each substantive section with its purpose. Begin each proof with its decisive observation and, in a longer proof, its reductions. A one-line deduction can give the reason and conclusion in the same sentence.

Organise definitions and lemmas in the order their uses reveal. State exactly which map, support condition, orientation, grading or comparison carries each difficult step. A natural moduli problem or universal property sometimes accounts for several formulas at once. Keep a short direct argument when it explains the phenomenon. [Structural methods](references/structural-methods.md)

## Keep the claim faithful

Check the quantifiers, hypotheses and exceptional cases at the points where they enter. Verify the statement and direction of each load-bearing citation in its source. Attribute a cited theorem, an application and a new argument accurately. Give the strongest result the proof supports. A conditional result names the extra premise and derives the conclusion from it. A counterexample must satisfy the original hypotheses. If the proposed route is incomplete, identify the first missing implication and what depends on it.

A finite computation can establish a finite claim. Give its domain, method and any argument that extends it to the asserted range. When the text cites a formal proof, match the claim to the declaration and the evidence of what was actually checked. For difficult comparisons use the relevant part of the [proof-audit guide](references/proof-audit.md).

Use [proof development](../discover-prove-math/SKILL.md) for a substantial missing proof, [manuscript review](../evidence-backed-paper-review/SKILL.md) for a validity verdict, and [Lean formalisation](../formalize-lean-proof/SKILL.md) for a declaration or coverage audit. A short repair can be given in place. For comments only, return the observation and its location in the reply.

## Read the finished argument

Read the introduction and proof openings against the final proofs. They should explain where the work is done, in the notation and at the strength the proof actually uses. Preserve the agreed source, deliverable and format. For a TeX file, follow the [LaTeX delivery guide](references/latex-delivery.md) and use the [advisory checker](scripts/tex_proof_audit.py) on the affected file. Inspect the build and rendering at the scale of the change.
