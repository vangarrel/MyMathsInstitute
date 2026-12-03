# Structural method menu

Choose the lenses that can distinguish explanations of this example. This is not an eleven-stage checklist.

### 3. Compress the formula

Search for repeated subexpressions, shared derivatives, low-rank coefficient patterns, triangular blocks, and common polynomial combinations. Introduce the smallest number of auxiliary quantities that make dependencies visible.

Useful starting moves, ordered by what the example suggests, include:

1. factor and regroup coordinate functions;
2. change basis among inputs or outputs;
3. introduce invariant or nearly invariant combinations;
4. separate one scaling variable from weight-zero variables;
5. allow rational or Laurent coordinates temporarily, while tracking their exceptional locus.

A useful change of variables should predict something new: a determinant factor, fiber degree, symmetry, divisibility, or universal construction.

### 4. Build an independent portfolio of explanations

When competing explanations remain plausible, develop genuinely different lenses before choosing a favorite. Select those relevant to the example rather than meeting a fixed count:

- **algebraic:** factorization, syzygies, recurrences, differential identities, normal forms;
- **equivariant:** torus weights, characters, semi-invariants, Lie or algebraic group actions;
- **fiberwise:** special fibers, involutions, elimination degree, monodromy, branch and escape loci;
- **geometric:** incidence varieties, multiplication/evaluation maps, quotients, sections, moduli, compactifications;
- **boundary:** valuations, formal neighborhoods, associated graded rings, removable poles, divisibility.

For each candidate, write one nontrivial prediction and one falsification test. Prefer the explanation that accounts simultaneously for several independent features.

### 5. Use weights as constraints, not decoration

Solve the linear equations imposed by monomial supports to find possible gradings or torus actions. Check equivariance term by term.

Use character differences to predict the weight of determinants, discriminants, volume forms, or other semi-invariants. Separate the factor forced by weights from the residual weight-zero identity that still needs explanation.

When a group acts, classify relevant slices, hyperplanes, or parameters by group orbits before doing case-by-case coordinates.

### 6. Study fibers and elimination

Examine fibers over simple target loci before computing a full inverse. Look for visible collisions, residual finite symmetries, and missing sheets at infinity.

When eliminating variables:

- distinguish the genuine field-extension degree from a naive Bezout bound;
- factor resultants and identify boundary or denominator artifacts;
- distinguish covering degree from Galois group or monodromy;
- distinguish ramification from nonproperness and from loss of a sheet at infinity.

Use the discriminant only after identifying the correct elimination polynomial.

### 7. Lift the example to a universal construction

Ask whether the formula is a coordinate shadow of a simpler map on a larger space. Typical sources include multiplication of forms, factorization data, evaluation, a resultant or discriminant, an incidence correspondence, a quotient, or a level-set restriction.

Seek a diagram of the form

\[
\text{simple parameter space}
\longrightarrow
\text{incidence or factorization space}
\longrightarrow
\text{coefficient or moduli space},
\]

with the original map obtained by a slice, quotient, coordinate chart, or forgetting data.

Prove local statements on the universal map invariantly when possible. For multiplication maps, compute the differential kernel using coprimality; then ask whether an auxiliary invariant detects the missing scaling direction.

### 8. Explain restriction and cancellation structurally

If variables are eliminated by fixing constraints, use a block derivative and a Schur complement, or the equivalent differential-form identity. Interpret the reduced determinant as

\[
\frac{\text{ambient determinant}}{\text{constraint-block determinant}},
\]

with signs and open-set assumptions checked explicitly.

Keep a **miracle budget**:

- what is forced by equivariance or characters;
- what is forced by block elimination;
- what follows from a universal invariant identity;
- what residual low-dimensional identity still requires computation.

### 9. Globalize adapted coordinates

Do not confuse a Laurent chart with a global affine coordinate system. For every apparent denominator, determine whether it represents:

- a genuine pole;
- a removable singularity;
- a divisibility statement in the coordinate ring;
- a missing boundary component.

Study the formal neighborhood of the boundary divisor. Use the implicit-function theorem, normal expansions, valuations, or the associated graded ring to predict regular coordinates. Then produce polynomial formulas and verify both compositions if claiming a global isomorphism.

### 10. Turn the pattern into an ansatz

After the structure is visible, replace the example's coefficients by the smallest reasonable family of unknown functions or tensors. Derive the identities imposed by the observed phenomenon and compare the number of constraints with the true degrees of freedom, including resonances and coordinate equivalences.

Perturb coefficients, vary the slice within its group orbit and outside it, and test adjacent dimensions or degrees. Classify the phenomenon as rigid, orbit-theoretic, low-dimensional, stable in a family, or accidental.

Do not generalize until the ansatz predicts at least one fact not used to construct it.

### 11. Close the proof ladder

Distinguish the following possible levels of explanation. Choose those relevant to the request; a global or functorial generalization is not required for every example:

1. observed example;
2. compressed identity;
3. experimentally supported ansatz;
4. theorem on a dense open set;
5. global theorem with boundary cases;
6. invariant or functorial explanation;
7. tested generalization or obstruction.

Answer at the requested level and state any remaining obligation. A polynomial identity can hold on boundary cases excluded during its derivation; check the identity there before inheriting unnecessary nonvanishing assumptions.

## Computation policy

Use symbolic computation to expand, factor, differentiate, eliminate, solve weight equations, reduce modulo ideals, and test candidate identities. Use exact arithmetic.

Treat computation as:

- a verifier for explicit identities;
- a searchlight for factors, syzygies, and coordinate changes;
- a counterexample generator for overbroad conjectures.

Do not treat a finite sample as proof. When an identity is proved by normal forms or ideal reduction, state the ring, ideal, monomial order if relevant, and exceptional denominators.
