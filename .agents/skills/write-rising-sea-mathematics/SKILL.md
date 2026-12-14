---
name: write-rising-sea-mathematics
description: "Write or revise mathematical exposition and proofs, or review their clarity and logical structure. Write readable research articles with precise citations, complete new arguments and an explicit Section 0 for conjectural inputs."
---

# Write rising-sea mathematics

Write for the reader who wants to know which construction makes a theorem true. Preserve the author's notation, hypotheses, attribution and mathematical intent. In a research article use the established house style described in the [article voice guide](references/article-voice.md). For a local edit, consult the surrounding definitions, macros and argument and make the requested change at that scale.

For a substantial new article, start with a [short interview](../discover-prove-math/references/steering.md) or use the programme's answers. Establish the intended readers, the result they should remember and the idea that makes it work. Share the proposed main statement and proof outline early. Report milestones in chat, including proof repairs and gaps in formal coverage. Ask for feedback before changing the central claim, audience or emphasis. Keep this conversation outside the article.

## Find the structure

Outline the argument before drafting. Put the mathematical outline in the article itself when the user asks for the finished text. State the main results and their scope early in the introduction. Place them beside the closest precise results in the literature. Explain the obstacle, the new idea, and why the decisive lemmas fit together in a genuine proof sketch. Show what the reader can now understand, prove or compute and give a concrete outlook. Open each substantive section with its purpose. Begin each proof with its decisive observation and, in a longer proof, its reductions. A one-line deduction can give the reason and conclusion in the same sentence.

Organise definitions and lemmas in the order their uses reveal. State exactly which map, support condition, orientation, grading or comparison carries each difficult step. A natural moduli problem or universal property sometimes accounts for several formulas at once. Keep a short direct argument when it explains the phenomenon. [Structural methods](references/structural-methods.md)

## Write for a mathematician

Let the problem suggest the definitions. Explain a construction by what it does, introduce symbols before using them, name the domain and codomain of each map, and write displays as part of grammatical sentences. Keep the working history, audit tables and formal logs outside the exposition. See [the examples and sources](references/article-voice.md#representative-style-anchors).

For TeX research notes and articles, keep [Section 0 and a companion Lean proof](../formalize-lean-proof/references/section-zero.md). State all needed input conjectures with labels, hypotheses and uses, or say none are needed. Distinguish established imports and open gaps. Auto-formalise every later deduction, including the final assembly. Report the precise scope actually checked. Respect a narrower edit or comments-only request.

Give [detailed references](../maths-paper-wiki/references/source-records.md) at the point of use. Prefer a checked journal version. A versioned arXiv paper, textbook edition or Stacks tag is also suitable. Give the exact section, theorem, lemma, equation or clause, and explain how its hypotheses hold. Maintain the source record and recurring paper wikis as inputs change.

Sketch a standard argument only when the reader can recover it from the precise reference and the stated specialisation. A short direct derivation also works. Prove every new step in full, especially the first place an analogy with the cited argument breaks, and verify the links between steps. See [how much to prove](references/article-voice.md#how-much-to-prove).

## Keep the claim faithful

Check the quantifiers, hypotheses and exceptional cases at the points where they enter. Verify the statement and direction of each load-bearing citation in its source. Attribute a cited theorem, an application and a new argument accurately. Give the strongest result the proof supports. A conditional result names the extra premise and derives the conclusion from it. A counterexample must satisfy the original hypotheses. If the proposed route is incomplete, identify the first missing implication and what depends on it.

A finite computation can establish a finite claim. Give its domain, method and any argument that extends it to the asserted range. When the text cites a formal proof, match the claim to the declaration and the evidence of what was actually checked. For difficult comparisons use the relevant part of the [proof-audit guide](references/proof-audit.md).

Use [proof development](../discover-prove-math/SKILL.md) for a substantial missing proof, [manuscript review](../evidence-backed-paper-review/SKILL.md) for a validity verdict, and [Lean formalisation](../formalize-lean-proof/SKILL.md) for a declaration or coverage audit. A short repair can be given in place. For comments only, return the observation and its location in the reply.

## Read the finished argument

Use the [author and critic procedure](../discover-prove-math/references/author-critic.md) adapted from [ETH SRI ProofCouncil](https://github.com/eth-sri/proof-council) for substantive proof revisions. After independent reports, require [radical honesty between agents](../discover-prove-math/references/research-loop.md#radical-honesty-between-agents). Track each objection, the author's reply and the recheck. Test the final proof from the sources afresh. Distinguish self-review from an independent reading. When new proof research is in scope, begin with [the three opening skills](../discover-prove-math/references/research-loop.md#before-a-sustained-proof), reuse prior tests and compare competing arguments. Keep failed, neutral and promising attempts in the [research record](../discover-prove-math/references/research-loop.md#record-of-approaches). Let a revealing failure motivate the proof when it helps the reader.

Read the introduction and proof openings against the final proofs. They should explain where the work is done, in the notation and at the strength the proof actually uses. Preserve the agreed source, deliverable and format. For a TeX file, follow the [LaTeX delivery guide](references/latex-delivery.md) and use the [advisory checker](scripts/tex_proof_audit.py) on the affected file. Inspect the build and rendering at the scale of the change.
