# Artifact Contract

## Directory layout

```text
proofcouncil/problems/<problem-id>/
├── problem.md or problem.tex
├── state.json
├── context/
│   ├── user_context.md
│   ├── sources/
│   └── user_answers/
├── rounds/
│   ├── round-001/
│   │   ├── input/
│   │   │   ├── briefing.md
│   │   │   ├── problem_snapshot.*
│   │   │   └── previous/
│   │   ├── author/
│   │   │   ├── independent/team-01/members/
│   │   │   ├── independent/team-02/members/
│   │   │   ├── independent/team-03/members/
│   │   │   ├── cross-pollination/
│   │   │   └── consensus/
│   │   ├── critic/
│   │   │   ├── expertise.json
│   │   │   ├── independent/team-01/members/
│   │   │   ├── independent/team-02/members/
│   │   │   ├── lean/
│   │   │   ├── cross-pollination/
│   │   │   ├── consensus/
│   │   │   ├── critic_report.tex
│   │   │   ├── required_repairs.tex
│   │   │   └── verdict.json
│   │   ├── council/
│   │   │   ├── independent/
│   │   │   ├── cross-pollination/
│   │   │   ├── consensus/
│   │   │   ├── chat_questions.md
│   │   │   └── user_questions.tex
│   │   ├── compute/
│   │   │   ├── tasks/
│   │   │   ├── wolfram/
│   │   │   ├── code/
│   │   │   └── compute_report.tex
│   │   ├── gate/
│   │   │   ├── build/
│   │   │   ├── latex.log
│   │   │   ├── lean.log
│   │   │   └── gate.json
│   │   ├── answer.tex
│   │   ├── research_notes.tex
│   │   ├── references.bib
│   │   └── round_manifest.json
│   └── round-002/
├── best/
│   ├── answer.tex
│   ├── research_notes.tex
│   ├── references.bib
│   ├── critic_report.tex
│   └── provenance.json
└── final/
    ├── answer.tex
    ├── research_notes.tex
    ├── references.bib
    ├── critic_report.tex
    └── provenance.json
```

## Canonical versus supporting artifacts

Canonical round files are:

- `answer.tex`;
- `research_notes.tex`;
- `references.bib`;
- `critic/critic_report.tex`;
- `critic/verdict.json`;
- `round_manifest.json`;
- `gate/gate.json` after validation.

All other files are supporting evidence. A canonical file must never depend on an unrecorded chat-only claim.

Every artifact that evaluates a proof must record the SHA-256 hash of the proof
snapshot and authoritative sources it inspected.  A review whose hash differs
from the current canonical hash is historical evidence, not current
acceptance.  If the project also maintains a user-facing manuscript outside
the round directory, record its hash and its equality or audited relationship
to `answer.tex`.

## `state.json`

Recommended schema:

```json
{
  "schema_version": 1,
  "problem_id": "example-problem",
  "title": "Example Problem",
  "status": "initialized|active|awaiting_user|accepted|best_known|closed",
  "current_round": 0,
  "accepted_round": null,
  "best_round": null,
  "profile": "standard",
  "max_rounds": 5,
  "created_at": "ISO-8601",
  "updated_at": "ISO-8601"
}
```

## `round_manifest.json`

Recommended schema:

```json
{
  "schema_version": 1,
  "round": 1,
  "status": "created",
  "created_at": "ISO-8601",
  "updated_at": "ISO-8601",
  "previous_round": null,
  "phases": {
    "briefing": "pending",
    "author_independent": "pending",
    "author_cross_pollination": "pending",
    "author_consensus": "pending",
    "critic_independent": "pending",
    "council": "not_requested",
    "compute": "not_requested",
    "critic_cross_pollination": "pending",
    "critic_consensus": "pending",
    "fresh_critic": "pending",
    "gate": "pending"
  },
  "agent_tasks": [],
  "canonical_hashes": {},
  "notes": []
}
```

Update statuses using `pending`, `running`, `complete`, `failed`, `not_requested`, or `blocked`.

## `critic/expertise.json`

```json
{
  "schema_version": 1,
  "domains": [
    {
      "name": "algebraic geometry",
      "priority": 1,
      "reason": "The proof uses finite morphisms and ramification divisors."
    }
  ],
  "author_teams": [
    {
      "id": "team-01",
      "route": "structural",
      "specialties": ["algebraic geometry", "commutative algebra"]
    }
  ],
  "critic_teams": [
    {
      "id": "team-01",
      "review_mode": "continuity|fresh",
      "specialties": ["finite morphisms", "canonical modules"],
      "failure_modes": ["hidden normality assumption"]
    }
  ],
  "lean_candidates": [
    {
      "claim_id": "C12",
      "reason": "Finite algebraic identity with existing library support",
      "priority": 2
    }
  ],
  "compute_tasks": [],
  "possible_user_questions": []
}
```

## `gate/gate.json`

The validator writes:

```json
{
  "schema_version": 1,
  "passed": false,
  "round_dir": "...",
  "checks": {
    "required_files": {"passed": true, "missing": []},
    "verdict": {"passed": false, "consensus": "revise", "fresh_critic": "not_run"},
    "latex": {"passed": true, "tool": "latexmk", "pages": 7},
    "placeholders": {"passed": true, "matches": []},
    "lean": {"passed": true, "required": false, "attempted": false},
    "page_limit": {"passed": true, "limit": 12, "pages": 7}
  },
  "generated_at": "ISO-8601"
}
```

## Immutability and provenance

Link each source to the precise claim and proof step it supports. Prefer the checked journal text and corrections. A versioned arXiv paper, textbook edition or Stacks Project tag with date also works. Cite the section, labelled result or equation, exact clause and any substitution or convention change. Check the hypotheses locally. Record unchecked sources as such. Retain the origins and revisions of data, scripts, examples and ideas too. Keep a linked wiki entry for each recurring paper. On a new use, correction or version change revisit the passage, preserve prior locators, update the wiki, and recheck dependent arguments.

After a round is complete:

- do not modify independent team files;
- do not alter critic reports to match a later proof;
- fix an error by opening a new round;
- permit only final manifest hashes and gate outputs to be added;
- use SHA-256 hashes in promotion provenance;
- copy, do not move, the strongest available round into `best/`;
- copy a strictly accepted round into `final/` as the immutable user-facing snapshot;
- never place a merely best-known or gate-failing round in `final/`.
- never carry critic or fresh-review acceptance across a mathematical edit;
  freeze the accepted hash or open a new audited snapshot.

## Naming conventions

- Problem IDs: lowercase letters, digits, hyphens.
- Rounds: zero-padded `round-001`, `round-002`, and so on.
- Teams: `team-01`, `team-02`, and so on.
- Claim IDs: stable across rounds when the mathematical claim is unchanged; add a version suffix when its statement changes materially.
- Critic findings: `C-001`, `C-002`, and so on.
- Lean claims: use the natural-language claim ID in theorem names or comments where feasible.
