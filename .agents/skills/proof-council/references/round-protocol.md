# Round Protocol

## Contents

1. Round briefing
2. Author independence
3. Author cross-pollination
4. Author consensus
5. Critic independence
6. Critic cross-pollination
7. Critic consensus
8. Fresh review
9. Next-round handoff

## 1. Round briefing

Create `input/briefing.md` with:

- exact problem statement;
- authoritative definitions and notation;
- user constraints and requested output;
- previous canonical answer and critic verdict;
- new user answers;
- known computations and formalization status;
- open acceptance tests;
- tools available in the current environment.

The briefing must separate facts supplied by the user, established results, working assumptions, and conjectural ideas.

## 2. Author independence

### Default team routes

Possible independent routes include:

- **Team A — structural route:** conceptual proof, invariant, universal property, geometric or categorical explanation.
- **Team B — constructive/adversarial route:** explicit construction, examples, induction, counterexample search, boundary analysis.
- **Team C — computational/formal route:** algebraic manipulation, enumeration, asymptotic or numerical experiment, formalization-friendly decomposition.

Adapt the routes to the subject. Do not create cosmetic differences between teams.

### Intra-team protocol

A team may be one worker or several with distinct bounded tasks. Every member writes a unique file under `members/`. A serialized chair integrates its team when needed; no fixed expert or jester headcount is required. Preserve separation from other teams until cross-pollination.

This creates two independence boundaries:

1. member outputs are not merged through simultaneous shared-file edits;
2. no team sees another team's work until the cross-pollination phase.

### Team output contract

`proposal.tex` must contain:

1. Restatement and assumptions.
2. Strategy overview.
3. Definitions and intermediate lemmas.
4. Proof or partial proof with dependencies explicit.
5. Stress tests and edge cases.
6. Status: complete, conditional, partial, or refuted.

`claim_ledger.json` entries should use:

```json
{
  "id": "A-L3",
  "statement": "Precise natural-language statement",
  "assumptions": ["..."],
  "support_type": "proof|citation|lean|exact-computation|experiment|conjecture",
  "support_paths": ["proposal.tex#lemma-3"],
  "dependencies": ["A-L1"],
  "counterexample_attempts": ["smallest boundary case checked"],
  "acceptance_test": "Exact condition under which the claim becomes verified",
  "checked_by": [],
  "proof_snapshot_sha256": "...",
  "source_hashes": {"source.tex": "..."},
  "status": "verified|plausible|conditional|unresolved|refuted"
}
```

`team_summary.md` should be short enough for all cross-pollinators to read without importing the entire research trace into the parent thread.

### Jester contract

An optional assumption-challenging worker can test relevant possibilities such as:

- reverse the direction of the proposed implication;
- negate or remove one hypothesis;
- search for the smallest or strangest example;
- reinterpret the problem in an adjacent field;
- propose an invariant no other agent mentioned;
- identify a hidden symmetry or duality;
- construct an analogy that suggests a new lemma;
- deliberately attack the most socially accepted step;
- search for a counterexample to a stronger intermediate claim;
- ask what an expert would consider “obviously the wrong framing.”

Label every item as `speculative`, `testable`, `refuted`, or `verified-by-other-agent`.

## 3. Author cross-pollination

Each team ambassador produces a matrix:

| External idea | Import? | Evidence | Required modification | Risk |
|---|---|---|---|---|

It must also identify incompatible assumptions. For example, one route may silently assume compactness while another works in a noncompact setting. Such conflicts must be explicit before synthesis.

Cross-pollination ends with a proposed synthesis and a list of unresolved conflicts, not a rewritten final proof.

## 4. Author consensus

The chair constructs a claim dependency graph. Process claims from foundational assumptions upward.

For every claim intended for `answer.tex`, record:

- canonical statement;
- source team;
- checking agent;
- dependencies;
- status of objections;
- whether a citation or Lean artifact is required;
- exact location in `answer.tex`.

The verifier should review the proposed canonical proof before the chair finalizes it. The consensus jester then attacks only the synthesis and writes to `dissent.tex`; it does not edit `answer.tex`.

The final `answer.tex` must be self-contained relative to the user's accepted background. It may cite standard results, but must state them precisely enough to verify applicability.

## 5. Critic independence

Give each critic the same canonical snapshot but a different remit. Critics should not see each other's current-round reviews.

Use one continuity team to check the previous round's required repairs and at least one fresh team that is not shown prior critic discussion. This preserves longitudinal accountability without allowing all reviewers to inherit the same framing. The terminal fresh critic remains a separate stronger isolation boundary.

Within each expertise-routed team, member critics write unique reports under `members/`. A `pc_critic_team_chair` then reads only that team's evidence and writes the team report, structured findings, and short summary. Team chairs remain isolated from other teams until critic cross-pollination. Lean critics use separate task directories and can be assigned as evidence to one team without sharing mutable files.

Every finding must contain:

```text
ID:
Canonical SHA-256:
Authoritative source hashes:
Disposition: fatal | repairable | expository
Severity: fatal | major | moderate | minor
Location:
Claim under review:
Dependencies:
Problem:
Why it matters:
Minimal counterexample or failed inference, if available:
Independent falsification attempt:
Repair requirement:
Acceptance test:
Evidence or command output:
```

A critic should actively attempt to falsify the proof, not merely request more exposition.

### Recommended critic remits

- domain theorem applicability;
- foundations, quantifiers, and hidden assumptions;
- examples, degenerate cases, and counterexamples;
- computations, constants, signs, and indices;
- citations and attribution;
- formalization suitability and Lean checks;
- exposition only after mathematical correctness.

## 6. Critic cross-pollination

Cross-pollinators must:

- deduplicate equivalent findings;
- challenge false positives;
- test whether proposed repairs actually close the gap;
- identify interactions between findings;
- upgrade severity when two local issues combine into a fatal circularity;
- retain minority findings that have concrete evidence.

A valid counterexample or failed Lean theorem overrides social consensus.

## 7. Critic consensus

The critic chair writes a verdict that is executable by the next author round. Avoid vague instructions such as “add more detail.” Prefer:

```text
Repair C-07 by proving Lemma X under hypotheses H1–H3 without invoking Proposition Y,
because Proposition Y already depends on X. Acceptance test: a dependency graph contains no
path from X back to X and the proof handles the n=0 boundary case explicitly.
```

`verdict.json` should include:

```json
{
  "schema_version": 1,
  "canonical_sha256": "...",
  "source_hashes": {},
  "consensus": "accept|revise|reject|awaiting_user",
  "fresh_critic": "not_run|accept|revise|reject",
  "fatal_issues": [],
  "major_issues": [],
  "required_repairs": [],
  "lean": {
    "attempted": false,
    "required_for_acceptance": false,
    "verified_claim_ids": [],
    "failed_claim_ids": []
  },
  "council_questions_pending": false,
  "answer_ready": false
}
```

Set `answer_ready` true only when consensus is `accept`, no fatal or major issue remains, and no user question blocking that acceptance is pending.

## 8. Fresh review

The fresh critic receives no consensus rationale. Its report must answer:

1. What exact theorem, hypotheses, and dependency graph are being audited?
2. Which steps invoke unstated assumptions, alter quantifiers, or exceed a
   cited result's scope?
3. Which findings are fatal, repairable, or expository?
4. Can any critical intermediate or final claim be disproved by a small,
   boundary, or structurally different example?
5. Does the conclusion hold under weaker or stronger hypotheses, and what is
   the sharpest supported version?
6. Only after those checks, does a proposed correction close the dependency
   gap without circularity?
7. Do citations, computations, and formalizations support the exact same
   claim, and are verified, plausible, conditional, unresolved, and refuted
   claims clearly distinguished?

A fresh rejection becomes a first-class critic finding in the next round.

## 9. Next-round handoff

Write `next_round_briefing.md` containing only:

- best current route;
- verified advances;
- fatal and major unresolved issues;
- exact acceptance tests;
- user answers received;
- compute and Lean artifacts worth reusing;
- approaches not to repeat and why.

Do not paste all prior agent dialogue. Reference files by path.
