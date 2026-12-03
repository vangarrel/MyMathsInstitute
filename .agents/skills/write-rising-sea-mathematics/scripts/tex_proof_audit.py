#!/usr/bin/env python3
"""Advisory static checks for a mathematical LaTeX draft."""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path


PLACEHOLDERS = re.compile(
    r"\b(?:TODO|FIXME|TBD|XXX|INSERT(?:\s+PROOF)?|CITATION NEEDED)\b",
    re.IGNORECASE,
)
GAP_WORDS = re.compile(
    r"\b(?:clearly|obviously|trivially|routine|standard|similarly)\b",
    re.IGNORECASE,
)
BEGIN_END = re.compile(r"\\(begin|end)\{([^{}]+)\}")
LABEL = re.compile(r"\\label\{([^{}]+)\}")
REF = re.compile(r"\\(?:eqref|ref|autoref|cref|Cref)\{([^{}]+)\}")


def strip_comments(text: str) -> str:
    return "\n".join(re.sub(r"(?<!\\)%.*$", "", line) for line in text.splitlines())


def line_number(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def audit(path: Path) -> tuple[list[str], list[str]]:
    raw = path.read_text(encoding="utf-8")
    text = strip_comments(raw)
    errors: list[str] = []
    warnings: list[str] = []

    for match in PLACEHOLDERS.finditer(text):
        errors.append(f"line {line_number(text, match.start())}: placeholder '{match.group(0)}'")

    stack: list[tuple[str, int]] = []
    for match in BEGIN_END.finditer(text):
        kind, env = match.groups()
        line = line_number(text, match.start())
        if kind == "begin":
            stack.append((env, line))
        elif not stack:
            errors.append(f"line {line}: unmatched \\end{{{env}}}")
        else:
            open_env, open_line = stack.pop()
            if open_env != env:
                errors.append(
                    f"line {line}: \\end{{{env}}} closes \\begin{{{open_env}}} from line {open_line}"
                )
    for env, line in stack:
        errors.append(f"line {line}: unclosed \\begin{{{env}}}")

    labels = LABEL.findall(text)
    for label, count in Counter(labels).items():
        if count > 1:
            errors.append(f"duplicate label '{label}' ({count} occurrences)")

    known = set(labels)
    for ref in sorted(set(REF.findall(text)) - known):
        warnings.append(f"reference '{ref}' has no label in this file")

    for match in GAP_WORDS.finditer(text):
        warnings.append(
            f"line {line_number(text, match.start())}: audit proof-gap word '{match.group(0)}'"
        )

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tex_file", type=Path)
    args = parser.parse_args()
    if not args.tex_file.is_file():
        parser.error(f"not a file: {args.tex_file}")

    errors, warnings = audit(args.tex_file)
    for item in errors:
        print(f"ERROR: {item}")
    for item in warnings:
        print(f"WARNING: {item}")
    print(f"Summary: {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
