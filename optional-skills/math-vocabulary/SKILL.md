---
name: math-vocabulary
description: >-
  Choose the vocabulary a conjecturing agent may speak — dataset
  columns/metadata plus PySR (Julia) operators, predicates and named
  constants — for a mathworld-rl / MathWorld discovery run on a new math
  problem. Searches and saves the problem's literature (arXiv, OEIS), mines
  it for the quantities people compute, the special functions in closed forms
  and the theorems relating them, classifies every candidate as a
  precomputable column or a Julia operator PySR can run (or blocked, with the
  fix), and presents a report plus a machine-readable vocabulary.yaml for the
  user to approve. Use whenever a discovery run is set up on a new problem;
  when asked which features, columns, invariants, operators or special
  functions to give PySR or a symbolic-regression conjecturer; "what should
  the conjecturer be allowed to say"; column vs operator questions; or a
  literature review to decide the language of conjectures — even if the word
  "vocabulary" is never used. /mathworld-discovery calls this first for any
  new domain.
---

# math-vocabulary: choosing what the conjecturer may say

## Why vocabulary is a first-class decision

In the MathWorld system (Aggarwal, Kim, Ek & Mishra, arXiv:2603.04528) the
Conjecturing agent steers a symbolic regression whose statement space is fixed
by two choices made *before* any learning: the **variables** (dataset columns)
and the **operators** (PySR's Julia functions). The paper is explicit that
"preexisting knowledge is incorporated by selecting its symbols: features and
operators", that the choice is domain dependent (rank/nullity/width/height for
homology; totient or Möbius for number theory), and — the load-bearing point —
that the concepts to be *discovered* (Betti numbers, chi) were deliberately
**not** given: they had to be composed from what was given. So the vocabulary
must be rich enough that the interesting statements are *expressible*, and
poor enough that they are *not pre-assembled*.

Three further facts shape the job:

- The search composes columns with arithmetic; it never integrates, counts
  lattice points or takes limits. Anything of that kind must be a
  **precomputed column**. Anything that is a fast scalar function (log, gamma,
  binomial, a predicate) can be an **operator** — but only if it exists as a
  Julia function PySR can evaluate on floats without throwing.
- Every column and every operator costs: an action dimension for the CA
  (each operator gets a tunable use-prior), and a combinatorial factor in the
  search space. 8–12 columns and a handful of non-arithmetic operators is the
  workable range.
- The Skeptic can only reweight variation that exists. Columns describing
  *populations* (dimension, series order, a class label) are how a statement
  can be conditioned on a sub-population, and how a constant can turn out to
  be "n+1" rather than "3". These belong in the vocabulary too.

The literature of a problem is where its natural vocabulary already lives: the
invariants people tabulate, the special functions in their closed forms, the
integer sequences in their examples, the theorems they take as premises. This
skill mines that, makes every item implementable, and lets the user decide.

## What the skill produces (in the project folder)

```
<project>/
├── problem_frame.md          # objects, parameters, quantities, targets, search keys
├── literature/
│   ├── index.md              # bibliography with tier, why-relevant, vocabulary contributed
│   ├── papers.json           # machine-readable version of index.md
│   ├── MISSING_PDFS.md       # links to fetch by hand when the runtime had no network
│   └── <arxiv-id>/           # meta.json, notes.md (extraction), paper.txt|paper.pdf when obtained
├── vocabulary_proposal.md    # the human-facing report (references/proposal-format.md)
└── vocabulary.yaml           # the manifest; status per item; consumed by /mathworld-discovery
```

Nothing here is a training artifact: the proposal is a *decision document* and
the YAML is its machine-readable twin. Keep them in sync (regenerate the
report from the YAML rather than editing both by hand).

**Where things run.** `scripts/` and `templates/` are relative to this
skill's directory (shown when the skill loads). The project folder is the
source of truth for everything the skill writes. The scripts need only Python
3.10+ with PyYAML (sympy/mpmath for the naming check and constant
recognition), so run them wherever the project folder is: when it is a
connected folder on the user's machine, copy `scripts/` once to
`<project>/tools/math_vocabulary/` and run them there with the device shell;
`check_operators.py` is the exception — it must run in the venv that has
`pysr` (the one that will train), because it executes the operators in
Julia. Never store the literature or the manifest only in a scratch
workspace.

**Update mode.** When `vocabulary.yaml` already exists (a second iteration, a
promoted theorem from a run, an operator suggested by the eval output), do not
start over: add the new candidates as items with their provenance
(`sources: [run:<run-id>]`, a paper id, `data`), leave existing statuses
untouched, present only the delta for approval, re-validate, regenerate.
The manifest is the record of why every column and operator exists.

## Workflow

### 0. Probe the runtime, pick the modes

Run `python scripts/probe_runtime.py` (stdlib only). It reports: shell network
to arxiv.org/oeis.org, `pdftotext`/`curl`, PyYAML/sympy/mpmath, and whether
`pysr` imports (Julia present). Then:

- **Network mode** (shell reaches arxiv.org): use the arXiv API and download
  PDFs with `scripts/lit_index.py fetch`; extract text with pdftotext.
- **Fetch-tool mode** (typical in Cowork: no shell network, but WebSearch and
  WebFetch work): discover with WebSearch restricted to `arxiv.org`, read
  `https://arxiv.org/abs/<id>` and `https://arxiv.org/pdf/<id>` with targeted
  WebFetch prompts, and record papers with `scripts/lit_index.py add`. Save
  what was read as `notes.md`; list PDFs in `MISSING_PDFS.md` for the user.
  The arXiv API (`export.arxiv.org`), `arxiv.org/search` and `oeis.org/search`
  refuse WebFetch (robots); individual OEIS A-pages are fine. Do not route
  around a refusal with curl — record the gap and move on.
- **Julia check**: live operator verification (`scripts/check_operators.py`)
  needs the venv with `pysr`; without it the script runs its static checks
  and marks operators UNVERIFIED — say so in the report.

### 1. Frame the problem (before searching)

Read the statement files (tex/pdf/md in the project folder) and any prior
notes, then write `problem_frame.md` from `templates/problem_frame.md`:

- **Objects and rows**: what one datapoint is (an instance, an (instance, k)
  pair, a manifold) and which parameters vary across the dataset.
- **Named quantities** with the statement's own notation, each tagged
  *given* (would be a column), *target* (must stay composable, never a column)
  or *unknown* (the literature may name it).
- **Recovery targets**: relations already known or suspected (a verified
  special case, a theorem in the statement). They make results interpretable
  and are the first test any vocabulary must pass: can the target be written
  in it?
- **Search keys**: object nouns, quantity nouns, theorem names, author names,
  example instances with closed forms, and synonyms (mathematicians rename
  things: "classical period" / "constant-term series" / "Mahler-measure
  derivative" can all be the same object). MSC classes if obvious.

Framing first keeps the search honest: queries come from the problem's own
nouns, not from whatever the first paper happened to emphasise.

### 2. Search, triage, save the literature

Follow `references/literature-protocol.md` (query families, triage rubric,
citation chasing, stopping rules, the per-paper extraction checklist, the
`papers.json` schema). Discipline that matters:

- Queries are the cross product of object nouns × quantity nouns, plus the
  named theorems, the authors, and the example instances — run each family,
  not just the obvious one. Add OEIS lookups for every integer sequence the
  problem produces (`scripts/sequence_lookup.py` when a dataset exists;
  otherwise the sequences from the statement's own examples).
- Triage with the rubric into **core** (defines or computes the same
  quantities on the same objects — read fully), **adjacent** (same objects or
  same quantities, not both — abstract plus a skim for definitions) and
  **background** (a tool the core papers rely on — record only). Aim for
  8–15 core papers; stop when new queries return mostly known ids.
- Every paper goes through `scripts/lit_index.py add` (and `fetch` in
  network mode) so `index.md`/`papers.json` stay complete, then `render`.
- Extraction is the point of reading. For each core paper record in its
  `notes.md`: quantities of the objects and how they are computed; special
  functions and closed forms; integer sequences; theorems/identities in the
  problem's quantities; normalisation conventions (and conflicts between
  papers); instances with exactly known values (pipeline validation cases).

### 3. Turn extractions into candidates, then classify each one

Merge the per-paper notes into one candidate list (dedupe by meaning: one
quantity may carry three names across papers — keep one identifier, list the
aliases). Then classify every candidate with `references/feasibility-and-
catalogue.md`:

| kind | it is | implementation routes |
|---|---|---|
| `column` | a per-row number the pipeline precomputes | `precompute` (recipe, cost, precision, independence) |
| `unary_operator` / `binary_operator` | a fast scalar function of 1–2 arguments | `builtin` (PySR name) or `julia` (one self-contained definition, NaN outside its domain, plus a `math`-only Python half — the package evaluates it with nothing else in scope) |
| `predicate` | a boolean-valued operator for the logical regime | as operators; both halves required |
| `constant` | a named number the statements need (pi, zeta(3), the `2` in a target; n+1 does not count) | a literal column (`_pi`, `_2`) — the package's PySR never invents constants and only appends `_0/_1` itself |
| `blocked` | none of the above works | say what would unblock it — usually "precompute it instead" |

Columns also get a `role`: `feature` (in the search vocabulary), `metadata`
(stored for analysis and stratification only — ids, fit residuals, error
estimates — never searched over). Every item gets a `tier`: `core` (the
starter set the run should begin with), `optional` (plausible, adds search
cost), `speculative` (a literature hint worth one experiment). Record
`sources` (arXiv ids / OEIS numbers / "problem statement") on every item —
the user is deciding on evidence, not on taste.

Three rules override everything else:

1. **Never pre-assemble a target.** If the recovery target is
   `ncols = rk + nullty`, use the independently measured columns `ncols`, `rk` and `nullty`, with `+` and `equals`. Exclude the precomputed sum from the input columns. Mark
   any candidate that *is* a target as `pre_assembled_target: true` and leave
   it unselected.
2. **Independence.** Two columns that will sit on opposite sides of a target
   relation must be computed by independent routes (`independent_of`), or the
   discovery is an artefact of the pipeline.
3. **Totality.** An operator must be defined on every float: return NaN
   outside its domain, never throw, never allocate. PySR evaluates it
   millions of times.

### 4. Validate and (where possible) verify

- `python scripts/validate_vocabulary.py vocabulary.yaml` — schema, unique
  identifier-safe names that collide with neither sympy nor PySR operator
  names, complete implementation halves, budget, and that every recovery
  target is expressible with `core` items (a target that is not expressible
  is the loudest possible signal the vocabulary is wrong).
- `python scripts/check_operators.py vocabulary.yaml` — evaluates each
  builtin/julia operator in the real PySR Julia session on a grid including
  0, negative integers, ±Inf and NaN, checks the Python half agrees on the
  same grid, and reports UNVERIFIED when no Julia is available.
- With a dataset present, `scripts/constant_recognition.py` (mpmath
  identify/PSLQ against pi, pi^2, zeta(3), log 2, gamma_E, Catalan) and
  `scripts/sequence_lookup.py` (OEIS) can promote constants and closed-form
  operators from the data itself. Treat their output as candidates with
  `sources: [data]`, never as facts.

### 5. Present, and let the user decide — in mathematics, not YAML

The user approves mathematical content, so the presentation is a **LaTeX
decision document**, not a table of identifiers. Every proposed searchable
item (feature column, operator, predicate, constant) must carry a `latex`
field in the manifest — its definition in proper mathematical notation
(e.g. `r := \dim\operatorname{im} A`); recovery targets and premises should
carry one too. The validator warns when it is missing; the TeX generator
refuses to render without it — an item you cannot define precisely is an
item nobody can approve.

Produce both artifacts, generated from the YAML so they cannot drift:

- `vocabulary_proposal.md` exactly per `references/proposal-format.md`
  (summary of the recommended core set first; then columns, metadata,
  operators, predicates, constants; then the deliberately excluded items with
  reasons; the budget check; what the literature says the answer looks like;
  how to approve).
- `vocabulary_proposal.tex` via
  `python scripts/vocab_to_tex.py vocabulary.yaml --compile` — one entry per
  item with its Definition (display math from `latex`), Meaning, Reasoning,
  Implementation and Sources, plus the recovery targets and premises
  typeset; `--compile` also writes the PDF when `pdflatex` exists (deliver
  the PDF alongside the .tex when it does).

Deliver both files, then ask — this is the user's decision, and the
questions must quote the mathematics in proper TeX notation: items as
`\texttt{name}` with their definitions (`rk` is presented as
`$r := \dim\operatorname{im} A$`), recovery targets as formulas
(`$n = r + \nu$`), never as bare ids alone:

- "Accept the core set as proposed?" (accept / accept with edits / redo) —
  one question, its description naming the core set mathematically.
- "Which optional items should be added?" — multi-select, at most four
  options per question, several questions if needed; each option's label is
  the item name and its description opens with the TeX definition; ids listed
  so free-text answers ("also nullty, drop erf") can be applied.
- Apply the answers: `status: selected|rejected|deferred` and a one-line
  `decision_note` per item; re-run the validator; regenerate the report's
  summary table. The user may instead edit `vocabulary.yaml` by hand —
  that is fine, the validator is the contract.

Never silently select for the user. If nothing is selected yet, the hand-off
below does not happen.

### 6. Hand off to /mathworld-discovery

`python scripts/vocab_to_env_config.py vocabulary.yaml --out <consumer_pkg>/`
writes `vocab_env_config.py` (VARIABLES in order, METADATA_COLUMNS,
CONSTANT_COLUMNS, the `atomic_*_operators` lists with custom operators in
mathworld-rl's `{"name", "julia", "python"}` form, `JULIA_PREAMBLE`, advisory
PySR notes) and a
`features.py` scaffold with one stub per precomputed column carrying its
recipe, precision and independence notes as the docstring. /mathworld-
discovery's `data.py` and `experiment.py` import from these — the vocabulary
is declared once, in the YAML, and everything else derives from it.

The manifest tools use PyYAML. Execute custom operators with PySR in the intended environment before describing them as verified. Training is a separate step requiring a compatible engine. [MathWorld workflow](../mathworld-discovery/SKILL.md)

## Working from data as well as literature

When a dataset already exists (a second pass, or a domain with a mature
pipeline), run the data tools before writing the proposal: OEIS on
integer-valued columns grouped by instance (a recognised sequence brings its
closed form, hence operators such as `binomial`, `factorial`, harmonic
numbers), constant recognition on floats and on ratios of columns (a ratio
that is pi^2 to twelve digits is a constant column waiting to be named). Log
the data-derived items separately in the report; they are hypotheses the
prover will test, not literature facts.

## Pitfalls seen before

- A search that never leaves the first paper's vocabulary. Run all query
  families; the adjacent literature (Mahler measures for a period problem,
  Ehrhart theory for lattice-point counts) is where the extra operators come
  from.
- A column that is secretly the target ("the ratio the statement is about").
- Operators with domain errors (`log` of a negative feature, `gamma` at
  non-positive integers, `acosh` below 1): PySR ships safe versions of the
  common ones; custom ones must guard themselves.
- Names that sympy already owns (`gamma`, `beta`, `zeta`, `E`, `N`, `S`, `I`,
  `degree`, `binomial`, `pi`) — PySR refuses them as variable names; the
  validator catches this.
- Too much vocabulary. If the proposal has 20 core columns, the framing is
  wrong: split the problem, or move things to `optional`.
- Forgetting the population descriptors (dimension, order) — without them the
  Skeptic has nothing meaningful to reweight and a multi-block statement
  cannot condition on anything.

## Reference map

- `references/literature-protocol.md` — sources per runtime mode, query
  families, triage rubric, citation chasing, extraction checklist,
  `papers.json` schema, politeness rules.
- `references/feasibility-and-catalogue.md` — column vs operator vs constant
  decision rules; the PySR/Julia operator catalogue (builtins, safe
  versions, custom definitions, reaching SpecialFunctions.jl, preamble);
  naming rules; search-space budget; mathworld-rl declaration form.
- `references/proposal-format.md` — the report template, the required LaTeX
  decision document, the `vocabulary.yaml` schema, and the approval flow.
- `scripts/` — `probe_runtime.py`, `lit_index.py`, `validate_vocabulary.py`,
  `check_operators.py`, `vocab_to_tex.py` (the LaTeX decision document),
  `vocab_to_env_config.py`, `sequence_lookup.py`,
  `constant_recognition.py` (each has `--help`).
- `templates/` — `problem_frame.md`, `vocabulary.yaml` (annotated),
  `vocabulary_proposal.md`.
