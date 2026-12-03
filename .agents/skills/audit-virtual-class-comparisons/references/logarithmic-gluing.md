# The image of a logarithmic gluing map

## Cutting a punctured map

Fix the decorated type and the edges being cut. Keep both evaluations at each new pair of flags. There are two matching problems. The schematic fibre product imposes equality of evaluations. A logarithmic enhancement supplies the data to glue the log maps over that matching.

In Gross's standard setting, write $B$ for the evaluation-enhanced Artin stack of the uncut type, $B_{\mathrm{cut}}$ for the product of the cut bases and $\delta^{\mathrm{ev}}:B\to B_{\mathrm{cut}}$ for splitting. Let $\widehat\varepsilon$ be the map from the product of cut mapping stacks to $B_{\mathrm{cut}}$. The formula to start from is

$$
\delta_*[M]^{\mathrm{vir}}
  =\widehat\varepsilon^!\bigl(\delta^{\mathrm{ev}}_*[B]\bigr)
  \quad\text{in } A_*\!\left(\prod_i M_i\right)_{\mathbb Q},
$$

where $M_i$ are the cut mapping stacks. The compatibility of the lifting obstruction theories supplies the virtual pullback. Within the schematic matching, the finite enhancement map has degree $\mu$ onto its image. To replace its image cycle by the full matching class, verify dominance with the required generic multiplicities. Gross gives tropical transversality together with flatness of the schematic evaluation as a sufficient criterion for dominance. For the refined diagonal formula, check the lci diagonal and the evaluation hypotheses. With smooth gluing strata the flatness criterion tests every relevant realisable refinement. Compute the multiplicity using the full lattice map for the chosen cut. [Gross, Theorem 2.7 and the formula following it](https://arxiv.org/pdf/2306.02661v2#page=13) · [Theorems 5.1, 5.3 and 5.5 and Remark 5.2](https://arxiv.org/pdf/2306.02661v2#page=22)

A lattice calculation shows why there are two checks. The maps $\mathbb Z^2\to\mathbb Z^2$ given by $\operatorname{diag}(2,1)$ and $\operatorname{diag}(2,0)$ both have cokernel torsion of order two. Their cokernels have free ranks zero and one respectively. Thus the multiplicity can be right while the evaluation is missing a direction. The geometric image cycle and the flatness of the evaluation still require their own arguments.

## Passing to a completion or modification

If the source theorem assumes a proper log smooth target and the calculation uses an open toric target, identify the strict open in a suitable proper model. Show that the selected glued and cut maps land there in families and that the evaluation square and obstruction theory restrict. To take a numerical degree on the open, justify properness on the support being integrated or give the applicable localisation construction. [Gross, Notation 2.3](https://arxiv.org/pdf/2306.02661v2#page=10)

For a log modification distinguish stabilisation $p$ back to the old moduli stack from splitting into the new product. Johnston's equal-dimensional comparison concerns a specified lift $\gamma$ of $\tau$. Its pushforward factor is $1/m$ for the lattice index $m$ of that lift. With fixed curve decorations identify the compatible lift decorations and their images. To compare an insertion, pull it back along $p$. Once $p_*\alpha$ is known, a proper old splitting map $\delta$ gives $(\delta\circ p)_*\alpha=\delta_*(p_*\alpha)$ by functoriality. Identifying that cycle with one produced by the new splitting, or with the full old matching class, requires the corresponding comparison in the old target. [Johnston, Theorems 1.1–1.2 and 6.2](https://api.algebraicgeometry.nl/Article/21350/2026-1-003.pdf)

When these lift contributions are assembled into a theta product, specify the coefficient ring on which curve-class pushforward acts. The comparison of mirror algebras in Corollary 1.4 uses the upstairs monomial ideal determined by the downstairs order. [Contracting a curve class](../../compare-enumerative-series/references/worked-comparisons.md#contracting-a-curve-class)
