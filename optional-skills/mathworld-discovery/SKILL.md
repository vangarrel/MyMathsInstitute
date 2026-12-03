---
name: mathworld-discovery
description: >-
  Adapt and run the multi-agent RL mathematical-discovery system of Aggarwal,
  Kim, Ek & Mishra (arXiv:2603.04528) — a Conjecturing agent (PySR-driven
  symbolic search), a Skeptical agent that reweights the data distribution,
  and a domain prover scoring provability — implemented by the `mathworld-rl`
  package (import name `mathworld`). For any new problem it first chooses the
  conjecturer's vocabulary (dataset columns + PySR operators) with the
  `math-vocabulary` skill, from the literature and with the user's approval,
  then ports the domain. Use whenever the task is to apply that system to a
  new mathematical problem, port a math domain into the
  conjecturer/skeptic/prover architecture, run automated conjecturing over a
  dataset of mathematical objects, extend the paper's MathWorld experiments,
  write a prover or provability measure, or interpret conjecture output —
  even if the user only says "run the discovery loop on X", "find relations
  in this data" or "apply the paper to problem Y" without naming the package.
---

# MathWorld multi-agent discovery

## The system in one paragraph

Mathematical concepts emerge from an interplay of processes: conjecturing,
attempts at proof, and shifting attention across examples. The system models
this as a two-agent Markov game inside an environment ("MathWorld") that holds
(i) a dataset D of mathematical objects and (ii) a provability measure
rho : statements -> [0, 1]. The **Conjecturing agent (CA)** steers a symbolic
regression search (PySR with custom losses) that produces candidate statements
from the data. The **Skeptical agent (SA)** adversarially reweights the
datapoints — an *evolving data distribution* — trying to prevent an early,
trivial statement from ending the episode. Every statement is scored by rho;
crossing the provability threshold (plus non-degeneracy checks) terminates the
episode with a large reward for the CA and an equal penalty for the SA, with a
smaller intermediate reward for longer statements. Training is MADDPG
(centralised critics, decentralised execution). The paper established (by
ablation) that this *combination* is what does the work — so for new
discovery, run the full system: all components on, no need to re-prove the
point.

Hold on to the two load-bearing couplings when making any design decision:

1. **Conjecturing is conditioned on a varying data distribution.** The CA's
   loss weights datapoints by the SA's weights, so *which* patterns are visible
   changes over the episode. Restricting attention to a sub-population is how
   hard-to-see invariants (b_1 in the paper; a dimension-dependent constant in
   a new domain) first become detectable — the Euler-characteristic story.
2. **Questioning is disciplined by provability.** rho is not an accuracy
   metric on the training data; it measures whether the statement survives an
   independent standard (a prover over a premise set, a held-out computation).
   Even rho = 0 informs the next conjecture, because it shapes the rewards.

A third pressure runs against both: **a provability score rewards every true
statement equally**, and any interesting domain contains infinitely many easy
ones (arithmetic identities, facts about a constant column, tautologies using
no data). The system's answer is the *uniformity gate* — an atomic formula
true on every datapoint, or on none, earns no reward and cannot end an episode
— together with a *premise set* that everything uniform retires into, and the
*competitive skeptic* whose equal-and-opposite penalty on a hit makes it work
to prevent cheap ones. Get this wrong and a run terminates instantly on
`binom(v, 1) = v` and produces nothing.

The gate measures *contingency, not worth*: it asks whether each piece of a
statement discriminates between the objects in D. A uniform statement can
still express a theorem about the whole class. For a matrix the rank plus the
nullity equals the dimension of the source, by rank–nullity. The rule
is the same for both — **promote it into the premise set and never re-attempt
it** — but which one it was matters to you, so every uniform statement a run
proved gets surfaced and read, never discarded because the gate caught it.
`references/non-degeneracy.md` is the whole mechanism, including the trap that
a single-block run bypasses the gate entirely.

A fourth choice sits underneath all of them: **what the CA is allowed to
say.** The
statement space is fixed by the dataset's columns and PySR's operators before
any learning happens, and the paper's result depended on giving raw material
(ranks, nullities, dimensions) in which the target concepts (chi, Betti
numbers) were expressible but not pre-assembled. That choice is made
deliberately, from the problem's literature and with the user's sign-off, by
the `math-vocabulary` skill — never improvised inside `data.py`.

Everything else — the environment, both agents, rewards, MADDPG training,
checkpointing, evaluation, the CLI — comes from `mathworld-rl` and is NOT
rewritten per domain. A new domain is exactly three hand-written files plus
two generated from the approved vocabulary.

A premise inferred from sampled data is a search filter for this experiment. Record its domain and evidence. A mathematical proof using it needs an independent justification or an explicit hypothesis.

## The workflow

### 0. Establish the runtime

Training uses a separately supplied source checkout of `mathworld-rl`. The archived workflow targets version 0.2.0 (commit `dd7a3279de5183a1803bf6025bdccafb12b1b153`), Python 3.11 or later and the PySR/Julia backend. Record the version available to the researcher. Use its package metadata, examples and training-mode documentation for the supported flags. Import `mathworld` before `torch`, as the runtime loads Julia.

With the researcher's checkout and its dependencies installed, verify that `import mathworld` resolves to that installation. If the runtime is unavailable, the vocabulary and experimental design can still be prepared. Leave training and measured results pending.

### 1. Frame the discovery target

Write down, before any code: the objects the claims quantify over; the
quantities a statement could mention; what a *known or suspected* relation
looks like in those quantities (the recovery target that makes results
interpretable — the paper deliberately chose a problem where "interesting" was
known); and which populations must vary for the target to be non-degenerate
(if a constant could be n+1 or vol(Delta*) or 2, the dataset must contain
instances that separate them — the skeptic can only reweight variation that
exists). This framing is also the input to the next step, so write it into
`problem_frame.md` in the project folder (the `math-vocabulary` template).

### 2. Choose the vocabulary — the gate for every new problem

Look in the project folder for `vocabulary.yaml`.

- **No `vocabulary.yaml`, or none of its items has `status: selected`** —
  this is a new problem. Invoke the `math-vocabulary` skill now (Skill tool,
  name `math-vocabulary`) and follow it to the end: it probes the runtime,
  searches and saves the literature of the problem (`literature/`), extracts
  the quantities, special functions, sequences and theorems people use,
  classifies every candidate as a precomputable column or a Julia operator
  PySR can run, writes `vocabulary_proposal.md` + `vocabulary.yaml`, and asks
  the user which items to keep. **Do not port until the user has selected.**
  A run whose vocabulary nobody chose is not an experiment on the problem, it
  is an experiment on your guesses.
- **`vocabulary.yaml` with selected items exists** — reuse it. Regenerate the
  derived files (below) rather than editing them, and re-run its validator if
  the file changed.
- **Changing vocabulary later** (a promoted theorem, a new operator suggested
  by the eval output) goes through the same skill in update mode: add the item
  with its provenance (`sources: [run:<run-id>]` or a paper), get the user's
  decision, regenerate. The YAML is the record of *why* every column exists.

Then generate the code the port imports:

```bash
python <math-vocabulary>/scripts/validate_vocabulary.py vocabulary.yaml
python <math-vocabulary>/scripts/check_operators.py   vocabulary.yaml   # in the venv with pysr
python <math-vocabulary>/scripts/vocab_to_env_config.py vocabulary.yaml --out marl_<domain>/
```

`vocab_env_config.py` (VARIABLES in order, METADATA_COLUMNS, the
`atomic_*_operators` lists with custom-operator declarations, sympy mappings,
the Julia preamble, PySR hints) and `features.py` (one compute stub per
precomputed column, carrying its recipe, precision and independence notes)
land in the consumer package. Nothing in `data.py` or `experiment.py` should
restate a column name or an operator: they import them.

### 3. Port the domain: three files

Create a small consumer package (e.g. `marl_<domain>/`) with `data.py`,
`prover.py`, `experiment.py`, next to the generated `vocab_env_config.py` and
`features.py`. Read `references/porting.md` for the decision rules (row
granularity, GroupedData, blocks, degeneracy hygiene) and
`references/provers.md` for the prover contract and patterns. Start from
`templates/`. Fill in the `compute_*` stubs of `features.py` — that is where
the domain's numerics live — and validate them against an instance with a
known closed form before building the corpus. The one scaling trap, stated
here because it is irreversible later: **a row is a thing the skeptic can
reweight**, and the skeptic's observation is `n_rows x no_of_blocks` wide —
keep the outer table at the granularity of objects (one row per instance, per
(instance, k), per manifold), never per sampled point; per-point data goes in
`GroupedData`.

### 4. Verify the port before any training

Training amplifies whatever the port got wrong, so check first:

- `validate_vocabulary.py` passes and `check_operators.py` reports VERIFIED
  for every operator in the venv that will train (UNVERIFIED means the Julia
  half was never executed — a custom operator that throws ends the search).
- `dataset_factory(0).feature_matrix.shape` — small rows count, columns in
  `VARIABLES` order, metadata columns absent, `_0`/`_1` appended only in the
  logical regime.
- `prover.evaluate(<a statement you believe>)` is ~1.0; a false statement
  scores low; `prover.evaluate("%%%")` returns 0.0 *without raising* — one
  exception ends an episode mid-run.
- If the data is numerical: confirm the data pipeline against an exactly-known
  instance before trusting it (the domain data, not the RL, is where silent
  wrongness lives — and a fabricated coefficient will be "discovered" as confidently
  as a real one).
- Every recovery target in `vocabulary.yaml` is true on all rows (including
  held-out) at the prover's tolerance and its false mutations are not.
- **No feature column is constant** (`len(set(col)) > 1` for each): a constant
  column is a tautology generator. This breaks easily when a slice of data is
  withdrawn.
- **The anti-triviality gate is actually live.** It is bypassed on
  single-block steps, so a `no_of_blocks: 1` run has none. Either run with
  `no_of_blocks >= 2`, or give the prover the contingency check in
  `references/non-degeneracy.md` §6.
- Each atom of every recovery target is true on a *proper subset* of the data
  — neither all rows nor none — or the gate will reject the target itself.
- A 20-step smoke run produces statements that look like formulae in your
  variables:
  `mathworld train --experiment marl_<domain>.experiment:SPEC --max-steps 20 --num-envs 2`

### 5. Train and evaluate

`references/running.md` has the full CLI, output layout, training modes and
compute expectations. The shape of a real experiment:

```bash
mathworld train    --experiment marl_<domain>.experiment:SPEC \
                   --run-id <name> --max-steps <500+> --num-envs <2-4>
mathworld evaluate --experiment marl_<domain>.experiment:SPEC \
                   --checkpoint model_checkpoints/<name>_marl.pt \
                   --episodes 15 --csv eval.csv
```

Evaluate over many episodes and read *rates* of producing/proving statements
with the target concepts, not single lucky episodes — the search is stochastic
and the same content recurs across episodes at very different frequencies.

Run through `templates/run.sh` rather than bare CLI calls: it records
provenance (package commit, file hashes, resolved env_config, wall times) into
`runs/<run-id>/provenance.txt`, marks completion with `DONE`/`FAILED`, runs the
premise report, and **clears PySR's `outputs/` scratch after every phase** —
each fit leaves a timestamped directory behind, thousands per run, that nothing
reads back. `SKIP_TRAIN=1` re-runs evaluation from the saved checkpoint;
`EVAL_SPEC=` evaluates under a different spec (a `maxsize` cap when the
deterministic policy asks for searches it never explored — see
`references/running.md`, and report it as the comparability break it is).

### 6. Interpret and iterate

Read the evaluation CSV (every conjecture with its rho) and the training-hit
log. Then close the loop the way the paper does:

- **Bucket statements by meaning, not by string.** The search rediscovers the
  same content in many syntactic forms; normalize (sympy or by hand) before
  counting "how often was the concept found".
- **Run the premise report before reading anything else.**
  `templates/premise_report.py` reads `<run-id>_train_hits.csv` (which records
  *every* statement that scored provability 1.0, gated or not, terminating or
  not) plus the eval CSV, re-evaluates each statement's atoms against the
  data, and splits them into CONTINGENT (a legitimate discovery), UNIFORM
  (true everywhere — gated, candidate premise), VACUOUS (no data columns, or
  survives a column scramble) and KNOWN. It writes a report and a ready-made
  `premises:` block. This is the only place the uniform pool is visible; a
  real discovery lost there is lost silently.
- **Uniform is not the same as worthless.** A statement true on all of D may
  hold on mathematical grounds or follow formally from the operator set. The environment
  cannot tell, and refuses both reward. Read every UNIFORM entry yourself
  against `references/non-degeneracy.md` §2's four questions before deciding
  which it was, and leave the verdict explicitly unjudged rather than guessing.
- **Promote what is always true, then never re-attempt it.** Whatever it turned
  out to be, the treatment is the same: add it to the *premises* (what the
  prover knows) or make it a *feature*, and rerun. The prover then knows it,
  the gate denies it reward, and the search must go past it — yesterday's
  theorem becomes today's background. Do the promotion through
  `vocabulary.yaml` (step 2, update mode) so each entry carries its provenance
  (`sources: [run:<run-id>]`) and a separate `judged:` field, and the user has
  agreed to the addition. This is the system's model of concept formation;
  expect to go around several times.
- **Check the terminating hits for vacuity too.** Which data columns does each
  mention (none, or only constant ones → vacuous); is each atom true on a
  proper subset; does it survive a column scramble. A run whose hits are all
  tautologies is uncalibrated, not failed — `references/non-degeneracy.md` §7.
- **Feed provability back into questioning.** If good conjectures score 0,
  the prover's knowledge is too weak (extend premises, loosen the numeric
  threshold, widen held-out coverage) — fix rho rather than lowering the bar
  to accuracy-on-training-data, which collapses the whole point.
- **Move to logic only when the claim is logical.** One block = a direct
  formula (the usual case). Switch to `no_of_blocks >= 2` (implies /
  conjunction / logical_neg over predicate-rooted atoms) when the target is
  genuinely conditional — e.g. a statement gated on dimension or an invariant
  vanishing. The predicates you may use are the ones selected in the
  vocabulary.

## Reference map

- The engine's `examples/` directory in a compatible checkout illustrates single-block regression, multi-block logic and an external prover. The local `templates/` directory supplies starting points for a new domain.
- `math-vocabulary` skill — the vocabulary gate: literature search, column /
  operator feasibility, the proposal + `vocabulary.yaml`, the generator for
  `vocab_env_config.py` and `features.py`.
- `references/non-degeneracy.md` — **read before the first run.** Why easy
  statements win, the uniformity gate on atoms (and the single-block bypass),
  why uniform ≠ worthless and how to tell the two populations apart, the
  premise set that everything uniform retires into, surfacing the candidate
  pool, the competitive skeptic, the dataset hygiene the gate depends on, and
  how to read a run for degeneracy.
- `templates/premise_report.py` — post-run triage: classifies every proved
  statement as contingent / uniform / vacuous / known and emits the
  `premises:` block to paste into `vocabulary.yaml`.
- `templates/run.sh` — the reproducible train → evaluate → collect → premise
  report driver: provenance file, `DONE`/`FAILED` markers, `SKIP_TRAIN` /
  `EVAL_SPEC` switches, and preserved PySR intermediates for each experiment.
- `references/porting.md` — dataset decisions that remain after the
  vocabulary is fixed: rows, GroupedData, held-out split, blocks, degeneracy
  hygiene, numerical caveats; how the vocabulary artefacts are consumed.
- `references/provers.md` — the five-point prover contract, shipped prover
  classes, the numerical held-out pattern, tolerances for float data, the
  Lean/SubprocessProver seam, caching.
- `references/running.md` — install/env quirks, CLI, training modes, output
  files, compute budgets, troubleshooting.
- `templates/` — minimal `data.py`, `prover.py`, `experiment.py` to copy;
  they import from the generated `vocab_env_config.py` / `features.py`.
