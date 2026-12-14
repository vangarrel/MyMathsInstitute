# Formalization and Computation Protocol

## Purpose

For a TeX research note or article plan formal tasks for the whole argument after Section 0, including the final assembly. Bounded checks can establish individual ingredients. Report exactly which mathematical and formal dependencies remain, including any geometric identification.

State all input conjectures in Section 0 or state that none are used. Keep verified imports separate, with edition, section, precise result and hypothesis checks. Generate and build Lean declarations for each subsequent argument in dependency order. Use explicit hypotheses for conjectures, checked declarations for literature and a proof of each application. Track any literature parameter missing a Lean proof as a relative check. Map TeX labels to full types and transitive axioms. Rerun affected proofs on changes. Keep open mathematical gaps and unformalised deductions visible. The `formalize-lean-proof` skill has a worked example when installed.

## Task contract

Every task must specify:

- statement and claim IDs;
- exact assumptions and parameter domain;
- desired exact or numerical output;
- allowed tools;
- separate output directory;
- stopping condition;
- independent verification method;
- precise logical scope of the result.

## Directory contract

```text
formal/task-XX/
  task.md
  Main.lean or certificate files
  command.log
  claim_map.json
  report.tex

compute/task-XX/
  task.md
  inputs/
  code/
  raw/
  result.json
  report.tex
```

## Lean and formal checks

Formalize only bounded statements that can be represented faithfully within the round budget. Require:

- executable source;
- successful compilation log;
- no `sorry`, `admit`, or axiom encoding the result;
- exact natural-language statement and assumptions in `claim_map.json`;
- coverage classified as `exact`, `stronger`, `weaker`, `partial`, or `mismatch`;
- preservation and explanation of failed attempts.

Compilation proves only the encoded theorem. It does not verify that the encoding matches the manuscript unless the claim map is audited.

### Required formal-evidence binding

When canonical metadata sets `formal_required: true`, its `formal_summary_path`
must point to a JSON summary inside the problem workspace. Paths in the summary
resolve relative to that workspace; missing files, path escapes (including
symlinks), and SHA-256 mismatches fail the round gate. Use this schema:

```json
{
  "statement_id": "S0001",
  "canonical_proof_hash": "<current proof.tex SHA-256>",
  "formal_author": "<formalization author ID>",
  "passed": true,
  "coverage": "exact",
  "artifacts": [
    {"kind": "formal_source", "path": "formal/task-01/Main.lean", "sha256": "<SHA-256>"},
    {"kind": "claim_map", "path": "formal/task-01/claim_map.json", "sha256": "<SHA-256>"},
    {"kind": "compiler_log", "path": "formal/task-01/command.log", "sha256": "<SHA-256>"},
    {"kind": "formal_report", "path": "formal/task-01/report.tex", "sha256": "<SHA-256>"},
    {"kind": "alignment_review", "path": "formal/task-01/alignment_review.json", "sha256": "<SHA-256>"},
    {"kind": "environment_manifest", "path": "formal/task-01/environment.json", "sha256": "<SHA-256>"}
  ]
}
```

Supply exactly one artifact of each required kind; hashes are lowercase
64-character hexadecimal SHA-256 digests. The environment manifest records tool
versions, dependency revisions and hashes, and the command needed for a fresh
replay. `formal_source` identifies the source containing the mapped declaration.
List additional source files as additional artifacts with distinct kind names,
such as `formal_dependency_01`, so their bytes are hashed by the gate too. The
independent reviewer must inspect the complete dependency set and ensure it is
complete; artifact hashing alone cannot establish completeness.

The separately authored alignment review is JSON:

```json
{
  "reviewer": "<independent reviewer ID>",
  "statement_id": "S0001",
  "canonical_proof_hash": "<same current proof SHA-256>",
  "formal_source_sha256": "<exact formal_source artifact SHA-256>",
  "claim_map_sha256": "<exact claim_map artifact SHA-256>",
  "verdict": "accept",
  "coverage": "exact"
}
```

The reviewer must differ from both the formal author and canonical proof author.
Summary and review coverage must agree: `exact`, or `stronger` with a nonempty
`stronger_implication` argument in the review explaining how the formal statement
implies the natural claim without stronger assumptions. Weaker, partial, failed,
or mismatched formalizations cannot satisfy a required formal verification gate.

These deterministic checks establish artifact identity and the presence of a
bound independent attestation. They do not establish that a log is truthful, that
the dependency set is complete, or that a claim map is mathematically correct.
Fresh replay against the recorded environment, dependency/axiom inspection, and
an independent semantic audit of declarations, assumptions, quantifiers, and the
claimed implication remain mandatory before acceptance. Preserve failed attempts
and invalidate the binding after any covered artifact changes.

## Exact computational certificates

Suitable certificates include:

- exact polynomial or rational identity with denominator and branch conditions checked;
- Gröbner basis or elimination certificate;
- exact matrix rank or determinant;
- exhaustive finite enumeration over a proved complete domain;
- exact integer arithmetic or recurrence verification;
- independently reproduced symbolic output;
- finite-state or SAT/SMT certificate with scope mapping.

## Numerical experiments

Numerics may:

- suggest conjectures;
- locate counterexamples;
- test scaling or constants;
- compare candidate mechanisms;
- identify likely extremizers.

They normally do not prove:

- equality for all parameters;
- nonexistence on an unbounded domain;
- convergence without error bounds;
- geometric or categorical compatibility;
- theorem hypotheses outside tested cases.

Record precision, error control, sample domain, denominator, random seed, and failure cases.

## Wolfram

Use the optional Wolfram MCP for bounded exact or knowledge-based tasks when available. Store a faithful query, assumptions, result, and independent check. Never store credentials and never invent tool output.

A recommended optional configuration is:

```toml
[mcp_servers.wolfram]
url = "https://services.wolfram.com/api/mcp"
bearer_token_env_var = "WOLFRAM_MCP_SERVICE_API_KEY"
required = false
tool_timeout_sec = 180
```

## Verification hierarchy

Prefer:

1. formal proof of the exact claim;
2. exact certificate with independently verified scope;
3. two independent exact implementations;
4. one exact implementation plus hand checks;
5. rigorous numerical bounds;
6. exploratory numerics.

Only levels whose logical scope covers the manuscript claim may support `verified` status.
