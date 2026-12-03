# Field and surjectivity reference

## Four different counts

For a finite scheme $S/k$, its rational points are its closed points of residue degree one. Its geometric support has $\sum_{p\in|S|}[\kappa(p):k]_{\rm sep}$ points. Its degree is $\sum_{p\in|S|}[\kappa(p):k]\,\operatorname{length}(\mathcal O_{S,p})$. Over a perfect field all residue extensions are separable. For instance, $\operatorname{Spec}\mathbb F_4$ has one closed point, no $\mathbb F_2$-point, two geometric points and degree two over $\mathbb F_2$. A double rational point also has degree two and has one geometric point. If one finite reduced support contains another, equal numbers of closed points over the base imply equality of supports.

## Pencil criterion

Write $F=(F_0,F_1,F_2)$ in coordinates of the given target $\mathbb P^2$. The space $\{v\mid v\cdot q=0\}$ is two-dimensional in the dual target coordinate space. Evaluate a basis on $F$ to get $G_q,H_q$. If the $F_i$ are independent these span the usual pencil in their linear system. In general a pullback can be zero and the same two equations still cut out the fibre on the open. For example $[X:Y:0]$ and $q=[0:0:1]$ give the entire base ideal $(X,Y)$, and the fibre is empty.

Over $\mathbb F_2$ consider $[xy(x+y):xz^2:yz^2]$. For $q=[1:0:0]$, the target equations require $z^2=0$ on $xy(x+y)\ne0$. The reduced fibre is the line $z=0$ with three points removed. These exhaust $\mathbb P^1(\mathbb F_2)$. Over $\mathbb F_4$ the two roots of $\alpha^2+\alpha+1=0$ give the preimages $[1:\alpha:0]$.

## Fixed-target certificate

For $I_B=(F_0,F_1,F_2)$ and $\mathfrak m=(x,y,z)$ use
$$
J_q=\big((G_q,H_q):I_B^\infty\big):\mathfrak m^\infty .
$$
Its projective zero scheme is the closure of the fibre on the displayed domain. For $[X:Y:0]$ above $[0:1:0]$, the closure is the line $X=0$, and the fibre omits its base point $[0:0:1]$. For two cubics without a common curve, Bézout also detects an empty fibre if the sum of their local intersection lengths at the geometric base points is nine.

## Full-surjectivity certificate

Over a finite field $k$, enumerating $U(k)$ and $\mathbb P^2(k)$ suffices for rational surjectivity. For geometric surjectivity, cover the target over $\bar k$. On the chart $[1:b:c]$ impose $F_1-bF_0=F_2-cF_0=0$ and $wF_0=1$ on the source cone. For positive-degree forms this already excludes the zero source vector. Handle constant maps directly. If using affine source charts instead, take the union of their images. For instance $[y:z:x]$ has the unique preimage $[0:1:0]$ over $[1:0:0]$. A source search restricted to $x=1$ loses it.

Give an explicit preimage on each target stratum or use comprehensive Gröbner systems or quantifier elimination with all open conditions. Elimination giving full image closure proves dominance. On the closed graph the projection to the target is proper. To recover the image of the chosen open, decide whether each fibre meets its inverse image under the projection to the source.

## Reduction and lifting

A coefficient lift from $\mathbb F_p$ to characteristic zero requires representatives or an integral model. Write the lifted forms over the new field and recompute their common factor and base scheme. Lifting the coordinates of a target and lifting equations of its pencil can give different answers. Record which lift supplies each witness. A transfer across characteristic requires a theorem for the particular family and conclusion.

## Evidence design

When reproducing an experiment, inspect the coefficient parents, basis order, rank filters and actual equations of each subsystem. Canonicalise bases of a fixed coefficient subspace by row reduction for counting subspaces. Changing the ordered basis changes target coordinates, so transport a fixed target before comparing its fibres. Enumerate projective target points once per plane. For sampling, give the population and selection rule and retain the base loci and counterexamples. Preserve legacy keys when needed to compare old tables.

The [Sage helpers](../scripts/projective_map_checks.sage) use the given forms and coefficient ring. Pass forms in the target's chosen coefficient extension for geometric target tests. The finite-support point count in `scheme_support_summary` is exact over perfect fields. If perfectness is unknown or fails and a residue degree is divisible by the characteristic, the helper returns `None` for that count. Compute the separable residue degrees to finish. Over $k=\mathbb F_2(t)$, the closed point $x^2=t$ has degree two and one geometric point since $x^2-t=(x-\sqrt t)^2$ over $\bar k$. Empty projective support has dimension $-1$ by convention and degree zero. The [regression checks](../scripts/test_projective_map_checks.py) run with `sage -python`.
