# HTML Index

`records/index.html` is a generated navigator for the trace history.

It should show:

- Loop number and title.
- Verdict or started state.
- Verification status.
- Start and end timestamps.
- Target condition and hypothesis.
- Direct and guardrail metrics.
- Embedded `manifest.json` and `metrics.json` snapshots.
- Relative path to the loop folder.

The HTML file is not the source of truth. It is regenerated from loop JSON files. If there is a conflict, trust the loop folder and regenerate the HTML index with:

```bash
python scripts/update_loop_index.py --root .
```

A loop should update the HTML index at initialization, start, and finish.
