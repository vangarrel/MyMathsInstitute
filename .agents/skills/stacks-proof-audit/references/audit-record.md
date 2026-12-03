# Claim ledger and report

## Human-readable report

Lead with the verdict and material findings, followed by a table:

| Claim | Assertion / manuscript location | Stacks tag / clause | Formal declaration / tier | Hypothesis discharge | Semantic assessment | Execution evidence | Remaining obligation |
|---|---|---|---|---|---|---|---|
| C01 | Exact assertion | Retrieved identifier | Resolved name or unavailable | Prior claims / assumptions | Supported, mismatch, unresolved | Not run / inspected / checked / conditional / blocked | Explicit obligation or none |

Explain counterexamples, repairs, and limitations in separate paragraphs. State the scope of accepted formal arguments. Avoid percentages or global verified labels when material transitions remain unchecked.

## Structured record

For repeatable audits, use this shape. Values below are placeholders, not evidence:

```json
{
  "claim_id": "C01",
  "claim_revision": null,
  "manuscript": {
    "source": null,
    "version_or_sha256": null,
    "location": null,
    "original_assertion": null,
    "available_hypotheses": [],
    "depends_on": []
  },
  "target": {
    "mathematical_statement": null,
    "formal_statement": null,
    "formal_declaration": null,
    "parameter_substitution": {},
    "semantic_review": "not_inspected",
    "semantic_reviewer": null,
    "semantic_differences": []
  },
  "references": [{
    "stacks_tag": null,
    "clause": null,
    "canonical_url": null,
    "stacks_source_revision": null,
    "retrieved_at": null,
    "formal_repository": null,
    "formal_revision": null,
    "formal_module": null,
    "formal_declaration": null,
    "review_tier": null,
    "upstream_status": null,
    "coverage_interpretation": null
  }],
  "hypothesis_discharge": [{
    "required_hypothesis": null,
    "instantiated_as": null,
    "supplied_by": null,
    "assessment": "unresolved"
  }],
  "execution": {
    "status": "not_run",
    "toolchain": null,
    "dependency_revisions": {},
    "manifest_sha256": null,
    "audit_source_sha256": null,
    "commands": [],
    "exit_codes": [],
    "logs": [],
    "printed_theorem_type": null,
    "axioms": null,
    "axiom_policy": ["propext", "Classical.choice", "Quot.sound"],
    "axiom_policy_passed": null,
    "imported_artifact_provenance": null,
    "proof_term_recheck": "not_run"
  },
  "mathematical_assessment": "unresolved",
  "remaining_obligations": [],
  "proposed_repair": null
}
```

Keep null distinct from an empty list: unknown axioms do not mean no axioms. Execution and mathematical assessment are independent. A mathematical counterexample is useful without Lean, and a conditional build does not repair a gap.

## Evidence labels

- **Reference located:** a relevant source statement was retrieved.
- **Application audited mathematically:** source correspondence and hypotheses reviewed; no compilation implied.
- **Formal declaration inspected:** source/type inspected without checking the manuscript application.
- **Formal application checked:** actual wrapper checked, transitive axiom report accepted, hypothesis discharge recorded; semantic review separately identified.
- **Conditional formal check:** compiled implication with additional unresolved manuscript obligations.
- **Mismatch or missing hypothesis:** the cited theorem does not presently justify the step.
- **Counterexample established:** explain which hypotheses hold and which conclusion fails; identify mathematical/formal evidence.
- **Unsupported or blocked:** insufficient source, infrastructure, or completed proof; this does not establish falsity.

## Whole arguments

Before claiming a whole argument checked, account for every material inference and bridge in a connected formal development. A proof with different intermediate steps establishes the formal conclusion but may leave the original argument unaudited. State that distinction.
