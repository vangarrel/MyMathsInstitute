#!/usr/bin/env python3
"""Build and compile the cumulative discovery-proofs output index."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from _common import (
    DiscoveryProofsError,
    compile_tex_file,
    load_problem_state,
    read_json,
    replace_tokens,
    tex_escape,
    utc_now,
    write_json,
)


def itemize(items: list[str], *, empty: str = "None.") -> str:
    if not items:
        return empty
    return "\\begin{itemize}\n" + "\n".join(f"  \\item {item}" for item in items) + "\n\\end{itemize}"


def build_index(problem_dir: Path, *, timeout: int = 240) -> dict[str, Any]:
    problem_dir = problem_dir.resolve()
    state = load_problem_state(problem_dir)
    output_dir = problem_dir / "output"
    manifest_path = output_dir / "manifest.json"
    manifest = read_json(manifest_path, expected_type=dict)
    statements = read_json(
        problem_dir / "portfolio" / "statement_registry.json", expected_type=dict
    ).get("statements", [])
    approaches = read_json(
        problem_dir / "portfolio" / "approach_registry.json", expected_type=dict
    ).get("families", [])
    literature = read_json(
        problem_dir / "literature" / "arxiv" / "manifest.json", expected_type=dict
    ).get("records", [])
    by_id = {statement.get("statement_id"): statement for statement in statements}

    if manifest.get("target_solved") and manifest.get("solution"):
        target_status = (
            r"The target is \textbf{verified}. The hash-bound solution is archived in "
            r"\path{output/solution/}."
        )
    else:
        target_candidates = [s for s in statements if s.get("type") == "target"]
        if target_candidates:
            statuses = ", ".join(
                f"\\texttt{{{tex_escape(str(s.get('statement_id')))}}}: "
                f"\\texttt{{{tex_escape(str(s.get('status')))}}}"
                for s in target_candidates
            )
            target_status = (
                "The target is not yet verified. Registered target statements have statuses: "
                + statuses
                + "."
            )
        else:
            target_status = "No exact target statement has yet been registered."

    accepted_blocks: list[str] = []
    for item in manifest.get("accepted", []):
        statement = by_id.get(item.get("statement_id"), {})
        exact = statement.get("exact_statement_tex") or tex_escape(str(item.get("title", "")))
        families = ", ".join(statement.get("family_ids", [])) or "--"
        dependencies = ", ".join(statement.get("dependency_ids", [])) or "--"
        relative = str(item.get("directory", ""))
        statement_id_tex = tex_escape(str(item.get("statement_id")))
        title_tex = tex_escape(str(item.get("title", "Verified result")))
        accepted_blocks.append(
            "\\subsection*{\\texttt{" + statement_id_tex + "}: " + title_tex + "}\n"
            + exact
            + "\n\n"
            + "\\noindent\\textbf{Approach families:} "
            + tex_escape(families)
            + ".\\\\\n"
            + "\\textbf{Dependencies:} "
            + tex_escape(dependencies)
            + ".\\\\\n"
            + "\\textbf{Artifact:} \\path{" + relative + "}."
        )
    accepted_tex = (
        "\n\n".join(accepted_blocks)
        if accepted_blocks
        else "No proof capsule has passed the strict promotion gate."
    )

    round_synthesis_items = [
        "Round "
        + str(entry.get("round"))
        + ": \\path{"
        + str(entry.get("tex", ""))
        + "}; accepted statements "
        + tex_escape(", ".join(entry.get("accepted_statement_ids", [])) or "--")
        + "."
        for entry in manifest.get("round_syntheses", [])
    ]
    round_syntheses_tex = itemize(round_synthesis_items)
    root_synthesis = manifest.get("synthesis")
    if isinstance(root_synthesis, dict) and root_synthesis.get("tex"):
        if root_synthesis.get("status") == "stale_due_to_new_round_inputs":
            root_synthesis_status = (
                "The previously promoted integrated synthesis at \\path{"
                + str(root_synthesis.get("tex"))
                + "} is \\textbf{stale}: later successful-round inputs require a rebuilt, refrozen, and re-reviewed integration."
            )
        else:
            root_synthesis_status = (
                "Current integrated root synthesis: \\path{"
                + str(root_synthesis.get("tex"))
                + "}."
            )
    else:
        root_synthesis_status = "No final integrated root synthesis has yet been promoted."

    frontier_items: list[str] = []
    for statement in statements:
        if statement.get("status") in {
            "conditional",
            "refuted",
            "blocked",
            "plausible",
            "selected_for_proof",
            "proof_in_progress",
            "candidate",
        }:
            frontier_items.append(
                f"\\texttt{{{tex_escape(statement['statement_id'])}}} "
                f"({tex_escape(str(statement.get('status')))}): "
                f"{statement.get('exact_statement_tex', '')}"
            )
    for family in approaches:
        if family.get("status") in {"blocked", "blocked_equivalent_strength", "refuted"}:
            blocker = family.get("blocker") or {}
            reason = blocker.get("blocking_lemma") or family.get("status")
            frontier_items.append(
                f"Approach \\texttt{{{tex_escape(family['family_id'])}}} "
                f"({tex_escape(str(family.get('status')))}): {tex_escape(str(reason))}."
            )
    frontier = itemize(frontier_items)

    literature_items: list[str] = []
    for record in literature:
        digest = str(record["normalized_source_sha256"])
        abbreviated = digest[:12] + "..." + digest[-6:]
        literature_items.append(
            "\\textbf{arXiv \\texttt{" + tex_escape(str(record["arxiv_id"])) + "}}.\\\\\n"
            + "\\path{" + str(record["normalized_source_zip"]) + "}.\\\\\n"
            + "SHA-256: \\texttt{" + abbreviated + "} (full hash in the manifest)."
        )
    literature_tex = itemize(literature_items)

    skill_dir = Path(__file__).resolve().parents[1]
    template = (skill_dir / "assets" / "templates" / "progress_index.tex").read_text(
        encoding="utf-8"
    )
    rendered = replace_tokens(
        template,
        {
            "TITLE": tex_escape(state["title"]),
            "DATE": datetime.now(timezone.utc).date().isoformat(),
            "TARGET_STATUS": target_status,
            "ACCEPTED_TABLE": accepted_tex,
            "ROUND_SYNTHESES": round_syntheses_tex,
            "ROOT_SYNTHESIS": root_synthesis_status,
            "FRONTIER": frontier,
            "LITERATURE": literature_tex,
        },
    )
    tex_path = output_dir / "progress-index.tex"
    tex_path.write_text(rendered, encoding="utf-8")
    compile_result = compile_tex_file(
        tex_path, output_dir=output_dir, timeout=timeout, clean_aux=True
    )
    if not compile_result["passed"]:
        raise DiscoveryProofsError(f"output index compilation failed; see {compile_result['log']}")
    manifest["index"] = {
        "tex": "output/progress-index.tex",
        "pdf": "output/progress-index.pdf",
        "pdf_sha256": compile_result["pdf_sha256"],
    }
    manifest["updated_at"] = utc_now()
    write_json(manifest_path, manifest)
    return {"tex": str(tex_path), "compile": compile_result}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--problem-dir", type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=240)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        result = build_index(args.problem_dir, timeout=args.timeout)
        print(json.dumps(result, indent=2))
        return 0
    except DiscoveryProofsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
