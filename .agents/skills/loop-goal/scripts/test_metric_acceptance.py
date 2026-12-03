"""Regression tests for local-progress metric acceptance (standard library only)."""
import json
import tempfile
import unittest
from pathlib import Path

from _common import REQUIRED_LOOP_DIRS, REQUIRED_LOOP_FILES, write_simple_yaml
from metric_acceptance import contract_guardrails, metric_acceptance_errors
from validate_autoresearch_loop import validate_loop


class MetricAcceptanceTests(unittest.TestCase):
    def test_guardrail_pass_cannot_replace_direct_progress(self):
        errors = metric_acceptance_errors({
            "direct_metrics": [{"name": "objective", "passed": False}],
            "guardrail_metrics": [{"name": "validity", "passed": True}],
        }, ["validity"])
        self.assertTrue(any("direct metric" in error for error in errors))

    def test_failed_or_unknown_guard_blocks_progress(self):
        for status in (False, None, "true"):
            with self.subTest(status=status):
                self.assertTrue(metric_acceptance_errors({
                    "direct_metrics": [{"name": "improvement", "passed": True}],
                    "guardrail_metrics": [{"name": "validity", "passed": status}],
                }, ["validity"]))

    def test_partial_direct_progress_is_allowed(self):
        self.assertEqual([], metric_acceptance_errors({
            "direct_metrics": [
                {"name": "bounded improvement", "passed": True},
                {"name": "final objective", "passed": False},
            ],
            "guardrail_metrics": [{"name": "validity", "passed": True}],
        }, ["validity"]))

    def test_missing_contract_guardrail_is_rejected(self):
        self.assertTrue(metric_acceptance_errors({
            "direct_metrics": [{"name": "improvement", "passed": True}],
        }, ["validity"]))

    def test_legacy_groups_preserve_guard_semantics(self):
        self.assertEqual([], metric_acceptance_errors({
            "metrics": [{"name": "improvement", "passed": True}],
            "guardrails": [{"name": "validity", "passed": True}],
        }, ["validity"]))
        self.assertTrue(metric_acceptance_errors({
            "metrics": [{"name": "improvement", "passed": True}],
            "guardrails": [{"name": "validity", "passed": False}],
        }, ["validity"]))

    def test_later_pass_does_not_hide_failed_guardrail(self):
        self.assertTrue(metric_acceptance_errors({
            "direct_metrics": [{"name": "improvement", "passed": True}],
            "guardrail_metrics": [
                {"name": "validity", "passed": False},
                {"name": "validity", "passed": True},
            ],
        }, ["validity"]))

    def test_malformed_groups_fail_closed(self):
        for malformed in (None, {}, ["bad record"]):
            with self.subTest(malformed=malformed):
                self.assertTrue(metric_acceptance_errors({
                    "direct_metrics": [{"name": "improvement", "passed": True}],
                    "guardrails": malformed,
                }, []))

    def test_generated_contract_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "contract.yaml"
            for guards in ([], ["validity", 'domain: "all"', r"x\y"]):
                with self.subTest(guards=guards):
                    write_simple_yaml(path, {"goal": "partial progress", "guardrail_metrics": guards,
                                             "success_conditions": ["eventual target"]})
                    self.assertEqual(guards, contract_guardrails(path))

    def test_unsupported_contract_declarations_fail_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "contract.yaml"
            for text in ("guardrail_metrics:\n  - name: validity\n",
                         "guardrail_metrics: &guards []\n",
                         "guardrail_metrics: []\nguardrail_metrics: []\n"):
                with self.subTest(text=text):
                    path.write_text(text)
                    with self.assertRaises(ValueError):
                        contract_guardrails(path)

    def test_full_validator_uses_contract_and_direct_guard_checks(self):
        with tempfile.TemporaryDirectory() as directory:
            loop = Path(directory)
            for name in REQUIRED_LOOP_FILES:
                (loop / name).write_text("")
            for name in REQUIRED_LOOP_DIRS:
                (loop / name).mkdir()
            (loop / "_progress").write_text("progress")
            (loop / "manifest.json").write_text(json.dumps({
                "loop_number": 1, "verdict": "accept", "verification_status": "pass",
                "run_scale": "theory", "full_run_required": True,
            }))
            (loop / "reviewer_log.md").write_text("Status: PASS\n")
            (loop / "verification.md").write_text("Status: PASS\n")
            (loop / "evidence_ledger.csv").write_text("status,source\nsupported,proof.tex\n")
            write_simple_yaml(loop / "goal_contract_snapshot.yaml", {"guardrail_metrics": ["validity"]})
            metrics = {"direct_metrics": [{"name": "progress", "passed": True}],
                       "guardrail_metrics": []}
            (loop / "metrics.json").write_text(json.dumps(metrics))
            ok, errors = validate_loop(loop)
            self.assertFalse(ok)
            self.assertTrue(any("no recorded result" in error for error in errors))
            metrics["guardrail_metrics"] = [{"name": "validity", "passed": False}]
            (loop / "metrics.json").write_text(json.dumps(metrics))
            self.assertFalse(validate_loop(loop)[0])
            metrics["guardrail_metrics"][0]["passed"] = True
            metrics["direct_metrics"].append({"name": "final goal", "passed": False})
            (loop / "metrics.json").write_text(json.dumps(metrics))
            self.assertTrue(validate_loop(loop)[0], validate_loop(loop)[1])


if __name__ == "__main__":
    unittest.main()
