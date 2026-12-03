# Loop Folder Schema

This schema keeps autoresearch history navigable. Root folders hold current state and large assets. Loop folders hold chronological trace evidence.

## Root

```text
records/
  ACTIVE_CONTRACT.yaml
  INDEX.md
  index.html
  FRONTIER.md
  TODO.md
  TODO_COMPLETED.md
  RESOURCE_LEDGER.md
  DATA_LEDGER.md
  RESULTS_LEDGER.md
  COMPUTE_PROFILE.json
data/
  README.md
  manifests/
  raw/
  downloads/
  cache/
results/
  README.md
  index.json
  current/
  runs/
traces/
  loop_0000_initialization/
  loop_0001_short_slug/
```

`records/index.html` is generated from loop JSON files. It is safe to regenerate.

`data/` stores real source data, downloads, manifests, hashes, licenses, and source notes. Large data should be git ignored or tracked with a data-versioning tool.

`results/` stores main goal outputs. A loop may create a result, but the accepted or current result belongs in root `results/`, not inside one trace folder.

## Loop Folder

```text
loop_NNNN_short_slug/
  _short_slug
  manifest.json
  goal_contract_snapshot.yaml
  loop.md
  metrics.json
  evidence_ledger.csv
  reference_log.md
  resource_log.md
  decision_log.md
  reviewer_log.md
  verification.md
  compute_profile.json
  main/
  agents/
  research/
  literature/
  latex/
  scripts/
  data_refs/
  results_snapshots/
  figures/
  logs/
  checks/
  artifacts/
  branches/
```

The `_short_slug` file is intentionally visible in file explorers. Its filename must be 50 characters or less, including the leading underscore. The file body can hold one or two sentences.

## Manifest Fields

Required fields include:

```json
{
  "schema_version": "autoresearch-loop-v1",
  "loop_number": 1,
  "title": "short title",
  "slug": "short_slug",
  "created_at_utc": "2026-07-08T00:00:00Z",
  "started_at_utc": "2026-07-08T00:00:00Z",
  "ended_at_utc": null,
  "parent_loop": null,
  "goal_contract_hash": "sha256:...",
  "start_git_commit": "...",
  "start_git_dirty": true,
  "run_scale": "smoke|pilot|full|analysis|literature|theory|blocked",
  "full_run_required": true,
  "target_condition": "metric or condition",
  "hypothesis": "one testable change",
  "subagents_required": ["reference-explorer", "critic-reviewer"],
  "subagents_used": [],
  "resource_resolution_status": "pending|resolved|blocked|not_applicable",
  "verification_status": "pending|pass|fail|blocked",
  "verdict": "pending|accept|reject|continue|blocked",
  "end_git_commit": null,
  "commit_status": "pending|committed|blocked|not_requested",
  "artifact_hashes": {},
  "result_outputs": [],
  "snapshot_outputs": []
}
```

## Metrics Format

`metrics.json` should contain direct metrics and guardrails:

Accepting a loop records verified local progress; it does not declare the whole
goal complete. At least one direct metric must pass, every recorded guardrail must
pass, and every guardrail named in the frozen contract's `guardrail_metrics` must
have a result with the exact same `name`. Unfinished or failed final direct
objectives may remain while a bounded improvement is accepted. A passing guardrail
alone is insufficient. A later passing row does not erase an earlier failed
guardrail in the same loop; retain the failed loop and validate the repaired
candidate in a new loop. Full goal completion still requires checking every goal
condition. Keep contract guardrails as a flat list of strings (the initializer's
format); unsupported nested declarations fail validation rather than being ignored.

```json
{
  "schema_version": "autoresearch-loop-v1",
  "run_scale": "full",
  "full_run_required": true,
  "direct_metrics": [
    {
      "name": "direct metric",
      "direction": "maximize|minimize|target|pass_fail|equivalence|non_inferiority",
      "unit": "unit or none",
      "baseline": null,
      "target": null,
      "observed": null,
      "denominator": null,
      "uncertainty": null,
      "data_source": "path, dataset manifest, protocol, or citation",
      "command": "command or method to recompute",
      "passed": false,
      "notes": ""
    }
  ],
  "guardrail_metrics": [],
  "data_inputs": [],
  "result_outputs": [],
  "snapshot_outputs": []
}
```

## Data And Results Separation

Do not duplicate large data into loop folders. A trace should point to data through `data_refs/`, `metrics.json`, and `evidence_ledger.csv`.

Good trace snapshots are small and explanatory: expected-vs-output images, plots, compact tables, rendered equations, or failure examples. The snapshot should be small enough for later agents and humans to inspect quickly.

## Branches

A branch record should name parent loop, source idea, hypothesis, metric, minimum test, rejection gate, and rejoin condition. Branches are for ideas that may matter later but should not pollute the current accepted path.
