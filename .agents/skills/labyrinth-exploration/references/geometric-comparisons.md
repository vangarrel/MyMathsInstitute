# Comparisons in geometry

Choose the question at the actual gap. Often one diagram and its missing arrow give a better frontier than a list of examples.

## Mirror symmetry

Write the A-model and B-model expressions in their original rings. Exhibit the homomorphism that puts them in a common ring. Track the curve-class grading, mirror coordinates, chamber, unit and normalisation when they affect the equality. For a theta function expanded in a torus chart, ask which transition or wall-crossing identity makes the specified expression global. For a period, identify the chosen cycle or constant-term operation and what information it forgets.

If a route compares branches by continuation around a singular fibre, record the path in the smooth base and the transported class. For a thimble, locate the proof that its boundary gives the specified derivative. [Marked periods and monodromy](../../compare-enumerative-series/references/marked-periods.md)

For a canonical wall, write down which series supplies the coefficient. In the Gross–Siebert construction, wall factors on the same support are multiplied at a general point. A decorated type contributes a lattice index times a virtual count to the logarithm of its factor. Their definition of the decorated count already includes the type's automorphism denominator. Keep the curve class and outgoing contact vector on the monomial until the contributing types have been identified. [Gross–Siebert, equations (3.8)–(3.12) and Construction 3.13](https://link.springer.com/article/10.1007/s00222-022-01126-9)

For example, in $\mathbb Q[a,b][[q]]$ take $f=\exp(aq+bq^2)$. The coefficient of $q^2$ in $f$ is $b+a^2/2$, while in $\log f$ it is $b$. The first-order coefficients agree. This gives a test for an extraction convention before one tries to identify the answer with a closed invariant. If the proposed identification also uses continuation in contact order, specify what determines the continuation and what theorem interprets its value at zero. [Worked contact-order example](../../moonshot-math-research/references/wall-coefficients.md)

When a route depends on a change of coordinates, a specialisation of curve classes or uniqueness for a common differential equation, use the [series comparison](../../compare-enumerative-series/SKILL.md). Bring its exact identity and any undetermined coefficient back to the route. The [worked examples](../../compare-enumerative-series/references/worked-comparisons.md) include two ruling variables that become indistinguishable and an equation with a free quadratic coefficient.

## Enumerative geometry

Write both invariants as operations on specified moduli problems. Include the curve class, genus, insertions, markings and contact data that enter the comparison. Identify the geometric reason equality might hold, for example a pushforward of virtual classes compatible with evaluation and insertion pullbacks. State the equality in the appropriate Chow or homology group before taking degrees. Two numerical invariants can agree even if a proposed correspondence between cycles fails.

For a degeneration, follow one boundary type with a nontrivial gluing multiplicity or automorphism factor. If the missing implication is an equality of virtual pushforwards, carry the diagram, decorations and insertion to the [virtual-class audit](../../audit-virtual-class-comparisons/SKILL.md). It treats the image of the gluing map, restrictions to open targets and comparison of obstruction theories on exceptional loci. Bring the equality it establishes back to this route.

The [virtual-pushforward exercise](../examples/equivariant-pushforward/kernel.tex) computes exactly what simultaneous vanishing after equivariant localisation and ordinary specialisation detects in its module model.

For a comparison of vanishing-cycle counts, write down the stalk function, the projection and the open where the equality is needed. A fibrewise Euler integral can lose a discrepancy on the locus removed in the next step. [Euler pushforwards and restriction](../../evidence-backed-paper-review/references/euler-pushforwards.md#what-a-finite-cover-retains)

## Algebraic geometry

Name the base and topology, the morphism and its direction, and whether the claim concerns points, schemes, stacks, cycles or derived objects. If the evidence lives on geometric fibres, name the descent, flatness, base-change or extension statement needed to recover the object over the base. Choose the hypothesis from the actual theorem.

For instance, the sections zero and $\varepsilon$ on $\operatorname{Spec}(k[\varepsilon]/(\varepsilon^2))$ agree at every geometric point. Their difference is nonzero in the structure sheaf. This rules out reconstructing arbitrary sections by that test on a nonreduced base. For equality after inverting a parameter, inspect the kernel of localisation on the module in question. A class supported on the excluded locus can account for the entire discrepancy.
