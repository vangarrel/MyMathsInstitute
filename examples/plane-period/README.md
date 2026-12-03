# When does a mirror period first change?

Let $W=x+y+(xy)^{-1}$ and $V=W+(xy)^8$ in $\mathbb{Q}[x^{\pm1},y^{\pm1}]$. Write $\operatorname{CT}(F)$ for the coefficient of $x^0y^0$ in $F$. The period is the formal power series

$$
\pi_F(t)=\sum_{m\geq0}\operatorname{CT}(F^m)t^m.
$$

The [first-session prompt](../../README.md#try-one-calculation) asks for $\pi_W$ in every degree and the first degree in which $\pi_V$ differs.

## Count the exponents

Choose the three monomials of $W$ respectively $a,b,c$ times in a term of $W^m$. The exponent vector is $(a-c,b-c)$. It vanishes exactly when $a=b=c=d$. The multinomial theorem therefore gives

$$
\pi_W(t)=\sum_{d\geq0}\frac{(3d)!}{(d!)^3}t^{3d}
=1+6t^3+90t^6+1680t^9+\cdots.
$$

Now use the extra monomial in $V$ exactly $r\geq1$ times. Zero total exponent requires $a=b$ and $c=a+8r$. The total degree is $m=3a+9r$. Its minimum is nine, attained only for $a=b=0$, $c=8$, $r=1$. There are nine positions for the new monomial. Thus

$$
\pi_V(t)-\pi_W(t)=9t^9+O(t^{10}).
$$

This also gives a way to hide the first discrepancy arbitrarily far out. With $(xy)^k$ as the extra term, for an integer $k\geq1$, the first new contribution occurs in degree $k+1$ and has coefficient $k+1$. The two Laurent polynomials can have different Newton polygons. A comparison within a prescribed polygon would need to respect that hypothesis.

## Where the geometry enters

For $\mathbb P^2_{\mathbb C}$, a curve of line degree $d$ has anticanonical degree $3d$. The toric formula for the genus-zero quantum period gives $\sum_{d\geq0}t^{3d}/(d!)^3$. Regularisation multiplies the coefficient of $t^m$ by $m!$, so the resulting series equals $\pi_W(t)$ in $\mathbb{Q}[[t]]$. The geometric input is the formula for the quantum period. The exponent count supplies the Laurent-polynomial side. [Coates, Corti, Galkin and Kasprzyk, §§B–C and Example G.2](https://arxiv.org/pdf/1303.3288#page=16)

## Repeat the finite check

From the root of the kit, run the following with Python 3. It multiplies the Laurent polynomials directly over the integers. It checks the coefficient formula through degree nine and prints the coefficients for both polynomials.

```sh
python3 examples/plane-period/check.py
```

The last row reads `9  1680  1689`. The proof above supplies the quantifier “for every $m$”. For the same argument as a research record, see the [TeX proof](../../.agents/skills/labyrinth-exploration/examples/plane-period/period.tex) and its [map of claims](../../.agents/skills/labyrinth-exploration/examples/plane-period/map.json).
