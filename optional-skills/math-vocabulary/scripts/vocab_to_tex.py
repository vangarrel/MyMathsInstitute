#!/usr/bin/env python3
"""Render vocabulary.yaml as a LaTeX decision document (vocabulary_proposal.tex).

The user approves mathematics, not YAML: every item is presented with its
mathematical definition (the item's required `latex` field, raw math mode),
its plain-language meaning, the reasoning for the choice, and its sources.
Generated FROM the manifest so the two cannot drift.

    python vocab_to_tex.py vocabulary.yaml [--out vocabulary_proposal.tex]
                                           [--compile]   # pdflatex if available

Fields used per item: name, kind, tier, status, latex (REQUIRED for feature
columns, operators, predicates and constants — the script refuses to render
without it), math (plain-text fallback/meaning), why, sources,
implementation.{route,recipe,precision,cost,independent_of,domain,julia}.
Recovery targets may carry their own `latex`; otherwise their grammar string
is shown verbatim in \\texttt{}.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required (pip install pyyaml)")

TEX_SPECIALS = {
    "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
    "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\^{}",
    "\\": r"\textbackslash{}",
}


def esc(s: str) -> str:
    return "".join(TEX_SPECIALS.get(c, c) for c in str(s))


def tt(s: str) -> str:
    return r"\texttt{" + esc(s) + "}"


KIND_ORDER = [
    ("column", "Columns"),
    ("constant", "Named constants"),
    ("unary_operator", "Unary operators"),
    ("binary_operator", "Binary operators"),
    ("predicate", "Predicates (logical regime)"),
]
NEEDS_LATEX = {"column", "constant", "unary_operator", "binary_operator", "predicate"}


def item_block(it: dict) -> str:
    name = it.get("name", it.get("id", "?"))
    kind = it.get("kind", "?")
    role = it.get("role", "feature") if kind == "column" else ""
    latex = (it.get("latex") or "").strip()
    impl = it.get("implementation") or {}
    lines = []
    head = tt(name)
    tags = [t for t in (kind.replace("_", " "), role if role != "feature" else "",
                        it.get("tier", ""), it.get("status", "")) if t]
    lines.append(r"\item[%s] \hfill {\small\textit{%s}}" % (head, esc(", ".join(tags))))
    if latex:
        lines.append(r"\par\noindent\textbf{Definition.} $\displaystyle %s$" % latex)
    elif it.get("math"):
        lines.append(r"\par\noindent\textbf{Definition.} %s" % esc(it["math"]))
    if it.get("math") and latex:
        lines.append(r"\par\noindent\textbf{Meaning.} %s" % esc(it["math"]))
    if it.get("why"):
        lines.append(r"\par\noindent\textbf{Reasoning.} %s" % esc(it["why"]))
    bits = []
    if impl.get("route"):
        bits.append("route: " + impl["route"])
    if impl.get("recipe"):
        bits.append("computed: " + impl["recipe"])
    if impl.get("precision"):
        bits.append("precision: " + str(impl["precision"]))
    if impl.get("cost"):
        bits.append("cost: " + str(impl["cost"]))
    if impl.get("independent_of"):
        bits.append("independent of: " + ", ".join(impl["independent_of"]))
    if impl.get("domain"):
        bits.append("domain: " + impl["domain"])
    if bits:
        lines.append(r"\par\noindent\textbf{Implementation.} {\small %s}" % esc("; ".join(bits)))
    if it.get("sources"):
        lines.append(r"\par\noindent\textbf{Sources.} {\small %s}"
                     % esc("; ".join(str(s) for s in it["sources"])))
    return "\n".join(lines)


def render(data: dict) -> str:
    prob = data.get("problem", {})
    items = data.get("items", [])
    missing = [it.get("id") for it in items
               if it.get("kind") in NEEDS_LATEX
               and it.get("role", "feature") != "metadata"
               and not (it.get("latex") or "").strip()]
    if missing:
        sys.exit("refusing to render: items missing the required `latex` "
                 f"definition field: {missing}")

    out = []
    out.append(r"""\documentclass[11pt]{article}
\usepackage[margin=2.4cm]{geometry}
\usepackage{amsmath,amssymb}
\usepackage{enumitem}
\setlist[description]{style=nextline, itemsep=0.55em}
\title{Vocabulary proposal --- %s}
\author{math-vocabulary}
\date{%s}
\begin{document}
\maketitle
\noindent One datapoint (row): %s.\par\noindent
This document presents every candidate element of the conjecturer's language
with its mathematical definition and the reasoning for the choice. Approval
selects the statements the system is \emph{able} to make; nothing here
pre-assembles a target relation.
""" % (esc(prob.get("name", "?")), esc(str(data.get("generated", ""))),
       esc(prob.get("rows", "?"))))

    for tier, tier_title in (("core", "Recommended core set"),
                             ("optional", "Optional items"),
                             ("speculative", "Speculative items")):
        tier_items = [it for it in items if it.get("tier") == tier
                      and it.get("role", "feature") != "metadata"]
        if not tier_items:
            continue
        out.append(r"\section*{%s}" % tier_title)
        for kind, kind_title in KIND_ORDER:
            ki = [it for it in tier_items if it.get("kind") == kind]
            if not ki:
                continue
            out.append(r"\subsection*{%s}" % kind_title)
            out.append(r"\begin{description}")
            for it in ki:
                out.append(item_block(it))
            out.append(r"\end{description}")

    meta = [it for it in items if it.get("role") == "metadata"]
    if meta:
        out.append(r"\section*{Metadata columns (stored, never searched over)}")
        out.append(r"\begin{description}")
        for it in meta:
            out.append(item_block(it))
        out.append(r"\end{description}")

    tgts = data.get("recovery_targets", [])
    if tgts:
        out.append(r"\section*{Recovery targets (what a rediscovery looks like)}")
        out.append(r"\begin{enumerate}")
        for t in tgts:
            if (t.get("latex") or "").strip():
                stmt = r"$\displaystyle %s$" % t["latex"]
            else:
                stmt = tt(t.get("statement", "?"))
            out.append(r"\item %s \\ {\small scope: %s; sources: %s}"
                       % (stmt, esc(t.get("scope", "?")),
                          esc("; ".join(str(s) for s in t.get("sources", [])))))
        out.append(r"\end{enumerate}")

    prem = data.get("premises", [])
    if prem:
        # The premise set is where every uniformly-true statement retires, and some
        # of those are real discoveries rather than trivialities -- so this section
        # is an audit surface, not a footnote: each entry shows where it came from
        # and whether anyone has ruled on it yet.
        pending = [p for p in prem if not p.get("judged", False)]
        out.append(r"\section*{Premise set (granted knowledge, never searched for)}")
        out.append(r"""\noindent Anything true on \emph{every} datapoint is retired
here rather than rediscovered: the environment refuses it reward, and promotion is
what moves the frontier. Retirement is not a verdict on worth --- a statement true
throughout the data can be an identity of the operators or a genuine theorem about
the whole class of objects, and the system cannot tell them apart. The
\textbf{judged} column records whether a person has decided which; %s.\par\medskip""" %
                   (r"\textbf{%d entr%s awaiting judgement}" % (
                       len(pending), "y is" if len(pending) == 1 else "ies are")
                    if pending else "every entry has been ruled on"))
        for p in prem:
            body = (r"$\displaystyle %s$" % p["latex"]) if (p.get("latex") or "").strip() \
                else tt(p.get("statement", "?"))
            flag = (esc(str(p.get("verdict", "")) or "judged")
                    if p.get("judged", False) else r"\textbf{judgement pending}")
            scope = esc(p.get("scope", "")) if p.get("scope") else ""
            out.append(r"\noindent\hangindent=1.2em %s \\ {\small \texttt{%s}%s"
                       % (body, esc(str(p.get("id", "?"))),
                          (" --- " + scope) if scope else ""))
            out.append(r"\\ \emph{provenance:} %s \quad \emph{judged:} %s}\par\medskip"
                       % (esc("; ".join(str(s) for s in p.get("sources", [])) or "---"),
                          flag))

    exc = data.get("excluded", [])
    if exc:
        out.append(r"\section*{Deliberately excluded}")
        out.append(r"\begin{itemize}")
        for e in exc:
            out.append(r"\item %s --- %s" % (tt(e.get("id", "?")), esc(e.get("reason", ""))))
        out.append(r"\end{itemize}")

    out.append(r"""\section*{How to approve}
Reply ``accept core'', or ``accept with edits: add \dots, drop \dots'' naming
items by their \texttt{name}; or edit \texttt{vocabulary.yaml} statuses and
re-run the validator. Nothing is selected until you decide.
\end{document}""")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("yaml_path")
    ap.add_argument("--out", default=None)
    ap.add_argument("--compile", action="store_true",
                    help="run pdflatex if available (2 passes)")
    args = ap.parse_args()
    data = yaml.safe_load(Path(args.yaml_path).read_text())
    tex = render(data)
    out = Path(args.out or Path(args.yaml_path).with_name("vocabulary_proposal.tex"))
    out.write_text(tex)
    print(f"wrote {out}")
    if args.compile:
        pdflatex = shutil.which("pdflatex")
        if not pdflatex:
            print("pdflatex not found; .tex written, compile elsewhere")
            return
        for _ in range(2):
            r = subprocess.run([pdflatex, "-interaction=nonstopmode",
                                out.name], cwd=out.parent,
                               capture_output=True, text=True)
        if r.returncode == 0:
            print(f"wrote {out.with_suffix('.pdf')}")
        else:
            print("pdflatex failed; last lines:")
            print("\n".join(r.stdout.splitlines()[-12:]))


if __name__ == "__main__":
    main()
