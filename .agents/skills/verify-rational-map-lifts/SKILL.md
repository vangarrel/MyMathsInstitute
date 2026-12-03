---
name: verify-rational-map-lifts
description: "Determine fibres and images of projective-plane rational maps, including finite-field point counts, exceptional loci and characteristic-zero coefficient lifts."
---

# Fibres of projective-plane maps

Fix a nonzero triple of homogeneous forms of the same degree over a field $k$. Identify the source open, target and field in each assertion. A question about a displayed linear system, the rational map on its maximal domain, or a resolved morphism can give different answers.

## Choose the domain

For the displayed triple $F$, work on $U_F=\mathbb P^2\setminus V(F_0,F_1,F_2)$. For the maximal domain of the rational map on the plane, first divide out the homogeneous gcd, then remove the common zeros of the resulting forms. For an explicitly prescribed open, keep that open in the calculation. For instance $[X^2:XY:XZ]$ is the identity on $X\ne0$ and extends to the identity on all of $\mathbb P^2$. [Domains of rational maps, Stacks Project §29.50](https://stacks.math.columbia.edu/tag/01RR)

## Decide a fibre

Over a field containing $q=[a:b:c]$, take two independent linear forms on the **target coordinate space** vanishing at $q$. Evaluate them on $F$. Their simultaneous zero set on $U_F$ is the fibre. Equivalently use the minors $q_i F_j-q_j F_i$. This works when the $F_i$ are linearly dependent or one is zero. For an extension-field target, base-change the polynomial ring and forms before using the [Sage helpers](scripts/projective_map_checks.sage).

A chart argument or an explicit preimage often settles a fixed target. For an exact computational emptiness test, saturate the target equations by the base ideal and then the irrelevant ideal. If the prescribed open removes an additional closed locus, saturate by its ideal as well or impose the open condition in charts. The resulting projective scheme is the closure of the fibre. Intersect it with the open to describe the fibre itself. The unit ideal certifies emptiness, and a proper saturated ideal certifies geometric attainment. [Pencil and saturation details](references/field-and-surjectivity.md#pencil-criterion)

## Decide the image or compare fields

A missing geometric target disproves geometric surjectivity. A positive proof must cover the whole target, for example by a preimage construction on every stratum. Ordinary elimination gives the image closure. Over a finite field, exhaustive enumeration decides the question on rational points. Ask for a rational witness separately when a residual ideal gives geometric attainment. [Target charts and surjectivity](references/field-and-surjectivity.md#full-surjectivity-certificate)

For a coefficient lift, construct the new forms and recompute the base locus, domain and fibres. Record the lift of the witnessing target or pencil. Use the [field and sampling guidance](references/field-and-surjectivity.md#reduction-and-lifting) when auditing a family or reproducing an experiment. State the verdict with the field, domain and a checkable witness or proof.
