# Wall coefficients and a closed invariant

## The change of viewpoint

For local $\mathbb P^2$, van Garrel and Siebert ask how a canonical wall function can encode the closed Gromov–Witten invariants $N_d$. Fix $d>0$ and write $a(k)=(-1)^k W_{d,k}$ for the signed combination of wall coefficients in their equation (1.1), indexed by positive contact order $k$. Theorem A identifies a polynomial continuation of these values and interprets its value at $k=0$ as $dN_d$. One geometric construction thus relates punctured data to a closed invariant. [van Garrel and Siebert, introduction and Theorem A](https://arxiv.org/html/2610.04252v1#S1)

## A test one can finish before computing another coefficient

Imagine trying to recover $a(0)$ from the first $m$ positive orders in a new geometry. Geometry might force the sequence into a polynomial space of small enough degree, or many continuations might still fit the data. Could the samples and the bare assertion of polynomiality alone determine the answer?

For any $m\geq 1$, take a polynomial $P$ over $\mathbb Q$ interpolating the samples and set

$$
B_m(k)=\prod_{j=1}^{m}\left(1-\frac{k}{j}\right).
$$

Then $P$ and $P+cB_m$ agree at every sampled order, for every $c\in\mathbb Q$. Their values at zero differ by $c$. This refutes the inference from those samples and unrestricted polynomiality. Whether a given alternative comes from wall geometry is a further question. Conversely, a *proved* bound $\deg P<m$ makes the same samples sufficient. The $m$-th finite difference gives

$$
P(0)=\sum_{j=1}^{m}(-1)^{j-1}\binom mj P(j).
$$

There are two distinct proof obligations in the proposed transfer. Show that the actual geometric sequence satisfies an adequate bound or recurrence. Then identify the continuation at zero with the desired invariant. A longer table alone leaves both obligations open.

If polynomiality holds only for sufficiently large contact orders, the early exceptions contribute a finite polynomial to the ordinary generating series. When comparing two endpoints at cutoff one, compute that correction for the signed combination in the claim. [Exceptional contact orders](../../compare-enumerative-series/references/worked-comparisons.md#exceptional-contact-orders)

## Which combination do the data determine?

Suppose one can measure $D(v)$ but needs only $L(v)$. The exact question is whether $L$ is constant on the fibres of $D$. Necessity follows by taking two inputs with the same measurement. Conversely, if it is constant there, the value on any preimage defines a function on the image of $D$. For linear maps this is precisely $\ker D\subseteq\ker L$, by applying the condition to a difference. For a restricted family, test only admissible pairs.

For polynomials of degree at most three over $\mathbb Q$, let $D(P)=(P(1),P(2),P(3))$. The factor theorem, applied at the three distinct roots, makes the kernel the span of $(k-1)(k-2)(k-3)$. Its values at $0,4$ are $-6,6$. Neither endpoint can be recovered separately. Their sum can. This question arose in an independent test of the source and Moonshot instructions on 12 December 2026. The [short note](../../formalize-lean-proof/examples/interpolation/Reflection.tex) gives the formula by reflection and the [Lean file](../../formalize-lean-proof/examples/interpolation/Reflection.lean) proves both conclusions under the stated bound. These are model calculations. A different wall geometry requires its own bound and identification of the desired quantity.

## Where a longer proof attempt earns its time

In the local $\mathbb P^2$ argument, logarithmic splitting isolates the dependence on $k$ on a ruled surface. Removing the degree-$k$ cover of a ruling fibre leaves a moduli problem independent of $k$. Nilpotence of the cotangent class at the attaching marking gives polynomial dependence after the sign is extracted. The divisor axiom and the sum over distinguished vertices identify the constant term. The finite tree formula in the paper has the additional slab-function identification of Assumption 6.2. [Splitting at a distinguished vertex](https://arxiv.org/html/2610.04252v1#S4.SS5) · [The outgoing component](https://arxiv.org/html/2610.04252v1#S5.SS2) · [Polynomiality and the constant term](https://arxiv.org/html/2610.04252v1#S5.SS3) · [Assumption 6.2 and the tree formula](https://arxiv.org/html/2610.04252v1#S6)

For another degeneration, a worthwhile first experiment would be to trace the contact order through a splitting type where several attachments are possible. Does removing the proposed outgoing component leave every other factor independent of $k$? A single admissible type with residual dependence would defeat that termwise explanation. Cancellation after summing types would still be a distinct possible mechanism. The interpolation test above is complete. This geometric experiment is a proposed test for a new setting.
