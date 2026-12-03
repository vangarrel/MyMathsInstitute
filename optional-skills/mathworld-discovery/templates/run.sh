#!/bin/bash
# Reproducible train + evaluate + triage for a mathworld-rl consumer package.
#
#   cd <project>                              # the folder holding marl_<domain>/ and vocabulary.yaml
#   mkdir -p runs/<run-id> && RUN_ID=<run-id> bash marl_<domain>/run.sh 2>&1 | tee runs/<run-id>/run.log
#
# Copy this next to data.py / prover.py / experiment.py and set PKG. Every knob
# is an environment variable with a visible default, and everything the run
# used is written to runs/$RUN_ID/provenance.txt (package commit, file hashes,
# resolved env_config, wall times) so a result can be tied to exactly one
# configuration. Semantics that bite (see references/running.md):
#   MAX_STEPS   counts env-steps summed over all envs (150 per env for 450 / 3).
#   TRAIN_BLOCK rollout block between forced resets; block_steps = TRAIN_BLOCK // NUM_ENVS.
#               Make it >= NUM_ENVS * max_timesteps or episodes never reach truncation.
#   max_timesteps is an env_config key on the spec, not a CLI flag.
#   SKIP_TRAIN=1 re-runs evaluation from the saved checkpoint (a slept machine, a
#               different EVAL_SPEC) without retraining.
#   EVAL_SPEC   lets evaluation run under a different spec (e.g. a maxsize cap) —
#               a comparability break; provenance records it.
set -uo pipefail
cd "$(dirname "$0")/.."
PROJECT="$(pwd)"
PKG="${PKG:-marl_domain}"                       # <- the consumer package name
REPO="${MATHWORLD_REPO:-$PROJECT/../mathworld-rl}"   # path to the separately supplied checkout
PY="${PY:-$REPO/.venv/bin/python}"              # any interpreter with mathworld importable
export PYTHONPATH="$REPO/src:$PROJECT"          # a checkout's src/ beats the installed dist
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1

RUN_ID="${RUN_ID:-run1}"
NUM_ENVS="${NUM_ENVS:-3}"
MAX_STEPS="${MAX_STEPS:-450}"
TRAIN_BLOCK="${TRAIN_BLOCK:-90}"
EVAL_EPISODES="${EVAL_EPISODES:-5}"
EVAL_MAX_STEPS="${EVAL_MAX_STEPS:-30}"
SEED="${SEED:-0}"
SPEC="${SPEC:-$PKG.experiment:SPEC}"
EVAL_SPEC="${EVAL_SPEC:-$SPEC}"
OUT="runs/$RUN_ID"
mkdir -p "$OUT"

MW() { "$PY" -c 'import sys; from mathworld.cli import main; sys.argv[0]="mathworld"; sys.exit(main())' "$@"; }
step() { printf '\n\033[1m== %s ==\033[0m  %s\n' "$1" "$(date '+%Y-%m-%d %H:%M:%S')"; }
# Run in a dedicated experiment directory. PySR intermediate outputs are retained.
fail=0
T0=$(date +%s)

step "0. provenance"
[ -x "$PY" ] || { echo "no interpreter at $PY  (set PY or MATHWORLD_REPO)"; exit 1; }
{
  echo "run_id      : $RUN_ID"
  echo "started     : $(date -Iseconds)"
  echo "host        : $(uname -srm)"
  echo "project     : $PROJECT"
  echo "mathworld-rl: $(git -C "$REPO" rev-parse HEAD 2>/dev/null || echo 'revision unavailable') ($(git -C "$REPO" log -1 --format=%ad --date=short 2>/dev/null))"
  echo "repo dirty  : $(git -C "$REPO" status --porcelain 2>/dev/null | grep -v '^??' | wc -l | tr -d ' ') tracked files modified"
  echo "params      : num_envs=$NUM_ENVS max_steps=$MAX_STEPS train_block=$TRAIN_BLOCK eval_episodes=$EVAL_EPISODES eval_max_steps=$EVAL_MAX_STEPS seed=$SEED"
  echo "experiment  : $SPEC  (eval: $EVAL_SPEC)"
  PKG="$PKG" SPEC="$SPEC" "$PY" - <<'EOF'
import os, sys, hashlib, pathlib
import mathworld, pysr, torch                       # mathworld first: it loads Julia before torch
from importlib.metadata import version
from mathworld import load_experiment
pkg = os.environ["PKG"]
print("python      :", sys.version.split()[0])
print("mathworld   :", getattr(mathworld, "__version__", "?"), "from", mathworld.__file__)
print("pysr/torch  :", pysr.__version__, "/", torch.__version__, "| agilerl", version("agilerl"))
for f in ["vocabulary.yaml", f"{pkg}/experiment.py", f"{pkg}/data.py", f"{pkg}/prover.py"]:
    p = pathlib.Path(f)
    if p.exists():
        print(f"sha256 {hashlib.sha256(p.read_bytes()).hexdigest()[:16]}  {f}")
spec = load_experiment(os.environ["SPEC"])
cfg = spec.env_config or {}
keys = ("no_of_blocks", "chosen_no_of_blocks", "max_timesteps", "terminate_on_proof",
        "cooperative_skeptic", "honest_search_length", "provability_proof_threshold",
        "strict_proof_check", "integer_param_max_bounds")
print("env_config  :", {k: cfg[k] for k in keys if k in cfg})
EOF
} | tee "$OUT/provenance.txt"
[ ${PIPESTATUS[0]} -ne 0 ] && { echo "provenance step failed — stopping"; exit 1; }

step "1. pre-flight: dataset shape and prover sanity"
PKG="$PKG" SPEC="$SPEC" "$PY" - <<'EOF' || fail=1
import os
from mathworld import load_experiment
spec = load_experiment(os.environ["SPEC"])
ds = spec.dataset_factory(0)
print("rows x cols :", ds.feature_matrix.shape, "| variables:", ds.variable_names)
prover = spec.prover_factory()
print("rho(junk)   :", prover.evaluate("%%%"), "(must be 0.0, must not raise)")
EOF
[ $fail -ne 0 ] && { echo "pre-flight failed — not training"; exit 1; }

step "2. train  (num_envs=$NUM_ENVS, max_steps=$MAX_STEPS, train_block=$TRAIN_BLOCK)"
T1=$(date +%s)
if [ "${SKIP_TRAIN:-0}" = "1" ] && [ -f "model_checkpoints/${RUN_ID}_marl.pt" ]; then
  echo "SKIP_TRAIN=1: reusing model_checkpoints/${RUN_ID}_marl.pt" | tee -a "$OUT/provenance.txt"
else
  MW train --experiment "$SPEC" \
      --run-id "$RUN_ID" --num-envs "$NUM_ENVS" --max-steps "$MAX_STEPS" \
      --train-block "$TRAIN_BLOCK" --seed "$SEED" --wandb-mode disabled || fail=1
fi
T2=$(date +%s)
echo "train wall  : $((T2 - T1)) s" | tee -a "$OUT/provenance.txt"

step "3. evaluate ($EVAL_EPISODES episodes, max $EVAL_MAX_STEPS steps each)"
CKPT="model_checkpoints/${RUN_ID}_marl.pt"
if [ -f "$CKPT" ]; then
  MW evaluate --experiment "$EVAL_SPEC" \
      --checkpoint "$CKPT" --episodes "$EVAL_EPISODES" --max-steps "$EVAL_MAX_STEPS" \
      --seed "$SEED" --csv "$OUT/eval.csv" || fail=1
else
  echo "no checkpoint at $CKPT — training did not finish"; fail=1
fi
T3=$(date +%s)
echo "eval wall   : $((T3 - T2)) s" | tee -a "$OUT/provenance.txt"

step "4. collect"
for f in "model_checkpoints/${RUN_ID}_marl_config.json" "model_checkpoints/${RUN_ID}_train_hits.csv"; do
  [ -f "$f" ] && cp "$f" "$OUT/" && echo "copied $f" || echo "(no $f)"
done

step "5. premise report — what was proved, and what must retire"
HITS="$OUT/${RUN_ID}_train_hits.csv"
"$PY" "$(dirname "$0")/premise_report.py" --experiment "$SPEC" \
    $( [ -f "$HITS" ] && echo "--hits $HITS" ) --eval "$OUT/eval.csv" \
    --vocabulary vocabulary.yaml --out "$OUT/premise_candidates.md" || fail=1

echo "total wall  : $(( $(date +%s) - T0 )) s" | tee -a "$OUT/provenance.txt"
if [ $fail -eq 0 ]; then
  echo "finished    : $(date -Iseconds)  OK" | tee -a "$OUT/provenance.txt"; touch "$OUT/DONE"
  printf '\nALL STEPS OK — outputs in %s/\n' "$OUT"
else
  echo "finished    : $(date -Iseconds)  WITH FAILURES" | tee -a "$OUT/provenance.txt"; touch "$OUT/FAILED"
  printf '\nfinished with failures above (see the step headers)\n'
fi
exit $fail
