"""Regression tests using temporary certificate fixtures, without Lean or network."""
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from formal_binding import REQUIRED_KINDS, validate_formal_binding


class FormalBindingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.proof_hash = "a" * 64
        self.summary = {"statement_id": "S0001", "canonical_proof_hash": self.proof_hash,
                        "passed": True, "coverage": "exact", "formal_author": "FormalAuthor",
                        "artifacts": []}
        for kind in sorted(REQUIRED_KINDS - {"alignment_review"}):
            self.artifact(kind, (kind + " fixture\n").encode())
        hashes = {entry["kind"]: entry["sha256"] for entry in self.summary["artifacts"]}
        self.review = {"reviewer": "IndependentReviewer", "statement_id": "S0001",
                       "canonical_proof_hash": self.proof_hash, "verdict": "accept", "coverage": "exact",
                       "formal_source_sha256": hashes["formal_source"], "claim_map_sha256": hashes["claim_map"]}
        self.save_review()

    def artifact(self, kind, data):
        path = self.root / (kind + ".txt")
        path.write_bytes(data)
        self.summary["artifacts"] = [x for x in self.summary["artifacts"] if x["kind"] != kind]
        self.summary["artifacts"].append({"kind": kind, "path": path.name,
                                          "sha256": hashlib.sha256(data).hexdigest()})

    def save_review(self):
        self.artifact("alignment_review", json.dumps(self.review).encode())

    def check(self):
        (self.root / "summary.json").write_text(json.dumps(self.summary))
        return validate_formal_binding(self.root, "summary.json", "S0001", self.proof_hash, "ProofAuthor")

    def test_valid_exact_binding(self):
        self.assertTrue(self.check()["passed"], self.check())

    def test_legacy_bare_summary_is_rejected(self):
        self.summary = {"passed": True, "coverage": "exact"}
        self.assertFalse(self.check()["passed"])

    def test_wrong_statement_or_proof_is_rejected(self):
        for key, value in (("statement_id", "S0002"), ("canonical_proof_hash", "b" * 64)):
            with self.subTest(key=key):
                old = self.summary[key]
                self.summary[key] = value
                self.assertFalse(self.check()["passed"])
                self.summary[key] = old

    def test_each_required_artifact_is_required(self):
        original = copy.deepcopy(self.summary["artifacts"])
        for kind in REQUIRED_KINDS:
            with self.subTest(kind=kind):
                self.summary["artifacts"] = [x for x in original if x["kind"] != kind]
                self.assertFalse(self.check()["passed"])
        self.summary["artifacts"] = original

    def test_mutated_artifact_invalidates_binding(self):
        (self.root / "formal_source.txt").write_text("modified source")
        self.assertFalse(self.check()["passed"])

    def test_missing_file_and_path_escape_are_rejected(self):
        record = self.summary["artifacts"][0]
        for value in ("absent.txt", "../escape.txt", 42):
            with self.subTest(value=value):
                record["path"] = value
                self.assertFalse(self.check()["passed"])

    def test_symlink_escape_is_rejected(self):
        with tempfile.TemporaryDirectory() as outside:
            target = Path(outside) / "outside.txt"
            target.write_text("outside")
            (self.root / "escape").symlink_to(target)
            self.summary["artifacts"][0]["path"] = "escape"
            self.assertFalse(self.check()["passed"])

    def test_alignment_cannot_be_self_authored(self):
        for reviewer in ("FormalAuthor", "ProofAuthor", "", None):
            with self.subTest(reviewer=reviewer):
                self.review["reviewer"] = reviewer
                self.save_review()
                self.assertFalse(self.check()["passed"])

    def test_alignment_must_bind_both_sources_and_claim(self):
        for key in ("formal_source_sha256", "claim_map_sha256", "statement_id", "canonical_proof_hash"):
            with self.subTest(key=key):
                old = self.review[key]
                self.review[key] = "wrong"
                self.save_review()
                self.assertFalse(self.check()["passed"])
                self.review[key] = old

    def test_stronger_requires_implication_and_accepting_review(self):
        self.summary["coverage"] = self.review["coverage"] = "stronger"
        self.save_review()
        self.assertFalse(self.check()["passed"])
        self.review["stronger_implication"] = "The formal conclusion includes the exact natural conclusion as a conjunct."
        self.save_review()
        self.assertTrue(self.check()["passed"], self.check())
        self.review["verdict"] = "reject"
        self.save_review()
        self.assertFalse(self.check()["passed"])

    def test_malformed_summary_and_review_do_not_crash(self):
        for text in ("{broken", "[]", "null"):
            with self.subTest(summary=text):
                (self.root / "summary.json").write_text(text)
                result = validate_formal_binding(self.root, "summary.json", "S0001", self.proof_hash, "ProofAuthor")
                self.assertFalse(result["passed"])
            with self.subTest(review=text):
                self.artifact("alignment_review", text.encode())
                self.assertFalse(self.check()["passed"])

    def test_wrong_types_and_duplicate_artifacts_fail_closed(self):
        self.summary["artifacts"].append(copy.deepcopy(self.summary["artifacts"][0]))
        self.assertFalse(self.check()["passed"])
        for value in ({}, None, [None]):
            with self.subTest(value=value):
                self.summary["artifacts"] = value
                self.assertFalse(self.check()["passed"])


if __name__ == "__main__":
    unittest.main()
