#!/usr/bin/env python3
"""Run an end-to-end deterministic self-test of discovery-proofs without network access."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from _common import (
    DiscoveryProofsError,
    compile_tex_file,
    extract_audited_payload,
    read_json,
    sha256_file,
    utc_now,
    write_json,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work-root", type=Path)
    parser.add_argument("--keep", action="store_true")
    return parser.parse_args()


def run(script_dir: Path, name: str, *arguments: str, capture_json: bool = False) -> dict | str:
    command = [sys.executable, str(script_dir / name), *map(str, arguments)]
    process = subprocess.run(
        command,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    if process.returncode != 0:
        raise DiscoveryProofsError(
            f"self-test command failed ({process.returncode}): {' '.join(command)}\n{process.stdout}"
        )
    if capture_json:
        try:
            return json.loads(process.stdout)
        except json.JSONDecodeError as exc:
            raise DiscoveryProofsError(
                f"expected JSON from {' '.join(command)} but received:\n{process.stdout}"
            ) from exc
    return process.stdout.strip()


def run_expect_failure(
    script_dir: Path, name: str, *arguments: str, expected: str
) -> str:
    command = [sys.executable, str(script_dir / name), *map(str, arguments)]
    process = subprocess.run(
        command,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    if process.returncode == 0:
        raise DiscoveryProofsError(
            f"self-test expected failure but command passed: {' '.join(command)}"
        )
    if expected not in process.stdout:
        raise DiscoveryProofsError(
            f"expected failure text {expected!r} from {' '.join(command)} but received:\n{process.stdout}"
        )
    return process.stdout


def complete_report(path: Path, title: str, sections: list[tuple[str, str]]) -> None:
    body = "\n".join(f"\\section{{{heading}}}\n{text}\n" for heading, text in sections)
    path.write_text(
        "\\documentclass[11pt]{article}\n"
        "\\usepackage[T1]{fontenc}\n"
        "\\usepackage{lmodern}\n"
        "\\usepackage{amsmath,amssymb,amsthm}\n"
        "\\usepackage[margin=1in]{geometry}\n"
        "\\newtheorem{theorem}{Theorem}\n"
        f"\\title{{{title}}}\n"
        "\\author{Discovery Proofs Self-Test}\n"
        "\\date{}\n"
        "\\begin{document}\n\\maketitle\n"
        + body
        + "\\end{document}\n",
        encoding="utf-8",
    )


def programme_input_pairs(problem_dir: Path) -> list[tuple[str, str]]:
    path = problem_dir / "output" / "root-synthesis-inputs.json"
    manifest = read_json(path, expected_type=dict)
    pairs: list[tuple[str, str]] = []
    for entry in manifest.get("round_syntheses", []):
        pairs.append((entry["tex"], entry["tex_sha256"]))
        pairs.append((entry["proof_coverage"], entry["proof_coverage_sha256"]))
    for entry in manifest.get("accepted_proofs", []):
        pairs.append((entry["proof_tex"], entry["canonical_tex_sha256"]))
    evaluations = manifest["round_evaluations"]
    pairs.extend(
        [
            (evaluations["json_path"], evaluations["json_sha256"]),
            (evaluations["markdown_path"], evaluations["markdown_sha256"]),
            (manifest["original_problem"]["path"], manifest["original_problem"]["sha256"]),
            (manifest["current_goal"]["path"], manifest["current_goal"]["sha256"]),
            (str(path.relative_to(problem_dir)), sha256_file(path)),
        ]
    )
    return pairs


def write_programme_document(
    path: Path,
    *,
    exact_statement: str,
    statement_id: str,
    audited_payload: str,
    inputs: list[tuple[str, str]],
) -> None:
    hash_lines = "\\\\\n".join(
        f"Input {index}: \\texttt{{{digest}}}"
        for index, (_, digest) in enumerate(inputs, 1)
    )
    complete_report(
        path,
        "Integrated Peano Arithmetic Synthesis",
        [
            ("Original problem and exact goal", exact_statement),
            ("Verified statement", f"The target {statement_id} is verified: {exact_statement}"),
            ("Complete accepted proof payload", audited_payload),
            ("Promoted input hashes", hash_lines),
            ("Relation to the original problem", "The verified statement is exactly the original target; no weakening or extra hypothesis was introduced."),
            ("Frontier", "The mathematical target is solved. The second round was closed as a rigorously diagnosed redundant mechanism."),
        ],
    )


def accept_programme_synthesis(
    programme_root: Path, synthesis_hash: str, input_hashes: dict[str, str]
) -> None:
    complete_report(
        programme_root / "critique" / "critic_report.tex",
        "Programme Synthesis Critic Report",
        [
            ("Audited artifact", f"Canonical synthesis SHA-256: \\texttt{{{synthesis_hash}}}."),
            ("Claim and source audit", "Two independent teams reconstructed the recursion calculation and checked every promoted input hash and complete proof payload."),
            ("Findings", "No fatal or major finding remains; the target-status and proof-coverage claims are exact."),
            ("Verdict", "Accept the frozen programme synthesis."),
        ],
    )
    complete_report(
        programme_root / "critique" / "fresh" / "fresh_report.tex",
        "Fresh Programme Synthesis Review",
        [
            ("Audited artifact", f"Canonical synthesis SHA-256: \\texttt{{{synthesis_hash}}}."),
            ("Independent reconstruction", "The fresh critic recomputed the recursion steps and checked the exact embedded proof payload without using author consensus."),
            ("Verdict", "Accept the exact frozen synthesis and its solved-target classification."),
        ],
    )
    verdict_path = programme_root / "critique" / "verdict.json"
    verdict = read_json(verdict_path, expected_type=dict)
    verdict.update(
        {
            "canonical_synthesis_hash": synthesis_hash,
            "canonical_author": "Hilbert",
            "author_teams": ["root-integration-team", "independent-reconstruction-team"],
            "critic_teams": ["programme-logic-critics", "programme-source-critics"],
            "consensus": "accept",
            "fresh_critic": "accept",
            "fresh_critic_agent": "dp_turing",
            "fresh_critic_independent": True,
            "fatal_findings_open": [],
            "major_findings_open": [],
            "source_scope_passed": True,
            "claim_ledger_passed": True,
            "input_hashes": input_hashes,
            "updated_at": utc_now(),
        }
    )
    write_json(verdict_path, verdict)


def main() -> int:
    args = parse_args()
    skill_dir = Path(__file__).resolve().parents[1]
    script_dir = skill_dir / "scripts"
    temporary: tempfile.TemporaryDirectory[str] | None = None
    try:
        for cache in skill_dir.rglob("__pycache__"):
            shutil.rmtree(cache, ignore_errors=True)
        for compiled in skill_dir.rglob("*.pyc"):
            compiled.unlink(missing_ok=True)
        run(script_dir, "validate_skill.py", str(skill_dir))
        if args.work_root:
            work_root = args.work_root.resolve()
            if work_root.exists():
                shutil.rmtree(work_root)
            work_root.mkdir(parents=True)
        else:
            temporary = tempfile.TemporaryDirectory(prefix="discovery-proofs-self-test-")
            work_root = Path(temporary.name)

        compile_probe = work_root / "compile-probe"
        compile_probe.mkdir(parents=True, exist_ok=True)
        unresolved_tex = compile_probe / "unresolved.tex"
        unresolved_tex.write_text(
            "\\documentclass{article}\n\\begin{document}Missing: \\ref{missing}.\\end{document}\n",
            encoding="utf-8",
        )
        unresolved_result = compile_tex_file(unresolved_tex, output_dir=compile_probe)
        if unresolved_result.get("passed") is not False or "undefined references" not in (
            unresolved_result.get("unresolved_diagnostics") or []
        ):
            raise DiscoveryProofsError(
                "strict TeX compilation did not reject an unresolved cross-reference"
            )

        problem_file = work_root / "problem.md"
        problem_file.write_text(
            "Prove from the Peano recursive definition of addition that one plus one equals two.\n",
            encoding="utf-8",
        )
        run(
            script_dir,
            "init_problem.py",
            "--root",
            str(work_root / "problems"),
            "--problem-id",
            "peano-smoke",
            "--title",
            "Peano arithmetic smoke test",
            "--problem-file",
            str(problem_file),
            "--profile",
            "focused",
            "--root-agent-name",
            "Hilbert",
            "--root-field",
            "foundations and arithmetic",
            "--root-model",
            "gpt-5.6-sol",
            "--root-reasoning-effort",
            "max",
        )
        problem_dir = work_root / "problems" / "peano-smoke"
        refined_goal = work_root / "goal-v2.md"
        refined_goal.write_text(
            "# Precise mathematical goal\n\n"
            "Prove in the Peano natural numbers, with $1=S(0)$, $2=S(S(0))$, and addition recursively defined by "
            "$a+0=a$ and $a+S(b)=S(a+b)$, that the exact equality $1+1=2$ holds. "
            "A complete solution is a standalone derivation using only these definitions and passing the hash-bound proof gates.\n",
            encoding="utf-8",
        )
        run(
            script_dir,
            "update_goal.py",
            "--problem-dir",
            str(problem_dir),
            "--goal-file",
            str(refined_goal),
            "--relation",
            "strict_refinement",
            "--alignment-argument",
            "This makes every numeral and recursion convention explicit while preserving exactly the equality requested by the immutable original problem.",
            "--root-author",
            "Hilbert",
            "--independent-reviewer",
            "dp_turing",
        )
        proposal_family_specs = [
            ("Recursive arithmetic", "Evaluate addition directly from the Peano recursion on the second argument", "A definitional computation rather than an order, set, or universal-algebra proof"),
            ("Finite-set cardinality", "Represent one and two by finite von Neumann ordinals and compare disjoint-union cardinalities", "A set-theoretic construction independent of direct recursion"),
            ("Discrete order", "Characterize two as the immediate successor of one in the discrete natural-number order", "An order-theoretic mechanism with explicit boundary tests"),
            ("Initial semiring", "Use the universal property of the initial commutative semiring to transport the numeral identity", "A universal-algebra mechanism distinct from recursive evaluation"),
        ]
        for name, mechanism, feature in proposal_family_specs:
            run(
                script_dir,
                "approach_registry.py",
                "new",
                "--problem-dir",
                str(problem_dir),
                "--name",
                name,
                "--core-mechanism",
                mechanism,
                "--distinguishing-feature",
                feature,
                "--round",
                "0",
            )
        proposal_file = work_root / "round-one-proposal.json"
        write_json(
            proposal_file,
            {
                "title": "Direct recursive evaluation of the Peano target",
                "primary_family_id": "F0001",
                "target_statement_ids": [],
                "mechanism": "Evaluate the target equality by the two defining recursion clauses for addition.",
                "distinguishing_feature": "This is a finite definitional reduction with no imported algebraic theorem.",
                "target_link": "A successful computation proves the exact immutable target equality.",
                "round_remit": "Extract and audit the direct recursive mechanism for the exact Peano equality.",
                "resource_envelope": "Four discovery allocations, two proof routes, two critic teams, and one fresh critic.",
                "grace_period": "One complete discovery and conjecture checkpoint before relevance closure.",
                "first_tests": ["Expand the successor recursion once and then apply the zero recursion."],
                "falsification_tests": ["Check the numeral convention and both recursive substitutions symbol by symbol."],
                "kill_criteria": ["Terminate if the claimed equality does not follow from the displayed recursion clauses."],
                "expected_artifacts": ["A frozen standalone proof of the exact target or a verified convention obstruction."],
                "mathematical_milestones": ["The recursive normal form of one plus one is derived and independently checked."],
                "negative_result_value": "A convention mismatch would rigorously identify why the stated equality is not well formed.",
                "internal_variants": [
                    {"variant_id": "V01", "name": "successor-first", "distinguishing_feature": "Expand the second argument first.", "first_test": "Apply the successor clause once.", "kill_test": "Stop if the substitution is ill typed."},
                    {"variant_id": "V02", "name": "normal-form audit", "distinguishing_feature": "Normalize both numerals before equality comparison.", "first_test": "Reduce both sides to successor normal form.", "kill_test": "Stop if normal forms differ."},
                ],
                "literature_exposure_plan": {
                    "baseline_scope": "Only the immutable Peano definitions and agreed numeral conventions.",
                    "blind_teams": ["definition-team", "boundary-team"],
                    "full_literature_teams": ["source-audit-team"],
                    "release_checkpoint": "After both variants record their independent normal-form calculation.",
                },
                "cross_pollination_objects": ["lemma"],
                "active_round_comparisons": [],
                "orchestrator": {"name": "dp_noether", "field_match": "algebraic foundations"},
            },
        )
        proposal = run(
            script_dir,
            "round_proposal.py",
            "new",
            "--problem-dir",
            str(problem_dir),
            "--proposal-file",
            str(proposal_file),
            capture_json=True,
        )
        for kind, agent in (("relevance", "dp_conjecture_referee"), ("novelty", "dp_approach_cartographer")):
            run(
                script_dir,
                "round_proposal.py",
                "endorse",
                "--problem-dir",
                str(problem_dir),
                "--proposal-id",
                proposal["proposal_id"],
                "--kind",
                kind,
                "--verdict",
                "endorse",
                "--agent",
                agent,
                "--reason",
                "The proposal has an exact target link and a mechanism distinct from every currently active round.",
            )
        run(
            script_dir,
            "round_proposal.py",
            "select",
            "--problem-dir",
            str(problem_dir),
            "--proposal-id",
            proposal["proposal_id"],
            "--selected-by",
            "Hilbert",
            "--reason",
            "The proposal attacks the exact target with the smallest falsifiable mechanism and preserves other families globally.",
        )
        run(
            script_dir,
            "start_round.py",
            "--problem-dir",
            str(problem_dir),
            "--proposal-id",
            proposal["proposal_id"],
        )
        round_dir = problem_dir / "rounds" / "round-001"
        (round_dir / "00-literature" / "literature_report.md").write_text(
            "# Round Literature Report\n\n"
            "No external theorem is load-bearing. The authoritative definitions are the two Peano recursion equations in the problem input.\n",
            encoding="utf-8",
        )

        family_specs = [
            (
                "Recursive arithmetic",
                "Evaluate addition directly from the Peano recursion on the second argument",
                "A definitional computation rather than an order, set, or universal-algebra proof",
                "dp_example_miner",
                "domain expert",
            ),
            (
                "Finite-set cardinality",
                "Represent one and two by finite von Neumann ordinals and compare disjoint-union cardinalities",
                "A set-theoretic construction independent of direct recursion",
                "dp_chaotic_jester",
                "jester",
            ),
            (
                "Discrete order",
                "Characterize two as the immediate successor of one in the discrete natural-number order",
                "An order-theoretic mechanism with explicit boundary tests",
                "dp_counterexample_hunter",
                "counterexample",
            ),
            (
                "Initial semiring",
                "Use the universal property of the initial commutative semiring to transport the numeral identity",
                "A universal-algebra mechanism distinct from recursive evaluation",
                "dp_hilbert",
                "deep-lead",
            ),
        ]
        for index, (name, mechanism, feature, agent, role) in enumerate(family_specs, 1):
            assignment = round_dir / "01-discovery" / "teams" / f"F{index:04d}"
            assignment.mkdir(parents=True, exist_ok=True)
            (assignment / "assignment.md").write_text(
                f"# Blind family assignment\n\nMechanism: {mechanism}.\n",
                encoding="utf-8",
            )
            run(
                script_dir,
                "approach_registry.py",
                "allocate",
                "--problem-dir",
                str(problem_dir),
                "--round-dir",
                str(round_dir),
                "--family-id",
                "F0001",
                "--variant-id",
                "V01" if index % 2 else "V02",
                "--agent",
                agent,
                "--role",
                role,
                "--assignment-path",
                str(assignment),
                "--mechanism-note",
                "Independent blind exploration of the registered mechanism family",
            )

        exact_statement = (
            r"For the natural numbers with $1=S(0)$, $2=S(S(0))$, and addition defined by "
            r"$a+0=a$ and $a+S(b)=S(a+b)$, one has $1+1=2$."
        )
        statement_file = work_root / "statement.tex"
        statement_file.write_text(exact_statement + "\n", encoding="utf-8")
        statement_data = run(
            script_dir,
            "statement_registry.py",
            "new",
            "--problem-dir",
            str(problem_dir),
            "--title",
            "One plus one equals two",
            "--type",
            "target",
            "--statement-file",
            str(statement_file),
            "--family-id",
            "F0001",
            "F0002",
            "--relation-to-target",
            "target",
            "--acceptance-test",
            "A complete derivation from the two recursive addition equations, compiled and accepted by independent critics.",
            "--ambient-category",
            "The Peano natural numbers",
            "--progress-link",
            "This is exactly the target theorem.",
            "--disproof-test",
            "Substitute the recursive definitions and check every successor step.",
            "--round",
            "1",
            capture_json=True,
        )
        statement_id = statement_data["statement_id"]

        free_dir = round_dir / "01-discovery" / "01-free-exploration"
        (free_dir / "free_exploration.md").write_text(
            "# Free exploration\n\nBlind teams computed both internal variants independently. "
            "The successor-first and normal-form routes agree; speculative alternatives remain labeled as such.\n",
            encoding="utf-8",
        )
        transfer_artifact = free_dir / "recursive-lemma.md"
        transfer_artifact.write_text(
            "# Recursive lemma\n\nFor every Peano natural number a, the defining clauses give a+S(0)=S(a+0)=S(a).\n",
            encoding="utf-8",
        )
        write_json(
            round_dir / "01-discovery" / "02-mechanism-extraction" / "mechanism_dossier.json",
            {
                "schema_version": 1,
                "primary_family_id": "F0001",
                "extracted_mechanism": "Normalize one plus one by a successor-recursion step followed by the zero-recursion clause.",
                "variant_findings": [
                    {"variant_id": "V01", "finding": "Successor-first expansion reaches S(S(0))."},
                    {"variant_id": "V02", "finding": "Both sides share the same successor normal form."},
                ],
                "failed_ideas": ["No induction or external semiring theorem is needed; those routes are strictly redundant here."],
                "objects_for_transfer": [{"object_type": "lemma", "path": str(transfer_artifact.relative_to(problem_dir))}],
            },
        )
        crystallization = round_dir / "01-discovery" / "03-statement-crystallization"
        write_json(
            crystallization / "candidate_statements.json",
            {
                "schema_version": 1,
                "round": 1,
                "statement_ids": [statement_id],
                "families": ["F0001", "F0002", "F0003", "F0004"],
                "concrete_outputs": [
                    "Peano recursion computation",
                    "finite-set model",
                    "order boundary test",
                    "initial-semiring formulation",
                ],
            },
        )
        complete_report(
            crystallization / "discovery_report.tex",
            "Discovery Phase Report",
            [
                ("Portfolio", "Four mechanism-level families were explored independently."),
                ("Candidate", exact_statement),
                ("Adversarial work", "The boundary and definition conventions were checked explicitly."),
                ("Independence", "No discovery allocation received another current-round team's work."),
            ],
        )
        packet = run(
            script_dir,
            "cross_pollination.py",
            "create",
            "--problem-dir",
            str(problem_dir),
            "--source-round",
            "1",
            "--source-team",
            "definition-team",
            "--source-agent",
            "dp_example_miner",
            "--target-round",
            "1",
            "--target-team",
            "boundary-team",
            "--object-type",
            "lemma",
            "--artifact",
            str(transfer_artifact),
            "--assumptions",
            "The two Peano addition recursion clauses hold with one equal to S(0).",
            "--evidence-status",
            "proved",
            "--claimed-change",
            "The lemma reduces the target to comparison of explicit successor normal forms.",
            "--falsification-test",
            "Substitute a equal to S(0) and check both recursion clauses directly.",
            capture_json=True,
        )
        run(
            script_dir,
            "cross_pollination.py",
            "evaluate",
            "--problem-dir",
            str(problem_dir),
            "--packet-id",
            packet["packet_id"],
            "--reviewer",
            "dp_counterexample_hunter",
            "--verdict",
            "accept",
            "--test-performed",
            "Recomputed the substitution independently in the free Peano term algebra.",
            "--reason",
            "Both displayed equalities are direct instances of the declared recursion equations with no hidden cancellation.",
        )
        write_json(
            round_dir / "02-conjecture" / "triage_matrix.json",
            {
                "schema_version": 1,
                "entries": [
                    {
                        "statement_id": statement_id,
                        "evaluators": ["dp_conjecture_referee", "dp_counterexample_hunter"],
                        "decision": "selected_for_proof",
                        "well_formed": True,
                        "noncircular": True,
                        "target_relevance_checked": True,
                        "counterexample_pressure_applied": True,
                        "strength_relation": "target",
                        "reason": "The statement is exact and follows by a finite definitional computation.",
                    }
                ],
            },
        )
        complete_report(
            round_dir / "02-conjecture" / "conjecture_report.tex",
            "Conjecture Triage Report",
            [
                ("Statement", exact_statement),
                ("Logical audit", "All symbols and recursive equations are explicit, and no circular lemma is used."),
                ("Falsification pressure", "Both recursion equations were tested at zero and one successor."),
                ("Decision", "The statement was selected for independent proof generation."),
            ],
        )

        # Exercise source-archive ingestion without any network request.
        fake_source = work_root / "fake-arxiv-source.zip"
        with zipfile.ZipFile(fake_source, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr(
                "main.tex",
                "\\documentclass{article}\n\\begin{document}Self-test source archive.\\end{document}\n",
            )
        run(
            script_dir,
            "fetch_arxiv_source.py",
            "--problem-dir",
            str(problem_dir),
            "--id",
            "2207.06778",
            "--source-file",
            str(fake_source),
            "--title",
            "Local source-ingestion self-test",
            "--used-for",
            statement_id,
            "--agent",
            "self-test",
        )

        run(
            script_dir,
            "new_proof_capsule.py",
            "--problem-dir",
            str(problem_dir),
            "--round-dir",
            str(round_dir),
            "--statement-id",
            statement_id,
            "--author-teams",
            "team-recursion",
            "team-set-model",
        )
        canonical_dir = round_dir / "03-proof" / "statements" / statement_id / "canonical"
        proof_tex = canonical_dir / "proof.tex"
        proof_tex.write_text(
            "\\documentclass[11pt]{article}\n"
            "\\usepackage[T1]{fontenc}\n"
            "\\usepackage{lmodern}\n"
            "\\usepackage{amsmath,amssymb,amsthm}\n"
            "\\usepackage[margin=1in]{geometry}\n"
            "\\newtheorem{theorem}{Theorem}\n"
            "\\title{One plus one equals two}\n"
            "\\author{Discovery Proofs}\n"
            "\\date{}\n"
            "\\begin{document}\n\\maketitle\n"
            "% DP-AUDITED-PAYLOAD-BEGIN S0001\n"
            "\\paragraph{Statement ID.} \\texttt{S0001}. The hash-bound verification status is recorded in the accompanying verdict and provenance.\n"
            "\\begin{theorem}\n"
            + exact_statement
            + "\n\\end{theorem}\n"
            "\\begin{proof}\n"
            "By definition, $1=S(0)$ and $2=S(S(0))$. Applying the successor clause for addition with "
            "$a=S(0)$ and $b=0$ gives\n"
            "\\[1+1=S(0)+S(0)=S(S(0)+0).\\]\n"
            "The zero clause gives $S(0)+0=S(0)$. Substitution therefore yields\n"
            "\\[1+1=S(S(0))=2,\\]\n"
            "which is the desired identity.\n"
            "\\end{proof}\n"
            "\\paragraph{Dependencies and boundary checks.} The proof uses only the two displayed recursive equations. "
            "The zero case is invoked explicitly, so no induction, cancellation, or unstated algebraic law is used.\n"
            "\\paragraph{Source scope.} No external theorem or citation is used.\n"
            "\\paragraph{Relation to the target.} This theorem is exactly the target problem.\n"
            "% DP-AUDITED-PAYLOAD-END S0001\n"
            "\\bibliographystyle{alpha}\n\\bibliography{references}\n"
            "\\end{document}\n",
            encoding="utf-8",
        )
        write_json(
            canonical_dir / "claim_ledger.json",
            {
                "schema_version": 1,
                "statement_id": statement_id,
                "canonical_proof_hash": None,
                "claims": [
                    {
                        "claim_id": "C001",
                        "statement": exact_statement,
                        "essential": True,
                        "dependencies": ["C002", "C003"],
                        "support_type": "proof",
                        "status": "proved",
                        "support_location": "proof.tex: theorem and proof",
                        "independent_check": {
                            "agent": "dp_noether",
                            "status": "accept",
                            "method": "line-by-line substitution check",
                        },
                    },
                    {
                        "claim_id": "C002",
                        "statement": r"$S(0)+S(0)=S(S(0)+0)$.",
                        "essential": True,
                        "dependencies": [],
                        "support_type": "definition",
                        "status": "definition",
                        "support_location": "proof.tex: first displayed equation",
                        "independent_check": {
                            "agent": "dp_proof_builder",
                            "status": "verified",
                            "method": "instance of the successor recursion",
                        },
                    },
                    {
                        "claim_id": "C003",
                        "statement": r"$S(0)+0=S(0)$.",
                        "essential": True,
                        "dependencies": [],
                        "support_type": "definition",
                        "status": "definition",
                        "support_location": "proof.tex: zero clause",
                        "independent_check": {
                            "agent": "dp_adversarial_critic",
                            "status": "verified",
                            "method": "instance of the zero recursion",
                        },
                    },
                ],
                "updated_at": utc_now(),
            },
        )
        freeze = run(
            script_dir,
            "freeze_proof.py",
            "--problem-dir",
            str(problem_dir),
            "--round-dir",
            str(round_dir),
            "--statement-id",
            statement_id,
            "--canonical-author",
            "dp_hilbert",
            "--author-teams",
            "team-recursion",
            "team-set-model",
            capture_json=True,
        )
        proof_hash = freeze["canonical_proof_hash"]
        audited_payload_text = extract_audited_payload(
            proof_tex, statement_id
        ).decode("utf-8")

        critic_dir = round_dir / "04-critique" / "statements" / statement_id
        complete_report(
            critic_dir / "critic_report.tex",
            f"Critic Report for {statement_id}",
            [
                ("Audited artifact", f"Canonical proof SHA-256: \\texttt{{{proof_hash}}}."),
                ("Dependency graph", "The conclusion depends only on the two recursive defining equations."),
                ("Adversarial tests", "The substitutions, numeral conventions, quantifiers, and final equality were checked independently."),
                ("Findings", "No fatal, major, minor, or source-scope defect remains."),
                ("Consensus", "The continuity and independent critic teams accept the exact canonical hash."),
                ("Fresh review", "A separate fresh referee accepts the same hash."),
            ],
        )
        fresh_dir = critic_dir / "fresh"
        fresh_dir.mkdir(parents=True, exist_ok=True)
        complete_report(
            fresh_dir / "fresh_report.tex",
            f"Fresh Referee Report for {statement_id}",
            [
                ("Artifact", f"Canonical proof SHA-256: \\texttt{{{proof_hash}}}."),
                ("Exact theorem", exact_statement),
                ("Independent audit", "The proof was recomputed directly from the recursive definitions without consulting author consensus."),
                ("Verdict", "Accept. The exact theorem follows by the displayed two-step computation."),
            ],
        )
        verdict_path = critic_dir / "verdict.json"
        verdict = read_json(verdict_path, expected_type=dict)
        verdict.update(
            {
                "canonical_proof_hash": proof_hash,
                "consensus": "accept",
                "consensus_chair": "dp_noether",
                "fresh_critic": "accept",
                "fresh_critic_agent": "dp_turing",
                "fresh_critic_independent": True,
                "canonical_author": "dp_hilbert",
                "author_agents": ["dp_hilbert", "dp_proof_builder"],
                "author_teams": ["team-recursion", "team-set-model"],
                "critic_teams": [
                    {"name": "continuity-definition-audit", "mode": "continuity"},
                    {"name": "blind-foundations-audit", "mode": "independent"},
                ],
                "fatal_findings_open": [],
                "major_findings_open": [],
                "minor_findings_open": [],
                "source_scope_passed": True,
                "formal_requirements_passed": True,
                "source_hashes": {},
                "updated_at": utc_now(),
            }
        )
        write_json(verdict_path, verdict)
        run(
            script_dir,
            "statement_registry.py",
            "set-status",
            "--problem-dir",
            str(problem_dir),
            "--statement-id",
            statement_id,
            "--status",
            "verified",
            "--reason",
            "The frozen proof was accepted by critic consensus and an independent fresh referee.",
            "--round",
            "1",
            "--canonical-hash",
            proof_hash,
            "--proof-artifact",
            str(proof_tex),
            "--critic-artifact",
            str(critic_dir / "critic_report.tex"),
        )

        complete_report(
            round_dir / "05-synthesis" / "synthesis_report.tex",
            "Round 1 Synthesis Report",
            [
                ("Decision", "The target statement is solved and accepted for promotion."),
                ("Verified result", exact_statement),
                (
                    "Complete proof and hash binding",
                    "Statement \\texttt{" + statement_id + "} has canonical proof SHA-256 "
                    "\\texttt{" + proof_hash + "}. By definition, $1=S(0)$ and $2=S(S(0))$. "
                    "The successor recursion gives $S(0)+S(0)=S(S(0)+0)$, while the zero recursion "
                    "gives $S(0)+0=S(0)$. Therefore $1+1=S(S(0))=2$.",
                ),
                ("Portfolio", "The recursive route completed; the other independent families remain preserved in the registry."),
                ("Blocked routes", "No approach family is blocked in this smoke test."),
                ("Next step", "No further round is required for this target."),
            ],
        )
        write_json(
            round_dir / "05-synthesis" / "decisions.json",
            {
                "schema_version": 1,
                "round": 1,
                "disposition": "solved",
                "target_solved": True,
                "accepted_statement_ids": [statement_id],
                "solution_statement_id": statement_id,
                "reason": "The exact target theorem has a complete frozen proof accepted by all strict critics.",
                "root_evaluation": {
                    "evaluated_by": "Hilbert",
                    "verdict": "decisive",
                    "summary": "The round proves the exact target from the stipulated Peano recursion and passes every independent proof gate.",
                    "relation_to_original_problem": "The promoted theorem is word-for-word the requested equality under the original recursive definitions.",
                    "relation_to_current_goal": "The verified statement discharges the sole target node of the current precise goal without extra assumptions.",
                    "frontier_change": "The target dependency node is completely discharged, so no mathematical proof obligation remains.",
                    "limitations": "The result is intentionally confined to the stated Peano definitions; it makes no broader arithmetic claim.",
                },
                "diversity_exception": None,
            },
        )
        write_json(
            round_dir / "05-synthesis" / "portfolio_updates.json",
            {
                "schema_version": 1,
                "round": 1,
                "statement_updates": [{"statement_id": statement_id, "status": "verified"}],
                "family_updates": [{"family_id": "F0001", "status": "solved"}],
                "frontier_change": "The target dependency node is discharged.",
            },
        )
        (round_dir / "05-synthesis" / "next_round_brief.md").write_text(
            "# Next round brief\n\nNo next round: the target passed the strict solution gate.\n",
            encoding="utf-8",
        )
        manifest_path = round_dir / "round_manifest.json"
        manifest = read_json(manifest_path, expected_type=dict)
        manifest["phase_status"] = {
            "literature": "complete",
            "discovery": "complete",
            "conjecture": "complete",
            "proof": "complete",
            "critique": "complete",
            "synthesis": "complete",
        }
        manifest["status"] = "complete"
        manifest["updated_at"] = utc_now()
        write_json(manifest_path, manifest)

        checkpoint_one = round_dir / "logs" / "checkpoint-success.json"
        write_json(
            checkpoint_one,
            {
                "schema_version": 1,
                "proposal_id": proposal["proposal_id"],
                "round": 1,
                "milestone_assessments": [
                    {
                        "milestone": "The recursive normal form of one plus one is derived and independently checked.",
                        "status": "achieved",
                        "evidence": "The frozen proof and independently evaluated lemma both derive S(S(0)).",
                    }
                ],
                "kill_criteria_evaluation": "The kill criterion did not fire because both recursion substitutions are well typed and independently reproduced.",
                "decision": "continue",
                "resource_action": "maintain",
                "next_checkpoint_trigger": "Submit the completed canonical proof to strict critic and fresh-referee validation.",
                "reviewed_by": ["Hilbert", "dp_noether"],
            },
        )
        run(
            script_dir,
            "review_round.py",
            "--round-dir",
            str(round_dir),
            "--review-file",
            str(checkpoint_one),
        )

        run_expect_failure(
            script_dir,
            "validate_round.py",
            "--round-dir",
            str(round_dir),
            expected="must embed exactly one byte-identical complete audited payload",
        )
        complete_report(
            round_dir / "05-synthesis" / "synthesis_report.tex",
            "Round 1 Synthesis Report",
            [
                ("Decision", "The target statement is solved and accepted for promotion."),
                ("Exact complete audited proof payload", audited_payload_text),
                (
                    "Hash binding",
                    "Statement \\texttt{" + statement_id + "} has canonical proof SHA-256 \\texttt{" + proof_hash + "}.",
                ),
                ("Portfolio", "The recursive route completed; the other independent families remain preserved in the registry."),
                ("Blocked routes", "No approach family is blocked in this smoke test."),
                ("Next step", "No further round is required for this target."),
            ],
        )

        gate = run(
            script_dir,
            "validate_round.py",
            "--round-dir",
            str(round_dir),
            capture_json=True,
        )
        if gate.get("passed") is not True or gate.get("promotion_allowed") is not True:
            raise DiscoveryProofsError("strict round gate did not pass in self-test")
        synthesis_compile = next(
            (
                report
                for report in gate.get("checks", {})
                .get("phase_reports", {})
                .get("reports", [])
                if report.get("name") == "synthesis-report"
            ),
            {},
        )
        if synthesis_compile.get("fresh_build") is not True or not any(
            str(path).endswith("synthesis_report.pdf")
            for path in synthesis_compile.get("removed_preexisting_build_artifacts", [])
        ):
            raise DiscoveryProofsError("round gate did not replace the pre-existing synthesis PDF")
        promotion = run(
            script_dir,
            "promote_outputs.py",
            "--round-dir",
            str(round_dir),
            capture_json=True,
        )
        if promotion.get("next_action") != "review_checkpoint":
            raise DiscoveryProofsError("successful round did not queue checkpoint review")
        pending_state = read_json(problem_dir / "state.json", expected_type=dict)
        if pending_state.get("pending_context_compactions") != [1]:
            raise DiscoveryProofsError("successful round did not persist its pending context compaction")
        compaction_one = run(
            script_dir,
            "round_compaction.py",
            "acknowledge",
            "--round-dir",
            str(round_dir),
            "--acknowledged-by",
            "Hilbert",
            "--checkpoint-reviewed",
            capture_json=True,
        )
        if compaction_one.get("status") != "completed":
            raise DiscoveryProofsError("successful-round checkpoint was not acknowledged")

        required_outputs = [
            problem_dir / "output" / "progress-index.tex",
            problem_dir / "output" / "progress-index.pdf",
            problem_dir / "output" / "solution" / "solution.tex",
            problem_dir / "output" / "solution" / "solution.pdf",
            problem_dir / "output" / "round-syntheses" / "round-001" / "synthesis.tex",
            problem_dir / "output" / "round-syntheses" / "round-001" / "synthesis.pdf",
            problem_dir / "output" / "round-syntheses" / "round-001" / "references.bib",
            problem_dir / "output" / "round-syntheses" / "round-001" / "proof_coverage.json",
            problem_dir / "output" / "round-syntheses" / "round-001" / "provenance.json",
            problem_dir / "output" / "round-evaluations.json",
            problem_dir / "output" / "round-evaluations.md",
            problem_dir / "output" / "root-synthesis-inputs.json",
        ]
        accepted_dirs = list((problem_dir / "output" / "accepted").glob("S0001-*"))
        if len(accepted_dirs) != 1:
            raise DiscoveryProofsError("self-test did not create exactly one accepted proof capsule")
        required_outputs.extend(
            [
                accepted_dirs[0] / "proof.tex",
                accepted_dirs[0] / "proof.pdf",
                accepted_dirs[0] / "critic_report.tex",
                accepted_dirs[0] / "critic_report.pdf",
                accepted_dirs[0] / "fresh_report.tex",
                accepted_dirs[0] / "fresh_report.pdf",
                accepted_dirs[0] / "provenance.json",
            ]
        )
        missing = [str(path) for path in required_outputs if not path.is_file() or path.stat().st_size == 0]
        if missing:
            raise DiscoveryProofsError(f"self-test missing promoted outputs: {missing}")
        if sha256_file(accepted_dirs[0] / "proof.tex") != proof_hash:
            raise DiscoveryProofsError("promoted proof is not byte-identical to the frozen proof")
        if sha256_file(problem_dir / "output" / "solution" / "solution.tex") != proof_hash:
            raise DiscoveryProofsError("promoted solution is not byte-identical to the frozen target proof")
        coverage = read_json(
            problem_dir
            / "output"
            / "round-syntheses"
            / "round-001"
            / "proof_coverage.json",
            expected_type=dict,
        )
        coverage_entry = coverage.get("entries", [{}])[0]
        if (
            coverage.get("passed") is not True
            or coverage_entry.get("occurrences") != 1
            or coverage_entry.get("precise_statement_included") is not True
        ):
            raise DiscoveryProofsError("promoted round proof coverage is not exact")
        round_provenance = read_json(
            problem_dir
            / "output"
            / "round-syntheses"
            / "round-001"
            / "provenance.json",
            expected_type=dict,
        )
        round_pdf = (
            problem_dir
            / "output"
            / "round-syntheses"
            / "round-001"
            / "synthesis.pdf"
        )
        if (
            round_provenance.get("fresh_compile") is not True
            or round_provenance.get("compiled_from_tex_sha256")
            != round_provenance.get("promoted_tex_sha256")
            or round_provenance.get("compiled_pdf_sha256") != sha256_file(round_pdf)
        ):
            raise DiscoveryProofsError("round synthesis lacks a valid fresh-build attestation")
        root_inputs_after_round = read_json(
            problem_dir / "output" / "root-synthesis-inputs.json", expected_type=dict
        )
        if len(root_inputs_after_round.get("round_syntheses", [])) != 1:
            raise DiscoveryProofsError("root input manifest did not register the successful round")

        proposal_two_file = work_root / "round-two-proposal.json"
        milestone_two = "Determine whether the finite-set model changes any unresolved target dependency."
        write_json(
            proposal_two_file,
            {
                "title": "Post-solution finite-set relevance audit",
                "primary_family_id": "F0002",
                "target_statement_ids": [statement_id],
                "mechanism": "Interpret the numerals as finite von Neumann ordinals and addition as disjoint union.",
                "distinguishing_feature": "This is a set-theoretic mechanism distinct from recursive normalization.",
                "target_link": "The audit tests whether the alternative model adds any unresolved dependency after solution.",
                "round_remit": "Run a bounded relevance audit of the alternative finite-set mechanism.",
                "resource_envelope": "One minimal discovery checkpoint and no proof allocation unless novelty survives.",
                "grace_period": "One explicit mathematical relevance checkpoint before closure.",
                "first_tests": ["Compare the finite-set result with the already verified target node."],
                "falsification_tests": ["Check whether any target dependency remains undischargeable by the verified proof."],
                "kill_criteria": ["Terminate if the target node is already discharged and no new theorem is exposed."],
                "expected_artifacts": ["A durable closure review explaining redundancy or a genuinely new statement."],
                "mathematical_milestones": [milestone_two],
                "negative_result_value": "A rigorous redundancy diagnosis prevents duplicate future allocation.",
                "internal_variants": [
                    {"variant_id": "V01", "name": "ordinal model", "distinguishing_feature": "Use von Neumann ordinals.", "first_test": "Represent one and two explicitly.", "kill_test": "Stop if no new dependency appears."},
                    {"variant_id": "V02", "name": "cardinality model", "distinguishing_feature": "Use disjoint-union cardinality.", "first_test": "Compute singleton union singleton.", "kill_test": "Stop if result only repeats the solved node."},
                ],
                "literature_exposure_plan": {
                    "baseline_scope": "The verified target proof and elementary finite-set definitions.",
                    "blind_teams": ["ordinal-team"],
                    "full_literature_teams": ["cardinality-team"],
                    "release_checkpoint": "After both variants state whether a new dependency exists.",
                },
                "cross_pollination_objects": ["example"],
                "active_round_comparisons": [],
                "orchestrator": {"name": "dp_erdos", "field_match": "finite combinatorial models"},
            },
        )
        proposal_two = run(
            script_dir,
            "round_proposal.py",
            "new",
            "--problem-dir",
            str(problem_dir),
            "--proposal-file",
            str(proposal_two_file),
            capture_json=True,
        )
        for kind, agent in (("relevance", "dp_conjecture_referee"), ("novelty", "dp_approach_cartographer")):
            run(
                script_dir,
                "round_proposal.py",
                "endorse",
                "--problem-dir",
                str(problem_dir),
                "--proposal-id",
                proposal_two["proposal_id"],
                "--kind",
                kind,
                "--verdict",
                "endorse",
                "--agent",
                agent,
                "--reason",
                "The bounded audit has a distinct set-theoretic mechanism and a falsifiable relevance checkpoint.",
            )
        run(
            script_dir,
            "round_proposal.py",
            "select",
            "--problem-dir",
            str(problem_dir),
            "--proposal-id",
            proposal_two["proposal_id"],
            "--selected-by",
            "Hilbert",
            "--reason",
            "This deliberately bounded proposal tests deterministic milestone-based closure after a solved target.",
        )
        run(
            script_dir,
            "start_round.py",
            "--problem-dir",
            str(problem_dir),
            "--proposal-id",
            proposal_two["proposal_id"],
        )
        round_two = problem_dir / "rounds" / "round-002"
        checkpoint_two = round_two / "logs" / "checkpoint-close.json"
        write_json(
            checkpoint_two,
            {
                "schema_version": 1,
                "proposal_id": proposal_two["proposal_id"],
                "round": 2,
                "milestone_assessments": [
                    {"milestone": milestone_two, "status": "failed", "evidence": "The target node is already discharged by S0001, and both finite-set variants add no dependency."}
                ],
                "kill_criteria_evaluation": "The declared kill criterion fires because the finite-set computation repeats the verified equality without a new theorem.",
                "decision": "close",
                "resource_action": "terminate",
                "next_checkpoint_trigger": None,
                "reviewed_by": ["Hilbert", "dp_erdos"],
            },
        )
        run(
            script_dir,
            "review_round.py",
            "--round-dir",
            str(round_two),
            "--review-file",
            str(checkpoint_two),
        )
        closure = run(
            script_dir,
            "close_round.py",
            "--round-dir",
            str(round_two),
            "--status",
            "superseded",
            "--reason",
            "The exact target is already verified, so this duplicate route cannot change the mathematical frontier.",
            "--salvage-note",
            "The immutable round manifest is retained; no new mathematical artifact was produced.",
            "--closed-by",
            "Hilbert",
            "--grace-period-observed",
            "--checkpoint-review",
            str(checkpoint_two),
            capture_json=True,
        )
        if closure.get("next_action") != "review_checkpoint":
            raise DiscoveryProofsError("non-successful round did not queue checkpoint review")
        compaction_two = run(
            script_dir,
            "round_compaction.py",
            "acknowledge",
            "--round-dir",
            str(round_two),
            "--acknowledged-by",
            "Hilbert",
            "--checkpoint-reviewed",
            capture_json=True,
        )
        if compaction_two.get("status") != "completed":
            raise DiscoveryProofsError("non-successful-round checkpoint was not acknowledged")
        final_state = read_json(problem_dir / "state.json", expected_type=dict)
        if 2 in final_state.get("active_rounds", []):
            raise DiscoveryProofsError("closed round remains in the active-round ledger")
        if not any(
            int(entry.get("round", -1)) == 2 and entry.get("status") == "superseded"
            for entry in final_state.get("closed_rounds", [])
        ):
            raise DiscoveryProofsError("closed round is absent from the durable closure ledger")
        if final_state.get("status") != "solved":
            raise DiscoveryProofsError("closing a redundant round downgraded solved programme status")

        run(
            script_dir,
            "new_programme_synthesis.py",
            "--problem-dir",
            str(problem_dir),
            "--canonical-author",
            "Hilbert",
            "--author-team",
            "root-integration-team",
            "--author-team",
            "independent-reconstruction-team",
        )
        programme_inputs = programme_input_pairs(problem_dir)
        programme_root = problem_dir / "programme-synthesis"
        programme_tex = programme_root / "canonical" / "synthesis.tex"
        write_programme_document(
            programme_tex,
            exact_statement=exact_statement,
            statement_id=statement_id,
            audited_payload=audited_payload_text,
            inputs=programme_inputs,
        )
        write_json(
            programme_root / "canonical" / "claim_ledger.json",
            {
                "schema_version": 1,
                "canonical_synthesis_hash": None,
                "claims": [
                    {
                        "claim": "The integrated synthesis proves the exact original target one plus one equals two.",
                        "status": "proved",
                        "evidence_path": str((problem_dir / "output" / "solution" / "solution.tex").relative_to(problem_dir)),
                        "reviewed_by": ["dp_turing"],
                    }
                ],
                "updated_at": utc_now(),
            },
        )
        frozen_programme = run(
            script_dir,
            "freeze_programme_synthesis.py",
            "--problem-dir",
            str(problem_dir),
            "--target-status",
            "solved",
            capture_json=True,
        )
        synthesis_hash = frozen_programme["canonical_synthesis_hash"]
        accept_programme_synthesis(
            programme_root, synthesis_hash, frozen_programme["input_hashes"]
        )
        programme_gate = run(
            script_dir,
            "validate_programme_synthesis.py",
            "--problem-dir",
            str(problem_dir),
            capture_json=True,
        )
        if programme_gate.get("passed") is not True:
            raise DiscoveryProofsError("programme synthesis strict gate did not pass")
        programme_promotion = run(
            script_dir,
            "promote_programme_synthesis.py",
            "--problem-dir",
            str(problem_dir),
            capture_json=True,
        )
        final_state = read_json(problem_dir / "state.json", expected_type=dict)
        if final_state.get("status") != "solved_complete" or final_state.get("goal_status") != "complete":
            raise DiscoveryProofsError("programme promotion did not close the solved operational goal")
        if sha256_file(problem_dir / "output" / "synthesis" / "synthesis.tex") != synthesis_hash:
            raise DiscoveryProofsError("promoted programme synthesis differs from its frozen canonical hash")
        if not (problem_dir / "output" / "synthesis" / "proof_coverage.json").is_file():
            raise DiscoveryProofsError("promoted programme synthesis lacks proof coverage")
        programme_coverage = read_json(
            problem_dir / "output" / "synthesis" / "proof_coverage.json",
            expected_type=dict,
        )
        if not all(
            item.get("occurrences") == 1
            and item.get("precise_statement_included") is True
            for item in programme_coverage.get("entries", [])
        ):
            raise DiscoveryProofsError("programme synthesis lacks exact statement/proof coverage")
        programme_provenance = read_json(
            problem_dir / "output" / "synthesis" / "provenance.json",
            expected_type=dict,
        )
        if (
            programme_provenance.get("fresh_compile") is not True
            or programme_provenance.get("compiled_from_tex_sha256") != synthesis_hash
            or programme_provenance.get("compiled_pdf_sha256")
            != sha256_file(problem_dir / "output" / "synthesis" / "synthesis.pdf")
        ):
            raise DiscoveryProofsError("programme synthesis lacks a valid fresh-build attestation")

        initial_synthesis_hash = synthesis_hash
        decisions_path = round_dir / "05-synthesis" / "decisions.json"
        revised_decisions = read_json(decisions_path, expected_type=dict)
        revised_decisions["root_evaluation"]["summary"] = (
            "The round proves the exact target from the Peano recursion; this revised root evaluation also records that the result closes the original functional request."
        )
        write_json(decisions_path, revised_decisions)
        run(
            script_dir,
            "validate_round.py",
            "--round-dir",
            str(round_dir),
            capture_json=True,
        )
        repeated_promotion = run(
            script_dir,
            "promote_outputs.py",
            "--round-dir",
            str(round_dir),
            capture_json=True,
        )
        if repeated_promotion.get("programme_synthesis_invalidation", {}).get(
            "invalidated"
        ) is not True:
            raise DiscoveryProofsError(
                "changed successful-round evaluation did not invalidate the frozen programme synthesis"
            )
        invalidated_metadata = read_json(
            programme_root / "canonical" / "canonical.json", expected_type=dict
        )
        if invalidated_metadata.get("frozen") is not False or invalidated_metadata.get(
            "previous_synthesis_sha256"
        ) != initial_synthesis_hash:
            raise DiscoveryProofsError("programme synthesis invalidation metadata is incomplete")
        stale_output = read_json(
            problem_dir / "output" / "manifest.json", expected_type=dict
        )
        if stale_output.get("programme_synthesis", {}).get("status") != (
            "stale_due_to_new_round_inputs"
        ):
            raise DiscoveryProofsError("promoted programme synthesis was not marked stale")
        run_expect_failure(
            script_dir,
            "validate_programme_synthesis.py",
            "--problem-dir",
            str(problem_dir),
            expected="programme synthesis is not the frozen canonical hash",
        )

        refreshed_inputs = programme_input_pairs(problem_dir)
        write_programme_document(
            programme_tex,
            exact_statement=exact_statement,
            statement_id=statement_id,
            audited_payload=audited_payload_text,
            inputs=refreshed_inputs,
        )
        frozen_programme = run(
            script_dir,
            "freeze_programme_synthesis.py",
            "--problem-dir",
            str(problem_dir),
            "--target-status",
            "solved",
            capture_json=True,
        )
        synthesis_hash = frozen_programme["canonical_synthesis_hash"]
        if synthesis_hash == initial_synthesis_hash:
            raise DiscoveryProofsError("rebuilt programme synthesis did not bind the changed root inputs")
        accept_programme_synthesis(
            programme_root, synthesis_hash, frozen_programme["input_hashes"]
        )
        programme_gate = run(
            script_dir,
            "validate_programme_synthesis.py",
            "--problem-dir",
            str(problem_dir),
            capture_json=True,
        )
        if programme_gate.get("passed") is not True:
            raise DiscoveryProofsError("rebuilt programme synthesis strict gate did not pass")
        programme_promotion = run(
            script_dir,
            "promote_programme_synthesis.py",
            "--problem-dir",
            str(problem_dir),
            "--replace",
            capture_json=True,
        )
        final_state = read_json(problem_dir / "state.json", expected_type=dict)
        if (
            final_state.get("status") != "solved_complete"
            or final_state.get("goal_status") != "complete"
            or final_state.get("programme_synthesis_status") != "current"
        ):
            raise DiscoveryProofsError(
                "rebuilt programme synthesis did not restore current complete status"
            )
        if sha256_file(problem_dir / "output" / "synthesis" / "synthesis.tex") != synthesis_hash:
            raise DiscoveryProofsError("rebuilt promoted synthesis differs from its frozen hash")
        unchanged_promotion = run(
            script_dir,
            "promote_outputs.py",
            "--round-dir",
            str(round_dir),
            capture_json=True,
        )
        if unchanged_promotion.get("root_synthesis_inputs", {}).get("changed") is not False:
            raise DiscoveryProofsError("idempotent round promotion changed the root input set")
        if unchanged_promotion.get("programme_synthesis_invalidation", {}).get(
            "invalidated"
        ) is not False:
            raise DiscoveryProofsError("idempotent round promotion invalidated a current synthesis")
        final_state = read_json(problem_dir / "state.json", expected_type=dict)
        if (
            final_state.get("status") != "solved_complete"
            or final_state.get("goal_status") != "complete"
            or final_state.get("programme_synthesis_status") != "current"
        ):
            raise DiscoveryProofsError("idempotent promotion downgraded current programme state")

        result = {
            "passed": True,
            "workspace": str(problem_dir),
            "canonical_proof_hash": proof_hash,
            "gate": str(round_dir / "gate" / "gate.json"),
            "accepted_proof": str(accepted_dirs[0] / "proof.pdf"),
            "solution": str(problem_dir / "output" / "solution" / "solution.pdf"),
            "index": str(problem_dir / "output" / "progress-index.pdf"),
            "promotion": promotion,
            "closure": closure,
            "round_compactions": [compaction_one, compaction_two],
            "programme_synthesis_hash": synthesis_hash,
            "programme_promotion": programme_promotion,
            "stale_invalidation": repeated_promotion[
                "programme_synthesis_invalidation"
            ],
            "idempotent_promotion": {
                "root_inputs_changed": unchanged_promotion["root_synthesis_inputs"][
                    "changed"
                ],
                "programme_invalidated": unchanged_promotion[
                    "programme_synthesis_invalidation"
                ]["invalidated"],
            },
        }
        print(json.dumps(result, indent=2, ensure_ascii=False))
        if args.keep and temporary is not None:
            print("--keep has no effect without --work-root", file=sys.stderr)
        return 0
    except DiscoveryProofsError as exc:
        print(f"SELF-TEST FAILED: {exc}", file=sys.stderr)
        return 1
    finally:
        if temporary is not None and not args.keep:
            temporary.cleanup()


if __name__ == "__main__":
    raise SystemExit(main())
