# Integration with research, review, formalisation, and wikis

Use a single claim identity and one owning workflow. This skill checks a Stacks-supported inference; it does not take over the whole research project or make every algebraic-geometry task a formalisation project.

## Routing and handoff

- **Discovery:** `discover-prove-math` supplies the exact lemma, available hypotheses, and its role in the target proof. Return the source application, missing premises, or counterexample to that same dependency record. A verified supporting lemma does not close the research target.
- **Manuscript review:** `evidence-backed-paper-review` retains the manuscript snapshot and findings. Use this skill for relevant Stacks statements and formal correspondences. For comments-only work, return findings without modifying the manuscript.
- **Formalisation:** `formalize-lean-proof` constructs or repairs the actual wrapper using the project's real definitions and pinned imports. This skill owns the comparison with the original Stacks statement and manuscript application. Use the shared mechanical helper or equivalent recorded type/axiom checks; neither workflow may replace geometric objects by arbitrary predicates and call that geometric coverage.
- **Writing:** `write-rising-sea-mathematics` integrates the justified statement, exact source, and visible remaining assumptions. It must not upgrade a conditional application while improving prose.
- **Wiki:** `maths-paper-wiki` links the audit record beside the relevant result or proof step and in `review.md`. Retain the source's statement and explain any unchecked application separately. A tag, a diagram, or a source-checked page is not a formal verification badge.

Load only the relevant specialist resources. A short reference question needs no ledger export or Lean project. Existing `proof-council` or `discovery-proofs` programmes retain their native acceptance gates and frozen records; a Stacks audit report is supporting evidence, not a substitute for their claim-map, mechanical, alignment, or integration checks.

## Evidence to pass back

Reuse the fields in [audit-record.md](audit-record.md): claim ID/revision and manuscript hash/location; exact Stacks tag and clause; formal revision, declaration and definitions; review tier; parameter substitution; hypothesis discharge; mathematical finding; execution status; and open obligations. Link the source and report bytes actually reviewed.

When exporting to a native formal gate, bind the wrapper's source/type/axiom report and semantic review to the same current proof and claim-map hashes. A metadata field such as `uses_sorry: false`, an upstream build claim, or a clean axiom list for a conditional theorem cannot discharge a manuscript premise. Keep unknown axiom evidence null rather than an empty list.

The destination must distinguish these outcomes:

| Observed work | What may be recorded |
| --- | --- |
| A tag or declaration was located | Reference located; application still unchecked |
| Source, definitions, and every needed hypothesis were compared | Application audited mathematically; no execution implied |
| The actual wrapper compiled and its type/axioms were inspected | Executed evidence for that wrapper, with semantic review separately stated |
| An extra premise remains | Conditional formal check or unresolved application |
| Compiler/dependency pin is unavailable or mismatched | Execution not run/blocked; retain useful source findings |

For a whole-paper claim, every material inference and bridge still needs coverage. Do not count checked citations as a percentage of the proof or transfer an old review to revised statements.
