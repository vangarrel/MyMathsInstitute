# Vocabulary proposal — <problem name>

Generated <date> from <N> core / <M> adjacent papers (`literature/index.md`);
runtime mode: <network | fetch-tool>; operators verified in Julia: <yes (PySR x.y) | UNVERIFIED>.

## 1. The problem and what a discovery would look like

<3–6 sentences. The recovery targets written in the proposed vocabulary.
What must vary in the dataset for them to be non-degenerate.>

## 2. Recommended starter vocabulary (core)

| name | kind | meaning | why (sources) |
|---|---|---|---|

Budget: <k> feature columns, <u> extra unary, <b> extra binary, <p> predicates, <c> constants.

## 3. Columns

### 3a. Features (searched over)

| name | meaning | computed how | cost / precision | independent of | varies across | tier | sources |
|---|---|---|---|---|---|---|---|

### 3b. Metadata (stored, not searched)

| name | meaning | used for | sources |
|---|---|---|---|

## 4. Operators

### 4a. Unary

| name | meaning | route | julia | domain / NaN | python & sympy | complexity | tier | sources |
|---|---|---|---|---|---|---|---|---|

### 4b. Binary

| name | meaning | route | julia | domain / NaN | python & sympy | complexity | tier | sources |
|---|---|---|---|---|---|---|---|---|

### 4c. Predicates (logical regime)

| name | meaning | julia | python | tier | sources |
|---|---|---|---|---|---|

## 5. Named constants

| name | value | why | tier | sources |
|---|---|---|---|---|

## 6. Deliberately excluded

| candidate | reason | what would change the verdict |
|---|---|---|

## 7. What the literature says the answer may look like

<recovery targets and premises with sources; convention conflicts and which
convention the dataset follows>

## 8. Verification status

<validator summary; operator check result; data-derived items, if any>

## 9. How to approve

Reply "accept core", "add optional: <ids>", "drop: <ids>", or edit the
`status` fields in `vocabulary.yaml` and run
`python scripts/validate_vocabulary.py vocabulary.yaml`.
