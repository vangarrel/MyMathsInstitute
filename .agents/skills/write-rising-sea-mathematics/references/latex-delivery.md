# LaTeX Delivery

## Preserve the source ecosystem

When revising an existing article:

- retain its document class, package set, theorem styles, bibliography method, and established macros unless a change is necessary;
- avoid global formatting rewrites unrelated to the mathematical task;
- keep labels stable when other files may reference them;
- do not replace semantic macros with raw notation;
- isolate new macros near existing macro definitions.

When creating a standalone article, use a conservative package set and a compiling preamble. Include only packages actually used.

## Mathematical source quality

- Put display punctuation in the source.
- Use `align` for genuinely aligned equations and `equation` for a single numbered display.
- Label only equations and statements that are referenced.
- Use `\operatorname`, declared math operators, and semantic macros consistently.
- Avoid manual spacing as a substitute for correct environments.
- Keep line lengths readable when practical, without mechanically reflowing delicate mathematics.
- Escape prose characters and protect bibliography capitalization.

## Standalone article skeleton

Include, when appropriate:

1. title and concise abstract;
2. introduction with main theorem and a substantive outline of the proof, including its obstacle, mechanism, and principal dependencies;
3. setup and conventions;
4. main structural sections;
5. examples or checks;
6. bibliography with verified entries.

Do not add an acknowledgments section, author affiliation, funding statement, or invented metadata unless supplied.

Put the mathematical outlines in the delivered source itself: the introduction carries the global strategy, substantive sections explain their role, and proofs open with their mechanism before the details. If the user asks for only `.tex`, integrate these into the article prose without adding a separate planning report. Use descriptive headings and named proof steps when they aid navigation; keep short arguments in connected prose.

## Verification

Run the engine expected by the source. If none is specified, prefer `latexmk -pdf` when available. Use multiple passes or the bibliography tool required by the project. Inspect:

- compilation errors;
- undefined references and citations;
- multiply defined labels;
- overfull boxes that materially damage readability;
- missing fonts, figures, or bibliography files.

Compilation proves only source consistency, not mathematical correctness. Complete the mathematical audit separately.

If the environment lacks a dependency, report the unverified component precisely. Do not claim successful compilation from static inspection.

## Deliverables

When the user requests “just the `.tex` code,” return only the requested source or artifact. Otherwise provide the `.tex` file and a concise status note naming:

- the main theorem proved;
- any conditional or conjectural part;
- the verification performed;
- any unresolved mathematical obstruction.

Do not bury theorem-status qualifications in implementation details.
