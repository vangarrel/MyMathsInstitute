# Feasibility rules and the PySR/Julia operator catalogue

Every vocabulary item must be one of: a number the pipeline **precomputes
into a column**, a scalar function PySR can **evaluate in Julia** as an
operator, a named **constant column**, or **blocked** (with the fix written
down). This file is the decision procedure plus the facts about PySR that
make the operator side concrete. Verify anything version-sensitive with
`scripts/check_operators.py` in the real environment; the catalogue below was
checked against PySR 1.5.x / SymbolicRegression.jl 1.11.

## 1. Column or operator? The decision rules

Ask, in order:

1. **Does computing it need the *object*, not just other columns?**
   Integrals, lattice-point counts, volumes, ranks, series coefficients,
   critical values, limits — anything that consumes the polytope / manifold /
   polynomial itself — is a **column**. The search only ever sees the row.
2. **Is it a fast scalar function of one or two numbers, total on floats?**
   log, exp, gamma, binomial(n, k), harmonic number, a complete elliptic
   integral of a modulus, a predicate — an **operator**, if a Julia
   implementation exists or can be written in one line that returns NaN
   outside its domain and never throws.
3. **Is it a specific number?** pi, pi^2, zeta(3), log 2, Euler's gamma,
   Catalan's constant — and also plain integers a target needs (the `2` in
   `sumdeg = 2*edges`) — become **constant columns** named with a leading
   underscore (`_pi`, `_z3`, `_2`). Two reasons: mathworld-rl runs PySR with
   `should_optimize_constants=False`, `weight_mutate_constant=0` and a
   constant complexity of 20, so the search effectively never invents a
   numeric constant — it can only use `_0`/`_1` (appended by the package when
   `append_constants=True`) and whatever constant columns the dataset
   carries; and a named constant is something a prover can recognise, an
   unnamed float is not. A constant that depends on a row (n+1, vol) is a
   column or an expression, never a constant.
4. **Is it the target, or a relabelling of the target?** Then it is not
   vocabulary: mark `pre_assembled_target: true`, keep it out of the
   selection, and make sure its *ingredients* are in.
5. **Otherwise it is blocked.** Write what unblocks it: usually "precompute
   it as a column at dataset-build time" (an integral transform of another
   column), sometimes "needs Julia package X — add to juliapkg.json", rarely
   "not computable at this precision".

Cost and precision go on every column: `exact` (integers/rationals from
combinatorics or CAS — always preferred where obtainable, they anchor the
prover's tolerance), `float(p digits)` with the certified precision, and the
cost class (`cheap` < 1 s/row, `moderate`, `expensive` > 1 min/row, which
caps dataset size). Anything with an error estimate also gets a *metadata*
column carrying that estimate (`role: metadata`), so the prover's tolerance
can be calibrated from the worst reliable figure (see /mathworld-discovery's
porting notes).

Independence: if columns A and B are expected on opposite sides of a target
relation, they must not share the intermediate that makes the relation hold.
List `independent_of: [B]` on A and describe the two routes in the recipes
(e.g. A from a convex-geometry volume, B from a series fit; A from exact
constant-term extraction, B from a numerical integral).

## 2. How PySR consumes operators (the facts that matter)

- Operators are strings. Each is evaluated with `jl.seval(op)` in the Julia
  `Main` module after `using SymbolicRegression`, and must evaluate to a Julia
  function. So a **bare name** works if the function is visible in Main
  (Julia `Base`, or exported by SymbolicRegression), and a **definition**
  `name(x) = <expr>` / `name(x, y) = <expr>` works if `<expr>` only uses names
  visible in Main.
- A custom definition must *start* with the function name (PySR cuts the
  string at the first `(` to learn the name); the name must match
  `^[A-Za-z0-9_]+$`; a custom operator must also be given in
  `extra_sympy_mappings` (PySR raises otherwise). One definition per string
  — no `import`, no `;`-chains. Anything else the definition needs must be
  evaluated in Main beforehand (the **preamble**, §4).
- The `Options` constructor swaps well-known names for safe versions:
  `log→safe_log`, `log2`, `log10`, `log1p`, `sqrt→safe_sqrt`,
  `acosh→safe_acosh`, `asin`, `acos`, `atanh→safe_atanh`, `^`/`pow→safe_pow`,
  `/→div`. Safe versions return NaN outside the domain; a NaN or Inf anywhere
  in an expression's output gives that expression an infinite loss. That is
  the intended semantics of "undefined" — match it on the Python side.
- Evaluation is vectorised over the dataset and repeated millions of times:
  a custom operator must be non-allocating, branch on scalars only, carry no
  `try/catch`, and be type-generic (write `oftype(x, NaN)` not `NaN64`; the
  dataset may be Float32 or Float64).
- Variable names must match `^[A-Za-z0-9_]+$` and must not be a sympy name
  or a PySR operator name (`assert_valid_sympy_symbol`): `gamma`, `beta`,
  `zeta`, `pi`, `E`, `I`, `N`, `O`, `Q`, `S`, `degree`, `binomial`,
  `factorial`, `sign`, `log`, `exp`, `det`, `re`, `im`, `arg`, `var`,
  `series`, `limit`, `diff`, `Poly` … are all refused. The validator checks
  this against the live sympy namespace.

How **mathworld-rl** (v0.2, `mathworld.core.operators`) layers on top:

- It hands PySR the bare *name* of every operator and evaluates custom Julia
  definitions itself (`jl.seval`, once per process) before the search, so a
  custom operator is indistinguishable from a shipped one downstream; the
  sympy mapping is supplied automatically (a passthrough `sympy.Function`)
  — **no sympy half is needed in the declaration**.
- Each operator's loss key is derived from its name (`log` →
  `logUsedBoost`, `binom` → `binomUsedBoost`, `logical_neg` →
  `logicalNegUsedBoost`); symbolic names outside `+ - * / ^ %` need an
  explicit `loss_key`. Names must be Julia identifiers.
- The `python` half is evaluated from its source string in a namespace that
  contains **only `math` and `abs`** (no builtins: no `float`, `int`,
  `round`, `min`, `max`, no numpy, no mpmath). Write it with `math.*`:
  `math.nan`, `math.isnan`, `math.floor`, `math.comb`, `math.lgamma`,
  `math.exp`, `x == math.floor(x)` for integrality. It is needed whenever
  blocks are composed (`no_of_blocks >= 2`); single-block runs tolerate a
  Julia-only operator, but always supply it — the prover and the analysis use
  it too.
- For a **predicate**, `python` is read as the row-wise *truth condition*
  (`lambda left, right: math.isfinite(left) and left != 0 and right % left == 0`,
  guarded — see rule 3) and the operator is additionally
  listed in `atomic_predicate_operators`. The Julia half must be
  NaN-propagating (undefined operand → NaN, never 0.0 = "false").
- Not wired in v0.2: `complexity_of_operators` (rejected as an unknown GA
  parameter) and per-operator `nested_constraints` (setting them replaces the
  package's own ban on nesting predicates). Treat the generated `PYSR_HINTS`
  as notes for a future package version, not configuration.

## 3. Catalogue of operators usable by bare name

Binary (`atomic_binary_operators` in mathworld-rl, `binary_operators` in
PySR): `+`, `-`, `*`, `/` (→ `div`, NaN/Inf on zero divisor), `^` (→
`safe_pow`, NaN for negative base with non-integer exponent — constrain the
exponent side small with `constraints={"^": (-1, 1)}`), `max`, `min`, `mod`,
`cond(x, y)` (y if x > 0 else 0), `greater`, `less`, `greater_equal`,
`less_equal`, `logical_or`, `logical_and` (all 0.0/1.0-valued), `hypot`,
`atan(y, x)`, `rem`. mathworld-rl additionally ships the NaN-propagating
predicates `equals`, `gt`, `lt`, `geq`, `leq`, `neq` with Python halves.

Unary (`unary_operators`): `neg`, `abs`, `square`, `cube`, `inv` (Base:
1/x), `sqrt`, `cbrt`, `exp`, `exp2`, `exp10`, `expm1`, `log`, `log2`,
`log10`, `log1p`, `sin`, `cos`, `tan`, `sinh`, `cosh`, `tanh`, `asin`,
`acos`, `atan`, `asinh`, `acosh`, `atanh` (safe) / `atanh_clip`, `erf`,
`erfc`, `gamma` (SymbolicRegression's: NaN at the poles and on overflow),
`relu`, `round`, `floor`, `ceil`, `sign`, `trunc`.

All of these have sympy mappings inside PySR (`pysr.export_sympy.sympy_mappings`)
except `hypot`, `rem`, `cbrt`-variants and `exp2/exp10/expm1/trunc` — declare
those as custom (§4) so the sympy half is explicit.

Which to *recommend* is a domain question, but two defaults hold: start with
`+ - *` plus the domain's predicates; add `/` when ratios are plausible;
add anything else only with a sentence of justification that cites a source.

## 4. Custom operators: definitions, SpecialFunctions.jl, Python halves

Pattern for a custom unary operator with a domain:

```julia
dgam(x) = (x <= 0 && isinteger(x)) ? oftype(x, NaN) : SymbolicRegression.OperatorsModule.SpecialFunctions.digamma(x)
```

with Python half (restricted namespace: `math` and `abs` only)
`lambda x: math.nan if (math.isnan(x) or (x <= 0 and x == math.floor(x))) else <digamma via math>` —
and since `math` has no digamma, this particular operator's Python half is a
short series/recurrence written inline, or the operator is demoted to a
column. That is the general rule: **a custom operator is only as good as the
`math`-only Python half you can write for it.** Prefer operators whose halves
are one-liners (`math.lgamma`, `math.comb`, `math.exp`, `math.log`, `%`,
`math.floor`) and precompute the rest.

Reaching SpecialFunctions.jl: it is loaded (SymbolicRegression depends on it)
but not visible in Main. The path
`SymbolicRegression.OperatorsModule.SpecialFunctions.<f>` is often suggested,
but **it does not resolve in every build** — it raised `UndefVarError` under
PySR 1.5.10 / Julia 1.11.9 (verified). Do not rely on it without running
`check_operators.py` in the target venv. Prefer, in order: (a) a definition
using only `Base` (e.g. integer `binomial`, `log`, `exp`), (b) precomputing
the quantity as a column, (c) the preamble binding below. If a SymbolicRegression release renames the submodule,
`check_operators.py` reports the failure and the fallback is a preamble
statement (`julia_preamble` on the item; emitted as `JULIA_PREAMBLE` and run
by `run_julia_preamble()` from `experiment.py` in every process):

```julia
const SF = Base.loaded_modules[Base.PkgId(Base.UUID("276daf66-3868-5448-9aa4-cd146d93841b"), "SpecialFunctions")]
```

Functions available there: `digamma`, `trigamma`, `polygamma(m, x)`,
`loggamma`, `logabsgamma`, `beta`, `logbeta`, `zeta(s)`, `eta`, `ellipk(m)`,
`ellipe(m)` (parameter m = k^2, m < 1), `besselk(nu, x)`, `besseli`,
`besselj`, `bessely`, `expint(nu, x)`, `expinti`, `sinint`, `cosint`,
`erfinv`, `dawson`, `logfactorial`, `logabsbinomial(n, k)`. Julia
`Base.MathConstants` gives `pi`, `ℯ`, `eulergamma`, `catalan`, `golden` for
use *inside* definitions.

Ready-made definitions (total on floats, type-generic; `SFN` below stands for
`SymbolicRegression.OperatorsModule.SpecialFunctions` — write it out in full):

| name | julia | python (math-only) | domain note |
|---|---|---|---|
| `fact` | `fact(x) = (isnan(x) \|\| isinf(x) \|\| x < 0 \|\| x >= 171) ? oftype(float(x), NaN) : gamma(x + 1)` | `lambda x: math.nan if (math.isnan(x) or math.isinf(x) or x < 0 or x >= 171) else math.gamma(x + 1)` | **Julia's `gamma` THROWS `DomainError` at the poles** (verified, Julia 1.11.9) — it is not a safe operator, so guard it yourself. Restricting to x >= 0 is the simplest total form. |
| `lgam` | `lgam(x) = x > 0 ? SFN.loggamma(x) : oftype(x, NaN)` | `lambda x: math.lgamma(x) if x > 0 else math.nan` | real branch only |
| `hnum` | `hnum(x) = (x < 0 && isinteger(x)) ? oftype(x, NaN) : SFN.digamma(x + 1) + oftype(x, Base.MathConstants.eulergamma)` | needs a digamma series in `math` only — prefer a column `hk` = H_k | harmonic number H_x |
| `binom` | Base-only (recommended): `binom(n, k) = (isnan(n) \|\| isnan(k) \|\| isinf(n) \|\| isinf(k)) ? oftype(float(n), NaN) : ((isinteger(n) && isinteger(k) && 0 <= k <= n <= 60) ? oftype(float(n), binomial(Int(n), Int(k))) : oftype(float(n), NaN))` | `lambda n, k: math.nan if (math.isnan(n) or math.isnan(k) or math.isinf(n) or math.isinf(k)) else ((math.comb(math.floor(n), math.floor(k)) * 1.0) if (n == math.floor(n) and k == math.floor(k) and 0 <= k <= n <= 60) else math.nan)` | Exact integer binomials, no SpecialFunctions dependency. A Gamma-extended variant needs `loggamma`, which may be unreachable (see above) — verify before relying on it. |
| `zeta_` | `zeta_(s) = s == 1 ? oftype(s, NaN) : SFN.zeta(s)` | no `math` zeta — use a constant column (`_z3`) instead | pole at 1 |
| `ellk` | `ellk(m) = m < 1 ? SFN.ellipk(m) : oftype(m, NaN)` | no `math` K(m) — precompute as a column | complete elliptic K, parameter convention |
| `bsk0` | `bsk0(x) = x > 0 ? SFN.besselk(0, x) : oftype(x, NaN)` | precompute as a column | K_0 |
| `nlog` | `nlog(x) = x > 0 ? -log(x) : oftype(x, NaN)` | `lambda x: -math.log(x) if x > 0 else math.nan` | −log t |
| `is_even` (predicate) | `is_even(x) = isnan(x) ? x : ((isinteger(x) && abs(x) < 1e15 && iseven(Int(x))) ? one(x) : zero(x))` | `lambda x: x % 2 == 0` (truth condition) | NaN-propagating boolean |
| `divides` (predicate) | `divides(x, y) = (isnan(x) \|\| isnan(y)) ? oftype(x, NaN) : ((x != 0 && isinteger(x) && isinteger(y) && rem(y, x) == 0) ? one(x) : zero(x))` | `lambda left, right: math.isfinite(left) and math.isfinite(right) and left != 0 and left == math.floor(left) and right == math.floor(right) and right % left == 0` (truth condition) | "x divides y" |

The rows without a `math`-only Python half say so deliberately: in this
package the honest choice for zeta values, elliptic integrals and Bessel
functions of a *column* is to precompute the value as another column
(`ellk_m`, `bsk0_t`); an operator is only worth it when it will be applied to
several different columns or to composite terms. A sympy expression for the
report (`sympy: "lambda n, k: sympy.binomial(n, k)"`) is welcome in the
manifest for documentation and prover normalisation, but the package does not
need it.

`check_operators.py` evaluates the Julia half on the test grid and the Python
half in the package's restricted namespace, and compares them (agreement
where both are finite, NaN where either is undefined; for predicates, the
truth condition against Julia's 1.0/0.0 where Julia is not NaN). A mismatch
makes the environment's truth and the composing fit's truth diverge — treat
it as a failed operator, not a warning.

## 5. mathworld-rl declaration form

`mathworld.core.operators.parse_operator` accepts, in one list, any mix of:

```python
"log"                                   # a name Julia knows (Base, or the package's predicates)
"halve(x) = x / 2"                      # PySR inline definition; name parsed from it
{"name": "binom", "julia": "binom(n, k) = ...", "python": "lambda n, k: ..."}   # spelled out
```

Every dict field but `name` is optional; `loss_key` overrides the derived
key; `definition` is accepted as an alias of `julia`. Predicates are declared
the same way and *also* named in `atomic_predicate_operators`; when blocks
are composed a predicate without a Python half is refused at construction.
`scripts/vocab_to_env_config.py` emits exactly this (and a plain-PySR shape
with `--format pysr` for use outside the package). Duplicate names in one
list are rejected — the operator positions index the boost vectors.
## 6. Naming rules (enforced by the validator)

- `^[A-Za-z][A-Za-z0-9_]*$`, ≤ 8 characters preferred: names appear inside
  every printed conjecture and in loss keys.
- Not in `sympy.__dict__`, not a PySR builtin operator name, not a Julia Base
  export you might shadow (`gamma`, `beta`, `zeta`, `sign`, `mod`, `div`,
  `inv`, `rem`, `max`, `min`).
- Constants start with `_` (`_pi`, `_z3`, `_g`), features do not.
- One case convention; no unicode; no name that differs from another only by
  case or an underscore.
- Operators and columns share one namespace.

## 7. Search-space budget

- Columns in the search vocabulary (`role: feature`, plus constant columns):
  ≤ 12 core. Metadata columns are free (not searched).
- Operators: the four arithmetic ops plus at most ~4 unary and ~2 binary
  extras in the core set; each named operator is also an action dimension
  for the CA and a loss term in Julia. Predicates count as binary operators.
- If the recovery target needs an operator, that operator is core; if
  nothing in the literature needs it, it is at best optional.
- Prefer a column to an operator when the function is only ever applied to
  one column (`nlog` of `t` → a column `nlogt`); prefer an operator when it
  plausibly composes with several columns (`binom`, `hnum`, `log`).
