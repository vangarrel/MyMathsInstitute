# Round checkpoint protocol

Round closure freezes `context/round-handoffs/round-NNN/handoff.json` and `handoff.md`, source/goal hashes, round and global-state snapshots, and available proof, review, synthesis, and frontier artifacts. Snapshot filenames and state keys retain their legacy `compaction` names for compatibility. The next action is `review_checkpoint`; host compaction is optional.

Reread the handoff, current goal, and live `state.json`. Reconcile live state with the frozen snapshot and review mutable frontier/index changes. Then acknowledge as the configured root:

```bash
python <skill-dir>/scripts/round_compaction.py acknowledge \
  --round-dir <round-dir> --acknowledged-by <root-working-name> \
  --checkpoint-reviewed
```

This may be completed in the current context. The script verifies frozen handoff hashes and every immutable artifact before clearing the pending round; mutable artifact differences are recorded. New rounds and programme synthesis still wait for this review. No proof, formal-acceptance, or source gate is bypassed.

After an actual context transition, verify and reread the checkpoint before relying on it again. Use compaction only through a supported host operation. The optional `--interactive-command-confirmed` flag attests that this event actually happened and that the checkpoint was subsequently reviewed. It is an operator attestation, not a Python observation of the host. Never set it to work around an unavailable operation.

For a legacy `awaiting_interactive_compaction` record, `--checkpoint-reviewed` performs the same integrity checks and writes a new version-2 acknowledgement with `completion_mode: checkpoint_review_only` and `interactive_command_confirmed: false`. Frozen version-1 handoffs and their original requirements remain historical evidence and are not rewritten. Existing completed acknowledgements are retained; an idempotent repeat verifies their hashes and does not invent a later event.

If an immutable hash changed, preserve the failed check and inspect the change. Do not edit stored hashes, delete pending state, or manufacture an acknowledgement to bypass it. A completed work session or a context transition never changes the mathematical status of an unresolved target.
