# Installation and build guide

## Install in Codex

For a local, user-wide installation, extract the archive's `serre-blackboard-notes` directory into `$HOME/.agents/skills`. The resulting entrypoint should be:

```text
~/.agents/skills/serre-blackboard-notes/SKILL.md
```

For a fresh installation on macOS or Linux, run from the directory containing `skill.zip`:

```sh
mkdir -p "$HOME/.agents/skills"
unzip -n skill.zip -d "$HOME/.agents/skills"
```

The `-n` option preserves existing files. For an update, first review and back up the old skill directory, then replace the entire directory; do not merge an update with `-n` and assume all files changed. A repository-local alternative is `.agents/skills/serre-blackboard-notes/` inside the repository.

In Codex CLI or the IDE extension, select the skill with `/skills` or mention `$serre-blackboard-notes`. Restart Codex if the skill does not appear. These paths and invocation conventions were checked against [OpenAI's official skills documentation](https://developers.openai.com/codex/skills/) on 13 October 2026. This bundle is a local skill, not a published plugin or an installer that modifies accounts.

## Give a lecture brief

A concrete invocation can be:

```text
$serre-blackboard-notes

Prepare two 60-minute blackboard lectures on [topic].
Audience: M2 students who know [specific prerequisites].
Main source: sources/paper.pdf, Sections [relevant sections].
Use other sources only when necessary and identify them.
Write in English. First create lecture-plan.md, then lecture-notes.tex.
Keep oral explanations in the student handout, move long proofs to
appendices, and produce handout and board PDFs in output/.
Flag any incorrect statement or unsupported equality in the brief.
```

Replace the bracketed information. The duration, level, topic, and language are inputs, not built-in restrictions. Ask explicitly for a plan-only stage when approval is needed before drafting the full notes.

No account connector is required. File access is needed to read local sources and write artifacts. Source verification may require browsing; without it, use supplied sources and state the limits. The skill does not require an API key or run a separate model by itself.

## Reuse the templates

Copy `assets/outline-template.md` and `assets/lecture-template.tex` into the lecture's own project directory and rename them. Replace the worked example rather than treating it as generic introductory material. Keep the original skill assets intact.

The LaTeX template contains a short averaging argument, a characteristic-p counterexample, oral explanations, private delivery cues, an optional appendix, and a bibliography. It is not a complete one-hour lecture. The template's captions are English; translate them and add an appropriate language package for other languages.

| Output mode | Mathematical core | Oral comments | Private cues | Supplements |
|---|---|---|---|---|
| `handout` | Yes | Yes | No | Yes |
| `board` | Yes | No | No | No |
| `lecturer` | Yes | Yes | Yes | Yes |

Keep `\begin{oral}`, `\end{oral}`, and the analogous removable-environment boundaries on lines by themselves. Do not redefine an included environment and then overwrite it with `\excludecomment`; use the conditional definitions already in the template. Avoid nested removable blocks. Keep core numbering outside them and use `\handoutref{label}` for supplementary material absent from board mode.

## Build the PDFs

The optional build utility needs Python 3.9 or later and `pdflatex` on `PATH`. It uses only the Python standard library. The sample needs the LaTeX packages listed in its preamble, including `lmodern`, `geometry`, the AMS packages, `microtype`, `etoolbox`, `comment`, and `hyperref`. It does not install missing dependencies. Notes can still be written without a TeX installation.

Run the following from the installed skill directory, replacing the project paths:

```sh
python3 scripts/build_notes.py /path/to/project/lecture-notes.tex \
  --out-dir /path/to/project/output \
  --modes handout board lecturer
```

Use a simple ASCII source basename without spaces, for example `lecture-notes.tex`; parent directory names may contain spaces. Each mode is compiled three times, with shell escape disabled. Outputs are `lecture-notes-MODE.pdf`, the corresponding `.log`, and `lecture-notes-build.json`. The source is not edited. Bibliography entries in the template are inline; the builder does not run BibTeX, Biber, or external diagram tools.

Compilation errors, unresolved references or citations, duplicate labels, and unstable cross-references fail the build. Overfull boxes and other warnings are reported for review, not automatically repaired. Existing generated outputs are protected; add `--force` only after checking that replacing them is intended. `--timeout 120` raises the timeout to 120 seconds per TeX pass.

The builder stages all modes before copying successful outputs. Its report does not claim to verify mathematics, visually inspect pages, or rehearse delivery. Render every final PDF with an available PDF viewer or renderer, inspect all pages, and compare the core across modes. Disabling shell escape is not a complete sandbox; run unfamiliar TeX only in an approved isolated environment.

## Run mechanical tests

From the skill directory:

```sh
python3 scripts/test_build_notes.py
```

The tests exercise input validation, log checking, overwrite protection, actual compilation when `pdflatex` is available, and the worked template in all three modes. Mode-content checks additionally use `pdftotext` when available. Missing tools cause the relevant tests to be skipped; report skips rather than describing the whole suite as fully executed.

The manual prompts in `references/validation-scenarios.md` separately evaluate source fidelity, mathematical scope, audience adaptation, and blackboard usability. Passing the build tests is not evidence that a Codex session has passed those tests or that the resulting mathematics is correct.
