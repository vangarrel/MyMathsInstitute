# Proposal format, `vocabulary.yaml` schema, approval flow

The user decides what the conjecturer may say. The report exists to make that
decision fast and evidence-based; the YAML exists so the decision is
executable. Generate the report *from* the YAML (or keep them in lock-step)
— a report that drifts from the manifest is worse than none.

## 1. `vocabulary.yaml`

See the [worked vocabulary](../templates/vocabulary.yaml) for a complete example using matrices over the field with two elements. It specifies the row, permitted columns and operators, and a target used for calibration. Each item carries a mathematical definition, reason for inclusion, source, implementation route and decision status.

Give each column a short, unambiguous identifier suitable for generated code. Check it against the runtime's reserved names.

- `implementation.route` decides which fields are required:
  `precompute` → `recipe`, `cost`, `precision`; `builtin` → nothing more
  (name must be in the catalogue); `julia` → `julia` (one self-contained
  definition) and `python` (a lambda using only `math` and `abs`; for a
  predicate, the truth condition), optionally `sympy` (documentation),
  `julia_preamble` (only if the definition needs a binding first) and
  `loss_key` (only for non-identifier names); `blocked` → `unblock` (what
  would make it feasible).
- `latex` is REQUIRED on every searchable item (feature column, operator,
  predicate, constant): the item's definition in raw math mode, e.g.
  `latex: "r := \\dim\\operatorname{im}A"`. Metadata columns may omit it.
  Recovery targets and premises should carry `latex` too (their formula);
  `vocab_to_tex.py` refuses to render searchable items without it, and the
  validator warns.
- Premises carry three extra fields, because the premise set is where every
  uniformly-true statement retires and some of those are real discoveries:
  `kind` (`literature` | `operator-identity` | `uniform-on-this-data`),
  `judged` (has a person ruled on whether this was a genuine discovery?) and
  `verdict` (their ruling, empty while unjudged). `vocab_to_tex.py` renders
  the section with provenance and counts what is still pending, so nothing
  interesting is retired unseen. Never delete a premise to tidy the file: the
  entry is the record that the statement was found.
- `status` starts `proposed`; only the user's decision moves it to
  `selected`, `rejected` or `deferred`. `vocab_to_env_config.py` reads
  `selected` only.
- `recovery_targets[].statement` uses the item names and the grammar the
  package prints (`equals(a, b)`, infix `+ - * /`, `implies(p, q)`,
  `conjunction`, `logical_neg`). The validator tokenises it and checks every
  token is a selected/core item, an operator, or a number.

## 2. The two presentation artifacts

The decision is made on mathematics, so the proposal ships twice, both
generated from the YAML:

1. **`vocabulary_proposal.tex`** — the primary decision document:
   `python scripts/vocab_to_tex.py vocabulary.yaml --compile`. One entry per
   item: \texttt{name} tagged with kind/tier/status, then **Definition**
   (display math from `latex`), **Meaning**, **Reasoning**,
   **Implementation**, **Sources**; then the recovery targets and premises
   typeset, the exclusions, and how to approve. `--compile` writes the PDF
   when `pdflatex` exists; deliver the PDF alongside the .tex then.
2. **`vocabulary_proposal.md`** — the survey report below (budget check,
   literature summary, verification status: things that support the decision
   but are not the mathematics itself).

## 2a. `vocabulary_proposal.md` template

Use this structure and these headings; keep prose short and put evidence in
the tables. Every row cites its sources by id.

```
# Vocabulary proposal — <problem name>
<one line: generated date, N core / M adjacent papers, runtime mode, Julia verified yes/no>

## 1. The problem and what a discovery would look like
<3–6 sentences from problem_frame.md; the recovery targets written in the
proposed vocabulary; what must vary in the data for them to be non-degenerate>

## 2. Recommended starter vocabulary (core)
| name | kind | meaning | why (source) |
<the core rows only — this is what a run starts with if the user says "accept">
Budget: <k> feature columns, <u> extra unary, <b> extra binary, <p> predicates, <c> constants.

## 3. Columns
### 3a. Features (searched over)
| name | meaning | computed how | cost / precision | independent of | varies across | tier | sources |
### 3b. Metadata (stored, not searched)
| name | meaning | used for | sources |

## 4. Operators
### 4a. Unary
| name | meaning | route | julia | domain / NaN | python & sympy | complexity | tier | sources |
### 4b. Binary
### 4c. Predicates (logical regime)

## 5. Named constants
| name | value | why | tier | sources |

## 6. Deliberately excluded
| candidate | reason (pre-assembled target / blocked / redundant / no source) | what would change the verdict |

## 7. What the literature says the answer may look like
<recovery targets and premises with sources; conventions that differ between
papers and which one the dataset follows>

## 8. Verification status
<validator output summary; operator check: verified in Julia <version> / UNVERIFIED (no Julia); data-derived items if any>

## 9. How to approve
<"accept core", "add optional: ids", "drop: ids", or edit vocabulary.yaml
statuses and re-run scripts/validate_vocabulary.py>
```

## 3. Approval flow

1. Deliver the TeX decision document (compiled PDF too when available), the
   report and the YAML to the user — file cards, or the paths in the project
   folder — with a two-sentence summary: the size of the core set and the one
   or two choices that matter most (e.g. "the only contentious item is
   whether `binom` is an operator or whether central binomials are
   precomputed").
2. Ask one question on the core set: *Accept the core set as proposed?* —
   the question text lists the core set in proper TeX notation (each item as
   \texttt{name} with its definition, e.g. `rk` as
   $r := \dim\operatorname{im}A$), with options accept / accept with edits
   (free text of ids to add or drop) / redo the framing.
3. Ask about optional and speculative items in multi-select questions of at
   most four options each (label = item name, description = its TeX
   definition then one line of why and cost). More than eight optional items
   → ask about the best eight and list the rest by id for free-text
   answers.
4. Apply: set `status` and `decision_note` for every item touched (rejected
   items keep their entry — the reasoning is part of the record; deferred
   items are candidates for the next iteration). Re-run the validator.
   Regenerate §2 of the report from the selected set.
5. Report back in two sentences and hand off to /mathworld-discovery
   (`scripts/vocab_to_env_config.py`). If the user changed the framing, go
   back to SKILL.md step 1 — do not patch the YAML around a changed frame.

Interactive sessions get the questions; an unattended run (a schedule, a
"just draft it" instruction) stops after step 1 with everything `proposed`
and says so — a vocabulary nobody chose is not a vocabulary.
