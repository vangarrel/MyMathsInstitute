# Marked periods and monodromy

Specify the family over its smooth base, the form and the integral cycle at a basepoint. To compare branches at a singular value, transport that cycle along the given path. State the loop orientation and whether the displayed matrix acts on cycles or period coordinates. A claim about a particular period depends on the action on its class and the chosen form.

## A period and its primitive

On $0<|q|<1$ take the elliptic family $\mathbb C^\times/q^{\mathbb Z}$ with $\omega=dz/(2\pi i z)$. Start at $q>0$ with the real branch of $\log q$. The unit circle and a path from $1$ to $q$ give cycles with periods $A=1$ and $B=\log q/(2\pi i)$. One anticlockwise loop fixes $A$ and sends $B$ to $B+A$. In this basis the period of $a\alpha+b\beta$ has logarithmic coefficient $b/(2\pi i)$. A different path to the same endpoint can change the transported marking. [Hain, *Lectures on Moduli Spaces of Elliptic Curves*, §4, the punctured $q$-disk](https://sites.math.duke.edu/~hain/teaching/mth790/hain_final_rev_2021.pdf#page=30)

For a relative period $Z$, identify its chain, oriented boundary and the formula for $dZ$. The primitives of $A\,dq$ and $B\,dq$ with zero limit along the positive ray on the chosen branch are $q$ and $(q\log q-q)/(2\pi i)$. Adding $kq$ to the second gives the same limit and corresponds to adding $k\alpha$ to its boundary cycle. The limit fixes the integration constant once the derivative and its branch are known. The coefficient of a logarithm in the full system alone cannot identify the area of a specified thimble. Holomorphic extension of a single-valued branch also needs control of its growth, for example a convergent Taylor expansion or boundedness on the punctured disc.

## Pulling back the loop

Under $q=v^e$ with integer $e\ge1$, a positive loop in $v$ goes around $q=0$ exactly $e$ times. Compute $M^e$ on the transported class. For $T=\left(\begin{smallmatrix}1&1\\0&1\end{smallmatrix}\right)$, both $-I$ and $-T$ have eigenvalues $-1$. Squaring gives $I$ in the first case and $\left(\begin{smallmatrix}1&2\\0&1\end{smallmatrix}\right)$ in the second. An order-two action on the parameter can coexist with infinite-order monodromy on integral cycles. When claiming that a particular period returns, evaluate the continued form on that cycle after the pullback.
