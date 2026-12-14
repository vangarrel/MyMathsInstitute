# Staged Discovery and Cross-Pollination Protocol

Discovery has three distinguishable stages.

## 1. Free exploration

Teams independently produce examples, coordinates, possible invariants, source mechanisms, constructions, computations, and failure modes. Speculation is allowed only when labeled. Preserve a blind track that sees definitions and the agreed baseline but not the favored route, and a source-informed track that can exploit the full literature corpus.

Required artifact: `01-discovery/01-free-exploration/free_exploration.md` plus unique team directories.

## 2. Mechanism extraction

The chair compares free work to identify the actual mathematical mechanism, not a consensus slogan. Write `02-mechanism-extraction/mechanism_dossier.json` with:

- `primary_family_id`;
- `extracted_mechanism`;
- `variant_findings` for every internal variant;
- `failed_ideas` and the evidence against them;
- `objects_for_transfer` with explicit types;
- assumptions, invariants, and smallest falsification tests.

Failed ideas are information. Preserve them so later rounds do not rediscover the same dead end.

## 3. Statement crystallization

Convert the mechanism into exact statements, disproof tests, dependencies, and target links. Materially different formulations receive different statement IDs. Required artifacts are `03-statement-crystallization/candidate_statements.json` and `discovery_report.tex`.

## Object-based cross-pollination

Use [radical honesty](agent-roster.md#radical-honesty-between-agents) once independent reports are recorded. Ask the receiving agent to challenge the weakest assumption of a proposed transfer. The sender replies with evidence or a correction. Retest it and link both messages and any unresolved objection to the packet.

Cross-pollination transfers mathematical objects rather than route rankings or social confidence. Valid packet types include lemmas, definitions, examples, counterexamples, computations, obstructions, proof ideas, source theorems, and normal forms.

Create and evaluate a packet with:

```bash
python <skill-dir>/scripts/cross_pollination.py create \
  --problem-dir <problem-dir> --source-round 1 --source-team team-A --source-agent agent-A \
  --target-round 1 --target-team team-B --object-type lemma --artifact <path> \
  --assumptions "<exact assumptions>" --evidence-status proved \
  --claimed-change "<what it changes>" --falsification-test "<smallest test>"

python <skill-dir>/scripts/cross_pollination.py evaluate \
  --problem-dir <problem-dir> --packet-id CP0001 --reviewer agent-B \
  --verdict accept --test-performed "<independent test>" --reason "<mathematical reason>"
```

The recipient must independently test the immutable artifact. An accepted packet may influence another team only after its assumptions and evidence status are visible. A rejected or inconclusive packet remains in the registry.

The phase workflow is exactly:

```text
literature <-> discovery <-> conjecture -> proof <-> critique -> synthesis
```

Backward arrows mean evidence can reopen the adjacent phase. They do not permit proof to bypass conjecture triage, or synthesis to bypass critique.
