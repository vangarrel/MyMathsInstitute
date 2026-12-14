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
- Give stable labels to statements, input conjectures and displays used by the text, a proof record or a Lean declaration.
- Use `\operatorname`, declared math operators, and semantic macros consistently.
- Avoid manual spacing as a substitute for correct environments.
- Keep line lengths readable when practical, without mechanically reflowing delicate mathematics.
- Escape prose characters and protect bibliography capitalization.

## Standalone article skeleton

For a TeX research article or note use a title and concise abstract, then an unnumbered introduction with the results, literature, ideas, proof sketch, advance and outlook. Follow it with [Section 0 and the Lean proof](../../formalize-lean-proof/references/section-zero.md). In a standard article class the opening can use

```tex
\section*{Introduction}
% State the question, results and proof sketch here.
\setcounter{section}{-1}
\section{Conventions and inputs}\label{sec:inputs}
% State every input conjecture, or say none. Separate established inputs.
\section{The main construction}
```

Use the section counter only once. Adapt to the class and existing labels, and verify the rendered heading is 0. A [complete small example](../../formalize-lean-proof/examples/localisation/Recovery.tex) has no conjectural inputs. Put the full proofs in the body, with examples where they illuminate a definition or hypothesis. Include a bibliography with the [actual editions and pinpoint citations](../../maths-paper-wiki/references/source-records.md). Check every key and locator against the source after the last revision. Keep the formal correspondence and logs alongside the paper, subject to the requested output format.

Do not add an acknowledgments section, author affiliation, funding statement, or invented metadata unless supplied.

Place the mathematical outline in the delivered source. Use section and proof openings to explain the next step of the argument. If the user asks for only `.tex`, integrate these into the article prose without adding a separate planning report. Use descriptive headings and named proof steps when they aid navigation; keep short arguments in connected prose.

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
