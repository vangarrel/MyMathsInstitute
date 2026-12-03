# Programme Synthesis Protocol

Round synthesis and programme synthesis have different scopes. A successful round synthesis certifies one mechanism's verified output. The programme synthesis integrates all promoted rounds and states honestly whether the original target is solved or only substantially advanced.

The root synthesis is not accepted by authorship or by copying compiled round files. It has its own canonical artifact, live root-input manifest, exact proof-coverage manifest, input hashes, claim ledger, source scope, critic consensus, fresh independent critic, compilation check, strict gate, and promotion step.

## Pipeline

After all rounds are closed and every end-of-round checkpoint is reviewed and acknowledged, first verify that each successful promotion has automatically updated `output/round-evaluations.json/.md` and `output/root-synthesis-inputs.json`, then run:

```bash
python <skill-dir>/scripts/new_programme_synthesis.py \
  --problem-dir <problem-dir> --canonical-author <root> \
  --author-team <team-A> --author-team <team-B>
```

Fill `programme-synthesis/canonical/synthesis.tex`. It must print every hash in the maintained root-input set, include every exact registered statement, and contain exactly one byte-identical copy of each accepted proof's marker-delimited audited payload. Complete the claim ledger with resolved evidence paths and independent reviewers.

Freeze only after the synthesis compiles and makes no placeholders or open-gap claims:

```bash
python <skill-dir>/scripts/freeze_programme_synthesis.py \
  --problem-dir <problem-dir> --target-status substantial_progress
```

Two independent critic teams audit the exact frozen hash, then a fresh critic who is neither an author nor one of those critics repeats the audit. Fill the hash-bound reports and `critique/verdict.json`. Any mathematical edit invalidates both reviews.

Run and promote:

```bash
python <skill-dir>/scripts/validate_programme_synthesis.py --problem-dir <problem-dir>
python <skill-dir>/scripts/promote_programme_synthesis.py --problem-dir <problem-dir>
```

The gate checks canonical and live root-input hashes, exact proof coverage, compilation, claim evidence, reviewer independence, source scope, critic consensus, fresh acceptance, open findings, and target-status honesty. Promotion copies the exact audited capsule and its ledgers to `output/synthesis/`, rebuilds the progress index, and closes the operational goal. A later successful-round promotion automatically invalidates the frozen integration and reviews and marks promoted synthesis output stale. It does not create or upgrade `output/solution/`; only a separately verified target proof can do that.

Verified negative results are first-class synthesis inputs. A counterexample, obstruction, classification, or no-go theorem may substantially solve the practical discovery question while leaving the originally hoped-for positive theorem false or open. State that distinction explicitly.
