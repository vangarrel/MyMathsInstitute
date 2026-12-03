# Installing, running, reading output

## Install and environment

- Supply a compatible `mathworld-rl` checkout or a wheel provided by its maintainers. Record the version and use the environment specified by that package. The workflow was written for 0.2.0.
- Julia is required; PySR resolves the Julia packages declared in
  `src/mathworld/juliapkg.json` automatically on first use (network needed
  once). Deps: agilerl>=2.9, pysr>=1.5.10,<2, torch>=2.11, pettingzoo,
  gymnasium, numpy>=2, pandas, sympy.
- **Import order**: `mathworld` (or `pysr`) before `torch`, in every entry
  point, including your own scripts. Loading Julia after torch can segfault
  with no traceback. The package raises early if torch got there first
  (override: `MATHWORLD_ALLOW_TORCH_FIRST=1`); spawned workers are handled.

## CLI

```bash
mathworld train    --experiment <module.path>:SPEC --run-id <name> \
                   --max-steps <N> --num-envs <k> [--wandb-mode disabled]
mathworld evaluate --experiment <module.path>:SPEC \
                   --checkpoint model_checkpoints/<name>_marl.pt \
                   --episodes <E> --csv eval.csv
```

`--experiment` takes `"package.module:attribute"`; the attribute may be an
`ExperimentSpec` or a zero-arg callable returning one. From Python:
`train_maddpg(max_steps=..., num_envs=..., **SPEC.training_kwargs())`.

Training writes `<save_dir>/<run>_marl.pt` plus a `_config.json` sidecar with
the exact resolved configuration (evaluate re-reads the same spec, so dataset
and prover cannot drift). Training hits are captured to
`<save_dir>/<run>_train_hits.csv` as they happen.

## Compute expectations

Each environment step runs one PySR fit per selected block (plus a scaffolding
fit when >= 2 blocks compose) and one prover call. On a laptop-class CPU the
paper-scale runs (hundreds of training steps, 15 eval episodes) took ~8-10
hours; a 20-40 step smoke run with `--num-envs 2` takes minutes-to-tens-of-
minutes, dominated by PySR. First-ever run pays Julia compilation (several
minutes). Budget accordingly and always smoke-test before a long run.

## Run the full system

For new discovery, keep every component on — conjecturer, skeptic, and
provability rewards together are what produce the interesting statements (the
paper established this once by ablation; it does not need re-establishing per
domain). Report *rates* over evaluation episodes (fraction of statements
containing / proving the target concepts), not single episodes.

**The opt-in feature set grows; read it from the checkout, not from here.**
`features_to_add/LEDGER.json` maps each feature note to the commit that
implemented it, the config flags and env vars it introduced, and a one-line
summary; `docs/training-modes.md` is the prose manual and flags which features
are *comparability breaks* (they move reward or loss scales, so curves from
runs with different settings cannot be compared). As of this writing that
covers the cooperative skeptic (`MW_COOPERATIVE_SKEPTIC`), reset bootstrapping
(`MW_RESET_BOOTSTRAP`), the skeptic reward rebalance (`MW_SKEPTIC`), the fair-
random baseline (`mathworld baseline`), training-hit capture (always on), plus
the search-shape and novelty group — `honest_search_length`, repetition
pressure, novelty-gated `c_div`, a persistent novelty archive, action-bound
floors, complexity gradient and the invariance-objective rebalance. Assume the
list has grown since; check it before every campaign and record the settings
you chose in `experiment.py`. Everything a run actually used is in the
sidecar's `resolved_env_config`.

## Per-run output

PySR writes a directory for each fit. Run experiments in a dedicated working directory and account for this output when choosing a budget. The shell template preserves these files. After collecting the run's results, the researcher can decide which generated files to archive.

## Evaluation can be far slower than training

Training steps run PySR in parallel worker processes with exploration noise on
the actions; evaluation runs one env in the main process with the
deterministic policy. If the end-of-training policy asks for a search size it
rarely explored (run periods_v1 asked for `maxsize` 30, the default ceiling,
while 98.7% of its training fits stayed ≤ 16), a single evaluation fit can run
for tens of minutes, and the eval `--step-timeout` watchdog cannot help — it is
a SIGALRM in Python, which cannot interrupt a Julia call. Check the newest
`outputs/*/hall_of_fame.csv`: a rising complexity column and fresh mtime means
slow, not hung. The remedy is an evaluation-only spec that caps
`integer_param_max_bounds={"maxsize": N}` at the size training actually used
(`EVAL_SPEC=` in `templates/run.sh`) — a comparability break that the sidecar
records and the report must state. Also keep the machine awake (`caffeinate -i`
on macOS): a laptop that sleeps mid-fit can leave a Julia worker wedged after
wake, and evaluation writes no partial output.

## Reading the output

- `eval.csv`: one row per evaluation step — conjecture string, provability
  score, rewards, block diagnostics. This is the primary artifact.
- `<run>_train_hits.csv` (next to the checkpoint, not in the cwd): every
  training step whose provability was exactly 1.0, with timesteps — useful for
  "when did it first find X", and the **only** record of statements the
  uniformity gate refused, since those neither terminate an episode nor
  reappear in eval. No file is written for a hit-free run (a short smoke run
  often has none; the eval CSV is then the only source).
- `premise_candidates.md` from `templates/premise_report.py`: the triage of
  both files into contingent discoveries, uniform candidates-for-promotion,
  operator identities and stale statements. Run it before reading anything
  else — see `non-degeneracy.md` §4.
- Bucket conjectures by mathematical content before counting: normalize with
  sympy (expand, canonical ordering) or a hand map; the same relation appears
  in many syntactic guises. The paper's headline metrics were "% statements
  containing chi / b_1" and "% proven statements containing them" — define
  the analogous target-concept detectors for the domain up front, so runs are
  comparable.
- Provability-vs-attention: join eval rows with the skeptic's weight
  diagnostics to see *which sub-population* a discovery was conditioned on —
  that is the evolving-distribution story and worth reporting.

## Troubleshooting

- `Failed to spawn: pytest` / console scripts broken after moving the repo:
  the venv's shebangs embed absolute paths — `uv sync --reinstall`.
- Env refuses to construct with a predicate/operator complaint: a composed-
  blocks run needs every predicate to carry both Julia and Python halves, and
  at least one predicate must be configured. If the operator came from
  `vocabulary.yaml`, fix it there (halves, `julia_preamble`), re-run
  math-vocabulary's `check_operators.py`, and regenerate `vocab_env_config.py`
  — never patch the generated file.
- `UndefVarError: SF` from Julia: a custom operator uses SpecialFunctions.jl
  but `run_julia_preamble()` did not run in that process — it must be called
  at module level of `experiment.py` (the template does), before any PySR
  model is built.
- Statements evaluate all-zero on the scaffolding side: an operator is missing
  its row-wise Python implementation (refused at construction in current
  versions; silent zeros in old ones).
- Julia/PySR hangs or segfaults at startup: torch was imported first
  somewhere (check custom entry points); or the Julia depot is cold —
  rerun once.
- Worker factories raising = episodes dying silently: run one env step in a
  plain Python process first (no spawn) to surface the traceback.
