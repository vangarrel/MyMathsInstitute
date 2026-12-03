# Round Selection and Milestone Protocol

## Unit of a round

One round tests one primary mathematical mechanism, represented by one `approach_registry.json` family. A round may run several internal variants of that mechanism, but a second primary mechanism belongs in a separate concurrent round. Diversity is global across active rounds; independence and role diversity are local within each round.

## Proposal gate

No round starts from an informal root instruction. Create a proposal JSON from `assets/templates/round_proposal.json`, then run:

```bash
python <skill-dir>/scripts/round_proposal.py new --problem-dir <problem-dir> --proposal-file <proposal.json>
python <skill-dir>/scripts/round_proposal.py endorse --problem-dir <problem-dir> --proposal-id RP0001 --kind relevance --verdict endorse --agent <agent-A> --reason "<exact target link>"
python <skill-dir>/scripts/round_proposal.py endorse --problem-dir <problem-dir> --proposal-id RP0001 --kind novelty --verdict endorse --agent <agent-B> --reason "<difference from active rounds>"
python <skill-dir>/scripts/round_proposal.py select --problem-dir <problem-dir> --proposal-id RP0001 --selected-by <root> --reason "<portfolio decision>"
python <skill-dir>/scripts/start_round.py --problem-dir <problem-dir> --proposal-id RP0001
```

The gate checks:

- one allocatable primary family;
- at least two precise internal variants;
- an explicit goal version and hash;
- a target-progress link, first tests, falsification tests, kill criteria, and expected artifacts;
- mathematical milestones and the value of a rigorous negative result;
- blind and source-informed literature tracks with a release checkpoint;
- typed cross-pollination objects;
- comparison with every active round;
- distinct positive relevance and novelty reviewers independent of the proposed orchestrator.

A selected proposal becomes stale when the goal changes before launch. An active round prevents a new round from selecting the same primary family: add the new variant to the existing round or propose a genuinely different mechanism.

## Choosing new rounds

The root builds proposals from the current dependency frontier, failed falsification tests, exact blockers, new literature mechanisms, newly verified statements, and underrepresented approach families. Rank proposals by:

1. directness of the link to the current goal and immutable original problem;
2. mathematical distinctness from active rounds;
3. falsifiability and expected information gain;
4. a credible path to an exact theorem, counterexample, obstruction, or blocker;
5. complementarity with the current portfolio;
6. cost relative to the expected artifact.

Do not launch a round merely to keep agents occupied. A proposal must name what new mathematical information will exist whether the mechanism succeeds or fails.

## Event-triggered scheduling

Elapsed time is not the primary progress measure. A proposal declares mathematical milestones and kill criteria. At a mathematical event—an example class exhausted, a key estimate obtained, an obstruction isolated, a source theorem audited, or a conjecture stabilized—write a checkpoint review and run:

```bash
python <skill-dir>/scripts/review_round.py --round-dir <round-dir> --review-file <review.json>
```

The review assesses declared milestones, evaluates kill criteria, and chooses `continue`, `expand`, or `close` with resource action `maintain`, `increase`, `decrease`, or `terminate`. Continuing reviews name the next mathematical event, not merely a date. Two reviewers, including the round orchestrator, are required.

Only a registered `close` review permits `close_round.py`. A successful round must also have a registered non-termination milestone review before strict validation. Every closure freezes a durable handoff and makes verified checkpoint review and acknowledgement the next root transition. Thus the root gives more resources to demonstrated mathematical progress and closes irrelevant or looping rounds after the promised grace opportunity.
