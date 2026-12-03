# Statement Contract and Conjecture Triage

## Statement as a first-class object

Every mathematical claim that may guide work receives a stable statement ID. A statement is not an informal goal. It must have exact quantifiers, hypotheses, conclusion, ambient objects, and an acceptance test.

## Required fields

A statement registry entry should record:

```json
{
  "statement_id": "S0001",
  "title": "...",
  "type": "target|intermediate|equivalence|reduction|adjacent|obstruction|counterexample|classification",
  "exact_statement_tex": "...",
  "assumptions": ["..."],
  "ambient_category": "...",
  "family_ids": ["F0001"],
  "relation_to_target": "target|strictly_weaker|equivalent|stronger|orthogonal_but_informative",
  "progress_link": "...",
  "dependency_ids": [],
  "acceptance_test": "...",
  "disproof_tests": ["..."],
  "source_refs": [],
  "status": "candidate",
  "proof_artifacts": [],
  "critic_artifacts": [],
  "canonical_hash": null,
  "created_round": 1,
  "history": []
}
```

## Material revisions create new IDs

Create a new statement ID when changing:

- a quantifier;
- a hypothesis that changes the class of objects;
- the conclusion's strength;
- the ambient category or coefficient system;
- a uniform claim to a generic or asymptotic claim;
- existence to uniqueness, effectivity, or canonicity;
- an equality to an inequality or approximation.

A correction of spelling, notation, or an explicitly equivalent formulation may retain the ID, but record the edit in history.

## Triage matrix

Independent evaluators must score or explain:

1. **Well-formedness:** Are all objects, domains, and quantifiers defined?
2. **Consistency:** Can the hypotheses hold simultaneously?
3. **Target relevance:** What exact dependency edge does this statement create?
4. **Strength:** Is it weaker, equivalent, stronger, or orthogonal to the target?
5. **Circularity:** Does proving it require the original conjecture or an equivalent theorem?
6. **Truth evidence:** Which examples, source theorems, heuristics, or structural analogies support it?
7. **Disproof pressure:** Which smallest, extremal, singular, degenerate, or boundary cases were tested?
8. **Tractability:** What concrete first lemma or computation is available?
9. **Literature position:** Is it known, contradicted, or a direct consequence of a source theorem?
10. **Value if false:** Would a counterexample itself clarify the target or block an approach?

## Selection states

- `candidate`: discovered but not independently evaluated.
- `plausible`: passes initial tests but lacks proof.
- `selected_for_proof`: has a progress link and concrete proof/disproof plan.
- `proof_in_progress`: canonical proof not yet frozen.
- `verified`: strict proof and critique gates passed.
- `conditional`: proof is valid under explicit added conditions included in the theorem.
- `refuted`: exact counterexample or contradiction.
- `blocked`: a precise missing dependency prevents proof.
- `superseded`: a new statement ID replaces the material formulation.
- `retired`: no longer useful, with reason retained.

## Progress test

A statement counts as mathematical progress only if one of the following is documented:

- it proves the target;
- it discharges a proper dependency in a noncircular proof chain;
- it supplies a new mechanism that strictly lowers the remaining proof burden;
- it gives a rigorous obstruction or counterexample that eliminates a family;
- it characterizes a meaningful special case with a clear extension path;
- it establishes a sharp necessary or sufficient condition;
- it proves an adjacent theorem that reveals structure directly relevant to the target.

A restatement, equivalent conjecture, or unsupported heuristic is not promoted progress.

## Counterexample protocol

A counterexample claim must specify:

- the exact candidate statement refuted;
- the object and all parameter values;
- verification that every hypothesis holds;
- exact calculation showing the conclusion fails;
- reproducible code or certificate when computation is used;
- independent checking by a different agent.

Once verified, a counterexample or no-go theorem may be promoted as its own standalone proof capsule.
