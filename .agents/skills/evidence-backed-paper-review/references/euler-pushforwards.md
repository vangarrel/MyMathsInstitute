# What an Euler pushforward determines

For a morphism $p:X\to Y$ of complex algebraic varieties of finite type and an integer-valued constructible function $\alpha$ on $X$, the compactly supported Euler pushforward is the function on $Y$ given by

$$
(p_!\alpha)(y)=\sum_{n\ne0} n\,\chi_c\bigl(p^{-1}(y)\cap\alpha^{-1}(n)\bigr).
$$

If $\alpha(x)=\sum_i(-1)^i\dim H^i(K_x)$ for a bounded constructible complex $K$ of rational sheaves, keep its shifts and the space carrying $K$ in the statement. Integrating again over $Y$ gives a single number. For a quotient stack or a motivic identity, specify the pushforward and realisation actually used. [Joyce, Definition 3.7 and Theorem 3.8](https://arxiv.org/pdf/math/0403305#page=7)

## What a finite cover retains

Take $p:\mathbb C^\times\to\mathbb C^\times$, $z\mapsto z^2$. The indicators of $1$ and $-1$ both push forward to the indicator of $1$ downstairs. The fibre sum detects the total weight on that fibre and loses the difference between the two functions. Locally the finite cover is two copies of a disc, so $Rp_!\mathbb Q_X$ is concentrated in degree zero. A loop around zero swaps the two sheets. Its stalk Euler function is constant with value two. Its local system splits over $\mathbb Q$ as the trivial line and the line with monodromy $-1$. To conclude that two complexes are isomorphic, give a comparison in the stated category.

Restriction to $p^{-1}(U)$ for an open $U\subset Y$ preserves a fibrewise equality over $U$. If the proof removes a constructible locus $D$ upstairs, additivity gives

$$
p_!\bigl(\mathbf1_{X\setminus D}(\alpha-\beta)\bigr)
=p_!(\alpha-\beta)-p_!\bigl(\mathbf1_D(\alpha-\beta)\bigr).
$$

Thus a known equality on $Y$ survives deletion exactly where the discarded contribution vanishes. Removing $+1$ upstairs in the double cover leaves the two indicator pushforwards unequal at $1$. If the claim asks only for a total, it suffices that the integral of the discarded difference vanish.

## Properness in a family

When a comparison of vanishing-cycle indices invokes properness of the varying critical support, check the map over the whole parameter space, on the open used in the proof. For $F_t(x)=tx^2/2-x$, the critical locus is $tx=1$. Each fibre is finite and the special fibre is empty. The point $x=t^{-1}$ over $\mathbb C((t))$ has no extension over $\mathbb C[[t]]$. [Stacks Project, valuative criterion](https://stacks.math.columbia.edu/tag/0A40)

The critical locus of $G_t(x)=x^3/3-tx$ is $x^2=t$, finite free of rank two over the base. Its topological fibre count is two off zero and one at zero. The sum of the local Milnor numbers is two on both fibres, by the lengths of the local Jacobian algebras. Specify the weight in the claim and identify the specialisation argument that transports it.
