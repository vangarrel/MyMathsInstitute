---
name: audit-virtual-class-comparisons
description: "Audit a proposed equality, pushforward or gluing formula for virtual fundamental classes in enumerative geometry. Use when a claim turns on obstruction theories, the image of a logarithmic splitting map, or the passage from cycle classes to invariants."
---

# Comparing virtual fundamental classes

Start at the disputed equality. Write both sides in the same Chow or homology group, with the coefficient ring, support and any localisation. If the assertion concerns a number, write the insertions and the map that takes its degree. For moduli of curves or maps, retain the genus, curve class, markings, contact orders and decorations that distinguish the two sides.

## Trace the class through the diagram

Name the map on moduli and, where relevant, the map on their bases. For a formula of the form $p_*[M']^{\mathrm{vir}}=d[M]^{\mathrm{vir}}$, locate the theorem producing the factor $d$. Identify where its degree is measured, which map is proper on the cycle being pushed, and how the relative obstruction theory on each side enters. In a pullback argument check the comparison of obstruction theories over the indicated cotangent complexes. If an excess obstruction bundle occurs, identify its contribution. An equality of potentials on a chart identifies the functions there. For a contraction, examine the tangent and obstruction complexes over the exceptional locus as well.

When using Costello's formula, check the corrected pure-degree condition on the base map along the image of the source. For example, $\mathbb A^1\sqcup\mathbb G_m\to\mathbb A^1$ by identity and inclusion has generic degree two. After base change to the origin only one point remains. Its virtual class from the regular embedding has degree one. Replacing the second sheet by a full copy of $\mathbb A^1$ gives a finite flat map and two points over the origin. Herr and Wise's purity test asks for properness after pullback to each trait centred in the relevant image. A proper base map supplies this part of the theorem. [Herr–Wise, Theorem 1.1, Example 2.2 and Definition 2.3](https://arxiv.org/pdf/2103.10348v1#page=2)

For a punctured gluing or a logarithmic modification, follow the [splitting and modification diagrams](references/logarithmic-gluing.md). For a cycle identity inferred after inverting a character, identify what the localisation could have killed in the relevant degree. The [equivariant pushforward example](../labyrinth-exploration/examples/equivariant-pushforward/kernel.tex) gives an exact algebraic test.

## State what survives

Give the strongest equality justified in the specified group. A proper pushforward and the projection formula can establish an integral against a pulled-back insertion while leaving equality on another matching stack open. To infer equality of cycles from such tests, identify a separating family in the claimed group or supply a direct cycle argument. If an inference fails, distinguish a counterexample to the stated equality from a missing hypothesis in this proof.

For a [manuscript review](../evidence-backed-paper-review/SKILL.md), give the formula, proof passage, exact source clause and first outstanding obligation. Cite the existing proof-step identifier when available. A comments-only request can be answered directly in the reply.
