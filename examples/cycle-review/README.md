# Can a numerical comparison identify a cycle?

One common step in enumerative geometry is to push a cycle to a point and take its degree. This exercise tests what one can recover from that operation.

Give a fresh reader just the [proposed argument](claim.md) and this request. In an agent with independent readers, you can use the [EGM review loop](../../third_party/egm/skills/egm-review-loop/SKILL.md), with the request below as the mathematical standard.

> Check each implication against the exact coefficients and hypotheses. Return the first line that needs justification. Supply a proof of that line or a counterexample meeting all the hypotheses. State which conclusion survives.

<details>
<summary>Read the mathematical verdict</summary>

The pushforward is the degree map. Its kernel on a smooth connected projective curve is $\operatorname{Pic}^0(C)(\mathbb C)\otimes_{\mathbb Z}\mathbb Q$. The proposed proof assumes that this kernel vanishes.

Take a complex elliptic curve $E$ with origin $O$ and a point $P$ of infinite order. Such points exist because $E(\mathbb C)$ is uncountable and its torsion subgroup is a countable union of finite groups. The divisor class of $[P]-[O]$ corresponds to $P$ under the isomorphism $E(\mathbb C)\simeq\operatorname{Pic}^0(E)(\mathbb C)$. It survives tensoring with $\mathbb Q$, since an element of an abelian group maps to zero in its rationalisation exactly when it is torsion. The two point classes have the same pushforward and distinct classes on $E$. [Milne, *Elliptic Curves*, Chapter I, §4, equation (8)](https://jmilne.org/math/Books/EC2.pdf#page=41)

The degree equality is proved. The claim in the packet is refuted. For $\mathbb P^1$, the degree map is an isomorphism and the implication does hold. In a virtual-class comparison, specify the group in which the difference lives and the argument that kills its class there.

</details>
