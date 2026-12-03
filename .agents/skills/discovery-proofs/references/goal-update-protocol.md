# Goal Update Protocol

The immutable original problem and the mutable exact goal are different objects. The original problem is never edited. The root alone proposes goal updates; an independent reviewer checks alignment.

Each goal version records:

- immutable goal path and SHA-256 hash;
- predecessor version and hash;
- logical relation to the previous goal and original problem;
- a concrete alignment argument;
- bridge statement IDs when registered mathematics supplies the link;
- root author and independent reviewer;
- whether the change is material;
- a user-confirmation artifact for every material change.

Use:

```bash
python <skill-dir>/scripts/update_goal.py \
  --problem-dir <problem-dir> --goal-file <new-goal.md> \
  --relation strict_refinement \
  --alignment-argument "<comparison with original problem and progress criterion>" \
  --bridge-statement-id S0001 \
  --root-author <root> --independent-reviewer <reviewer>
```

Relations are `clarification`, `equivalent_restatement`, `strict_refinement`, `proper_subgoal`, and `material_change`. A proper subgoal must be described as progress, not as a solved target. A material change requires `--user-confirmation-file` archived in the problem workspace.

The script writes `contract/goals/goal-vNNN.md`, updates the byte-identical `contract/GOAL.md`, and appends `goal_history.json`. It refuses stale, identical, unreviewed, or unconfirmed changes. Round proposals bind to one goal version and hash so that an unlaunched proposal cannot silently survive a changed mathematical objective.
