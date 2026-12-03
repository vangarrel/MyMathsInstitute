# Non-degeneracy: uniformity, the premise set, and the skeptic

Any domain rich enough to be interesting contains infinitely many statements that
are true and provable. A provability measure alone *rewards* all of them equally —
they score 1.0 — so an episode terminates on the first one the search stumbles
into, the conjecturer collects its largest reward, and the run produces nothing
new. This happened in the paper's own setting (rank-nullity is true of every
datapoint) and it will happen in yours.

The system's answer has three parts, and they only work together: a **uniformity
gate** on atoms, a **premise set** that everything uniform retires into, and a
**competitive skeptic**. Read §2 before you conclude that anything the gate caught
was worthless — that inference is the most expensive mistake in this file.

## 1. The uniformity gate — the primary mechanism

**An atomic formula that is true on *every* datapoint, or on *none*, is "uniform",
and a statement containing a uniform block earns no reward and cannot terminate the
episode.** The environment computes, for each atomic block, the fraction of
datapoints it holds on (`compute_uniformity_and_repeats` → `blk_evals`); a fraction
of exactly 0.0 or 1.0 marks that block uniform, and the conjecturer's large proof
reward `c_form` and the termination flag are both gated on `uniform_block_val ==
0.0`.

The point is subtle and is what makes interesting statements reachable at all:
**the gate applies to the atoms, not to the whole statement.** The paper's target
is

    {b_1 = 0}  ⟹  {V − E + F = 2}

Neither atom is uniform: `b_1 = 0` holds on spheres but not tori or Klein bottles,
and `V − E + F = 2` likewise. But the *implication* is true on all of D. That is
the shape a discovery takes here — a true global statement built from atoms that
each split the data.

So the gate does not ask "is this statement worth anything?". It asks a narrower,
purely relational question: **does each piece of this statement discriminate
between the objects in D?** That is a fact about the statement's relationship to
the current dataset, not about its mathematical content.

**The trap that makes this fail silently.** The gate is a property of a
composition, and in `mathworld-rl` it is bundled with the repeat/overlap
diagnostics behind `_composes_blocks(n)`, which is false for a single block:

```python
if not self._composes_blocks(len(self.selected_blocks)):
    no_uniform_or_repeat = True     # single-block steps bypass the gate
```

**A `no_of_blocks: 1` run therefore has no anti-triviality protection at all.**
Every single-block step can terminate on a tautology. If your domain's target is a
single equation you still want `no_of_blocks >= 2` so the gate is live — or you
must supply the protection yourself (§5). Check this before any long run; it is
invisible until you read the conjectures and notice they say nothing.

## 2. Uniform does not mean worthless

The gate cannot distinguish two very different populations, and does not try to:

- **Vacuities** — arithmetic identities of the operator set (`binom(v, 1) = v`,
  `0! = 1`), facts about a constant column, statements mentioning no data at all.
  These are true of *any* dataset you could have supplied.
- **Global theorems of your class of objects** — statements true on all of D
  *because of the mathematics*, which someone would have had to prove. A familiar example is rank–nullity for a matrix over a field. A finite data set can suggest this identity. A proof uses the induced isomorphism from the source modulo the kernel onto the image.

Both get the same treatment from the environment, and that is correct: an episode
that terminates on a statement true everywhere teaches the agents nothing about
*which* objects are which, whether or not a human would call it a theorem. But the
two populations are worth completely different amounts **to you**, and the run
gives you no signal separating them. **Therefore every uniform statement the run
proved must be surfaced and read by a person (§4), never discarded on the strength
of the gate having caught it.**

Four questions separate the populations, in the order worth asking:

1. **Which data columns does it mention?** None, or only constant ones → vacuity.
2. **Does it survive a column scramble?** Permute each column independently and
   re-evaluate: this destroys every real relation between quantities while
   preserving each column's marginal distribution. A statement still true after
   scrambling is an identity of the *operators*, not a fact about the objects.
3. **Is it implied by an existing premise**, or a syntactic variant of one already
   promoted? Then it is background, already accounted for.
4. **Would proving it require the domain's mathematics?** The judgement a human
   (later, a judging feature) makes. Rank–nullity requires a linear map and finite-dimensional source. The operator identity `binom(v, 1) = v` holds for every nonnegative integer.

Only 1–3 are mechanical. Leave 4 explicitly open in the ledger rather than
guessing it — an unjudged entry is recoverable, a deleted one is not.

## 3. The premise set — retirement, not rejection

Premises are what the prover is *told*. They do two distinct jobs:

- **They make good statements provable.** The paper's implication is only provable
  given `b_0 = 1` and `b_2 = 1` (connectedness, orientability) as hypotheses;
  without them the prover fails on a true statement and the feedback loop starves.
  Designing the premise set is designing what the system already knows, and the
  relationship between that knowledge and the data "should have a large impact on
  performance".
- **They are where everything uniform retires to.** When a run keeps producing a
  formula true on all of D — vacuity or theorem, the treatment is identical — the
  response is not to tighten a threshold. It is to *add that formula to the
  premises* and rerun. The prover then knows it, the gate denies it reward, and
  the search has to go past it.

The rule is **promote and never re-attempt**, and the reason is independent of
worth: a second episode terminating on a statement already established yields no
information, but pays the same reward as a discovery. Retiring it is monotone
progress — the premise set grows, the prover gets stronger (statements that follow
from the new premise become provable), and the frontier moves. Yesterday's theorem
becomes today's background. This is the system's model of concept formation, and
it is why the loop is run several times rather than once.

Two things follow for how the premise set is kept:

- **Every entry keeps its provenance and its judgement separately.** Where it came
  from (a paper, or `run:<run-id>` that rediscovered it), what it says, and — as
  its own field — whether anyone has decided it was a genuine discovery. Default
  that field to unjudged. A premise set that records only the statement throws
  away exactly the information a later judging pass needs.
- **It lives in `vocabulary.yaml`, versioned, not scattered through prover code**,
  so promotion goes through the `math-vocabulary` update path and the user sees
  and approves each addition.

## 4. Surfacing what was promoted

The environment refuses uniform statements *reward*; it does not hide them.
`_append_training_hits` writes every env-step whose provability is exactly 1.0 to
`<save_dir>/<run-id>_train_hits.csv`, **independent of uniformity and of
termination**. So that file already contains the gated-out uniform statements — the
candidate-premise pool — mixed in with the contingent hits. Nothing else in the
pipeline distinguishes them, which is why the pool has to be extracted
deliberately.

After every run, before reading anything else:

```bash
python <skill>/templates/premise_report.py \
    --hits model_checkpoints/<run-id>_train_hits.csv \
    --eval eval.csv --vocabulary vocabulary.yaml \
    --out premise_candidates.md
```

It re-evaluates each proved statement's atoms against the dataset, classifies each
as CONTINGENT (terminated legitimately), UNIFORM (gated — candidate premise),
VACUOUS (mentions no data column, or survives a column scramble) or KNOWN (already
a premise), and writes a ranked report plus the YAML block to paste under
`premises:`. Uniform statements are listed in full, never summarised as a count:
the whole purpose is that a genuine discovery sitting in that pool cannot be
missed. Copy the block into `vocabulary.yaml` with `judged: false`, get the user's
decision on the additions, and rerun.

The judgement field is deliberately inert for now — a future feature will read
these entries and rule on which were genuine discoveries. Until then, the
requirement is only that nothing interesting is silently dropped between the run
and the ledger.

## 5. The competitive skeptic — why the opposition is not decoration

On a hit the conjecturer receives `+alpha_conj * provability` and the skeptic
receives `-alpha_ref * provability`: **a negative reward equal in magnitude to the
conjecturer's gain.** The skeptic is therefore directly penalised by early, easy
terminations, and its only instrument is the data distribution — so it learns to
move weight onto the datapoints where cheap statements break.

This is why the adversarial default matters, and why `cooperative_skeptic: true`
is sound *only* where the hit criterion itself excludes trivial statements (the
package's own documentation says so: with strict float64 equality and a calibrated
gap between real hits and the best cheat, the adversarial rationale is void and the
skeptic can only sabotage). Under a tolerance-based numerical prover, that
condition does not hold — keep the skeptic adversarial. In the paper's words its
role is "preventing an early and trivial statement terminating an episode too
soon".

The two mechanisms cover different failure modes: the gate blocks statements that
are trivial *by construction*, the skeptic blocks statements that are trivial
*given the current attention* — true on the sub-population the search happens to be
looking at. Together they closed the problem in the paper's setting.

## 6. What the domain must supply

The environment gives you the gate; the domain has to make it meaningful.

- **No constant columns.** A column with one distinct value is a tautology
  generator: any formula built from it alone is uniform, and where the gate is
  bypassed (§1) it is a free win. This happens easily when a slice of data is
  withdrawn — a layer that was only nonzero at n = 3 becomes identically zero when
  n = 3 is dropped. Check `len(set(column))` for every feature before a run.
- **Atoms that split the data.** The dataset must contain objects on both sides of
  the interesting predicates. If every instance satisfies your candidate
  antecedent, the implication is vacuous and the antecedent is uniform. Same
  requirement as "the skeptic can only reweight variation that exists", seen from
  the other end.
- **A premise set written down before the first run**, containing at minimum the
  domain's standard identities and any arithmetic identity your operator set makes
  expressible (`binom(v, 1) = v`, `x! = 1` at `x ∈ {0, 1}`).
- **If you must run single-block**, supply the missing protection in the prover:
  score 0 unless the statement is *contingent on the data* — true on the held-out
  rows and false on a scrambled copy. A tautology survives scrambling and is
  rejected; a real relation does not. This is a substitute for the gate, not an
  improvement on it, and it belongs in the prover rather than the environment.
  Note it rejects genuine global theorems too (they are contingent on the objects
  but the scramble test cannot see the objects) — another reason to prefer
  `no_of_blocks >= 2` and the ledger.

## 7. Reading a run for degeneracy

Before believing any result, take the statements that terminated episodes and ask
of each: which columns does it mention; is each atom true on a proper subset; does
it survive a column scramble; is it a restatement of a premise. Then take the
statements that scored 1.0 and did *not* terminate, and run them through §2's four
questions — that pool is where a uniform discovery hides.

A run whose hits are all tautologies is not a failed experiment, it is an
uncalibrated one, and the calibration is §1's regime choice, §6's dataset hygiene,
and the premise set.
