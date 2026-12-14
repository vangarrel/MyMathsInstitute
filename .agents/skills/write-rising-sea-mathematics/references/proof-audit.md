# Proof Construction and Audit

## 1. Normalize the claim

Rewrite the target as a precise implication. List quantifiers, parameters, ambient category, and exceptional cases. Separate existence, uniqueness, functoriality, canonicity, and equality of invariants; each is a different claim.

Check whether the statement conflates:

- objects with isomorphism classes;
- stacks with coarse moduli spaces;
- equality with canonical isomorphism;
- bijectivity on closed points with an isomorphism of schemes;
- numerical invariants with cohomological or categorical objects;
- formal power-series identities with analytic identities;
- generic stability with all stability conditions;
- a primitive class with its multiples.

## 2. Draw the dependency graph

For every main conclusion, list the inputs actually used by this proof; do not claim they are mathematically minimal. Mark each input as proved, precisely cited with its hypotheses checked, assumed, computational, or missing. A proof is complete relative to its displayed hypotheses only if every path ends in a justified input. Any additional unproved assumption makes the result conditional; assuming an equivalent form of the target does not settle it.

Convert a missing dependency into a named lemma. Test whether that lemma is true independently of its usefulness. If it is the real research problem, say so.

Use this graph to write the reader-facing proof outline before the detailed argument. State the decisive reduction, the intermediate claims, and why their combination gives the conclusion. A short proof can do this in its opening sentence. For a paper, also expose the main dependencies in the introduction. In a proposed strategy, identify missing inputs as open obligations. When reviewing exposition, check the outline against the proof for circularity, omitted compatibility steps, and changes of scope; keep this check distinct from mathematical validity review.

Check [Section 0 and the Lean proof](../../formalize-lean-proof/references/section-zero.md) against the graph. Compare each theorem's actual premises with the named inputs. A verified implication does not discharge its premises. Use [source records](../../maths-paper-wiki/references/source-records.md) for page, label, version, exact specialisation and proof of the remaining local step. Expand every new argument. Reconstruct a sketched standard argument from the precise citation.

## 3. Stress-test each bridge

For any comparison (A\leftrightarrow B), audit:

- object correspondence;
- stability and numerical-class correspondence;
- families and scheme/stack structure;
- deformation-obstruction theories;
- support maps and properness;
- sheaves, vanishing cycles, or IC complexes;
- orientation data and shifts;
- realization or decategorification.

Proving only the last line does not prove the earlier lines.

For a proposed lift of an Euler integral to an equality of sheaves, test the inference on a finite cover with monodromy. [Euler pushforwards and source stalks](../../evidence-backed-paper-review/references/euler-pushforwards.md#what-a-finite-cover-retains)

## 4. Geometry checklist

Verify as applicable:

- representability and finiteness type;
- separatedness/properness or the substitute actually used;
- smoothness versus expected dimension;
- automorphism groups and stabilizers;
- behavior on strictly semistable points;
- compatibility with base change;
- local-to-global gluing and independence of choices;
- support of complexes and validity of decomposition theorems;
- existence of orientations or square roots.

For moduli problems, explicitly describe objects and equivalence before computing invariants.

When a load-bearing algebraic-geometry or commutative-algebra input is attributed to the Stacks Project, use `stacks-proof-audit` for an exact source/application check when needed. Keep its result attached to this inference: tag and clause, available hypotheses, formal declaration if relevant, actual execution status, and any missing premise. Formalized citations alone do not certify the surrounding proof.

## 5. Analysis checklist

Verify as applicable:

- domains, branches, and cuts of multivalued functions;
- absolute, conditional, or regularized convergence;
- uniform estimates needed to exchange limits or differentiate/integrate;
- boundary contributions in contour or integration-by-parts arguments;
- uniqueness hypotheses for analytic continuation or interpolation;
- parameter endpoints and vanishing parameters;
- independence of cutoffs or renormalization schemes;
- whether a discontinuity formula identifies a logarithmic coefficient or only detects monodromy.

When the proof continues a mirror period, the coefficient depends on the transported cycle and, for a relative period, its boundary and normalisation. [Marked periods and their primitives](../../compare-enumerative-series/references/marked-periods.md#a-period-and-its-primitive)

## 6. Enumerative and representation-theoretic checklist

Track:

- curve class versus dimension vector;
- primitive versus multiple classes;
- stability chamber and wall-crossing convention;
- cohomological grading and weight grading;
- sign substitution such as (q^{1/2}\mapsto -q^{1/2});
- virtual dimensions and virtual factors;
- coarse, stacky, intersection-cohomological, or vanishing-cycle invariants;
- plethystic logarithms and multicover conventions.

Formal uniqueness of a plethystic expansion never supplies a missing geometric identification.

## 7. Counterexample pass

Try:

- smallest ranks and degrees;
- zero or negative parameters;
- reducible, nonreduced, or singular objects;
- repeated roots or non-generic coefficients;
- strictly semistable points;
- failure of properness;
- examples where two normalizations agree accidentally.

If a counterexample breaks only an unnecessary strengthening, return to the requested scope and label any corrected statement explicitly. If it breaks the target, give the refutation before any nearby true replacement; do not substitute the replacement for the user's original question.

## 8. Review reporting

Apply the [author and critic procedure](../../discover-prove-math/references/author-critic.md) adapted from [ETH SRI ProofCouncil](https://github.com/eth-sri/proof-council). Recheck old objections on each repair and have the final integration read from the frozen source without prior findings when independent review is authorised. Record the actual review scope.

When asked for serious issues only, include an item only if it affects correctness, scope, or verifiability. For each issue give:

1. location and claim;
2. why the argument fails or is incomplete;
3. severity: fatal, major, or repairable;
4. the smallest plausible correction;
5. whether the correction changes the main theorem.

Do not manufacture objections from details ordinarily omitted in a research paper. Focus on hidden hypotheses, circularity, invalid implications, unjustified globalizations, and normalization errors.
