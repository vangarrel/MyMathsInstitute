#!/usr/bin/env python3
"""Contract tests use simulated compiler reports, not evidence of Lean proofs.

Set LEAN_AUDIT_TEST_LAKE to an installed direct Lake binary to additionally run
real Lean integration tests in disposable projects. No downloads or builds of
dependencies are used. Example: python3 -m unittest discover -s scripts -v
"""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import lean_audit as audit


def compiler_output(name="Example.result", axioms=(), token="test", index=0):
    ax = (f"'{name}' depends on axioms: [{', '.join(axioms)}]" if axioms
          else f"'{name}' does not depend on any axioms")
    return "\n".join([audit.marker(token, index, "TYPE"), f"{name} : True",
                      audit.marker(token, index, "AXIOMS"), ax,
                      audit.marker(token, index, "END")]) + "\n"


class ParserTests(unittest.TestCase):
    def parse(self, output):
        return audit.parse_evidence(output, ["Example.result"], "test")[0]

    def test_no_axioms(self):
        self.assertTrue(self.parse(compiler_output())["evidence_passed"])

    def test_explicit_implicit_parameters_and_universes(self):
        output = compiler_output().replace(
            "Example.result : True",
            "@Example.result.{u_1} : {α : Sort u_1} → (x : α) → Eq x x")
        self.assertTrue(self.parse(output)["evidence_passed"])
        self.assertFalse(self.parse(output.replace("@Example.result", "@Example.other"))["evidence_passed"])

    def test_conventional_axioms(self):
        self.assertTrue(self.parse(compiler_output(axioms=sorted(audit.ALLOWED_AXIOMS)))["evidence_passed"])

    def test_transitive_imported_axiom_is_rejected(self):
        result = self.parse(compiler_output(axioms=["Imported.hiddenAssumption"]))
        self.assertEqual(result["rejected_axioms"], ["Imported.hiddenAssumption"])

    def test_transitive_imported_sorry_is_rejected(self):
        self.assertFalse(self.parse(compiler_output(axioms=["sorryAx"]))["evidence_passed"])

    def test_native_axioms_are_rejected(self):
        for name in ("Lean.trustCompiler", "Lean.ofReduceBool", "Example.result._nativeDecide_1"):
            with self.subTest(name=name):
                self.assertFalse(self.parse(compiler_output(axioms=[name]))["evidence_passed"])

    def test_absent_and_unknown_axiom_output_fail_closed(self):
        valid = compiler_output()
        for output in ("", valid.replace("'Example.result' does not depend on any axioms", ""),
                       valid.replace("does not depend on any axioms", "uses no axioms"),
                       valid + audit.marker("test", 0, "END"),
                       valid.replace("Example.result : True", "other : True")):
            with self.subTest(output=output):
                self.assertFalse(self.parse(output)["evidence_passed"])

    def test_unrecognized_names_and_malformed_lists_fail_closed(self):
        for ax in ("propext,", "propext, propext", "«hidden axiom»", "[sorryAx]"):
            self.assertFalse(self.parse(compiler_output(axioms=[ax]))["evidence_passed"])

    def test_each_requested_declaration_requires_its_own_report(self):
        output = compiler_output(name="first") + compiler_output(name="second", index=1, axioms=["sorryAx"])
        results = audit.parse_evidence(output, ["first", "second"], "test")
        self.assertTrue(results[0]["evidence_passed"])
        self.assertFalse(results[1]["evidence_passed"])
        absent = audit.parse_evidence(compiler_output(name="first"), ["first", "second"], "test")
        self.assertFalse(absent[1]["evidence_passed"])


class CollectorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="lean-audit-test-")
        self.addCleanup(self.tmp.cleanup)
        self.project = Path(self.tmp.name).resolve()
        self.source = self.project / "Main.lean"
        self.source.write_text("-- No source regex determines the result.\nimport Imported\n")
        (self.project / "lean-toolchain").write_text("leanprover/lean4:v4.34.0-rc2\n")
        (self.project / "lakefile.toml").write_text('name = "audit_test"\n')
        (self.project / "lake-manifest.json").write_text(json.dumps({
            "version": "1.2.0", "packagesDir": ".lake/packages", "packages": [],
            "name": "audit_test", "lakeDir": ".lake"}))
        self.lake = self.project / "lake"
        self.lake.write_text("simulated lake")
        self.lake.chmod(0o700)
        (self.project / "lean").write_text("simulated lean")

    def fake_run(self, argv, cwd, timeout, *, axioms=(), fail=False, change=False):
        result = {"argv": argv, "cwd": str(cwd), "timeout_seconds": timeout,
                  "returncode": 0, "stdout": "", "stderr": "", "timed_out": False}
        if argv[-1] == "--version":
            result["stdout"] = "Lean (version 4.34.0-rc2, simulated-test-only)"
        else:
            text = Path(argv[-1]).read_text()
            self.assertTrue(text.startswith(self.source.read_text()))
            token = re.search(r'LEAN_AUDIT_([a-f0-9]+)_0_TYPE', text).group(1)
            result["stdout"] = compiler_output(axioms=axioms, token=token)
            if fail:
                result.update(returncode=1, stderr="simulated compiler failure")
            if change:
                self.source.write_text("-- changed during run\n")
        return result

    def collect(self, runner=None, **kwargs):
        options = dict(project=self.project, source=self.source,
                       names=["Example.result"], output=self.project / "evidence",
                       lake=str(self.lake), timeout=5)
        options.update(kwargs)
        with patch.object(audit, "run_command", side_effect=runner or self.fake_run):
            return audit.collect(**options)

    def test_success_records_evidence_and_cleans_temp(self):
        result = self.collect()
        self.assertTrue(result["formal_evidence_passed"])
        self.assertEqual(result["theorem_alignment"], "not_assessed")
        self.assertEqual(result["acceptance"], "not_assessed")
        self.assertEqual(len(result["commands"]), 3)
        self.assertTrue((self.project / "evidence/audited_source.lean").is_file())
        self.assertEqual(list(self.project.glob("LeanAudit_*.lean")), [])
        self.assertEqual(result, json.loads((self.project / "evidence/audit.json").read_text()))

    def test_imported_bad_axiom_without_source_keyword(self):
        result = self.collect(lambda *a: self.fake_run(*a, axioms=["Imported.secret"]))
        self.assertFalse(result["formal_evidence_passed"])

    def test_compile_failure_overrides_apparently_good_report(self):
        result = self.collect(lambda *a: self.fake_run(*a, fail=True))
        self.assertFalse(result["formal_evidence_passed"])

    def test_source_change_invalidates_evidence(self):
        result = self.collect(lambda *a: self.fake_run(*a, change=True))
        self.assertFalse(result["formal_evidence_passed"])
        self.assertFalse(result["inputs_unchanged"])

    def test_no_named_declaration_fails(self):
        self.assertFalse(self.collect(names=[])["formal_evidence_passed"])

    def test_name_injection_fails_before_compiler(self):
        with patch.object(audit, "run_command") as run:
            result = audit.collect(self.project, self.source, ['x\n#eval IO.println "injected"'],
                                   self.project / "bad", str(self.lake), 5)
            self.assertFalse(result["formal_evidence_passed"])
            run.assert_not_called()

    def test_existing_output_is_never_overwritten(self):
        output = self.project / "evidence"
        output.mkdir()
        sentinel = output / "audit.json"
        sentinel.write_text("preserve this")
        with self.assertRaises(FileExistsError):
            self.collect()
        self.assertEqual(sentinel.read_text(), "preserve this")

    def test_missing_tool_is_saved_as_failure(self):
        result = self.collect(lake=str(self.project / "absent"))
        self.assertFalse(result["formal_evidence_passed"])
        self.assertEqual(result["commands"], [])

    def test_unpinned_project_fails_before_invocation(self):
        (self.project / "lean-toolchain").write_text("leanprover/lean4:nightly")
        self.assertFalse(self.collect()["formal_evidence_passed"])

    def test_missing_dependency_fails_before_invocation(self):
        manifest = {"packages": [{"type": "git", "name": "missing", "rev": "a" * 40}]}
        (self.project / "lake-manifest.json").write_text(json.dumps(manifest))
        self.assertFalse(self.collect()["formal_evidence_passed"])

    def test_timeout_and_missing_command_recorded(self):
        result = audit.run_command([sys.executable, "-c", "import time; time.sleep(10)"], self.project, .05)
        self.assertTrue(result["timed_out"])
        self.assertFalse(audit.succeeded(result))
        missing = audit.run_command([str(self.project / "absent")], self.project, 1)
        self.assertIn("error", missing)

    def test_malformed_package_record_is_reported_without_running_compiler(self):
        (self.project / "lake-manifest.json").write_text(json.dumps({"packages": [None]}))
        with patch.object(audit, "run_command") as run:
            report = audit.collect(self.project, self.source, ["Example.result"],
                                   self.project / "bad-manifest", str(self.lake), 60)
        self.assertFalse(report["formal_evidence_passed"])
        self.assertIn("Every dependency manifest entry must be an object", report["errors"])
        self.assertEqual(report, json.loads((self.project / "bad-manifest/audit.json").read_text()))
        run.assert_not_called()


@unittest.skipUnless(os.environ.get("LEAN_AUDIT_TEST_LAKE"), "Set LEAN_AUDIT_TEST_LAKE for real Lean tests")
class RealLeanTests(unittest.TestCase):
    def setUp(self):
        CollectorTests.setUp(self)
        lean = str(Path(os.environ["LEAN_AUDIT_TEST_LAKE"]).with_name("lean"))
        version = audit.run_command([lean, "--version"], self.project, 10)
        self.assertTrue(audit.succeeded(version), version)
        release = re.search(r"Lean \(version ([^, ]+)", version["stdout"]).group(1)
        (self.project / "lean-toolchain").write_text(f"leanprover/lean4:v{release}\n")

    def actual(self, text, name="Example.result"):
        self.source.write_text(text)
        return audit.collect(self.project, self.source, [name], self.project / "real-evidence",
                             os.environ["LEAN_AUDIT_TEST_LAKE"], 60)

    def test_real_valid_theorem(self):
        result = self.actual("namespace Example\ntheorem result : True := True.intro\nend Example\n")
        self.assertTrue(result["formal_evidence_passed"], result["commands"])

    def test_real_implicit_binder_with_universe(self):
        result = self.actual("universe u\ntheorem Example.result {α : Sort u} (x : α) : x = x := rfl\n")
        self.assertTrue(result["formal_evidence_passed"], result)
        self.assertIn("@Example.result", result["declarations"][0]["elaborated_type_output"])
        self.assertEqual(result["declarations"][0]["transitive_axioms"], [])

    def test_real_sorry(self):
        result = self.actual("theorem Example.result : False := by sorry\n")
        self.assertFalse(result["formal_evidence_passed"])
        self.assertIn("sorryAx", result["declarations"][0]["transitive_axioms"])

    def test_real_conventional_axiom(self):
        result = self.actual("theorem Example.result (p q : Prop) (h : p ↔ q) : p = q := propext h\n")
        self.assertTrue(result["formal_evidence_passed"], result["commands"])
        self.assertEqual(result["declarations"][0]["transitive_axioms"], ["propext"])

    def test_real_missing_declaration_and_empty_source(self):
        result = self.actual("")
        self.assertFalse(result["formal_evidence_passed"])
        self.assertFalse(result["declarations"][0]["evidence_passed"])

    def test_real_native_decide(self):
        result = self.actual("import Lean\ntheorem Example.result : (2 + 2 : Nat) = 4 := by native_decide\n")
        self.assertFalse(result["formal_evidence_passed"])
        self.assertTrue(result["declarations"][0].get("rejected_axioms"), result["commands"])

    def test_real_imported_axiom(self):
        lean = str(Path(os.environ["LEAN_AUDIT_TEST_LAKE"]).with_name("lean"))
        imported = self.project / "Imported.lean"
        imported.write_text("axiom Imported.hidden : False\ntheorem Imported.bridge : False := Imported.hidden\n"
                            "theorem Imported.admitted : False := by sorry\n")
        library = self.project / ".lake/build/lib/lean"
        library.mkdir(parents=True)
        compiled = audit.run_command([lean, "-o", str(library / "Imported.olean"), str(imported)], self.project, 60)
        self.assertTrue(audit.succeeded(compiled), compiled)
        self.source.write_text("import Imported\ntheorem Example.result : False := Imported.bridge\n"
                               "theorem Example.admitted : False := Imported.admitted\n")
        result = audit.collect(self.project, self.source, ["Example.result", "Example.admitted"],
                               self.project / "real-evidence", os.environ["LEAN_AUDIT_TEST_LAKE"], 60)
        self.assertFalse(result["formal_evidence_passed"])
        self.assertIn("Imported.hidden", result["declarations"][0]["rejected_axioms"])
        self.assertIn("sorryAx", result["declarations"][1]["rejected_axioms"])

    def test_real_stale_primary_olean_cannot_hide_changed_source(self):
        lean = str(Path(os.environ["LEAN_AUDIT_TEST_LAKE"]).with_name("lean"))
        self.source.write_text("theorem Example.result : True := True.intro\n")
        library = self.project / ".lake/build/lib/lean"
        library.mkdir(parents=True)
        compiled = audit.run_command([lean, "-o", str(library / "Main.olean"), str(self.source)], self.project, 60)
        self.assertTrue(audit.succeeded(compiled), compiled)
        result = self.actual("theorem Example.result : False := by sorry\n")
        self.assertFalse(result["formal_evidence_passed"])
        self.assertIn("False", result["declarations"][0]["elaborated_type_output"])
        self.assertIn("sorryAx", result["declarations"][0]["rejected_axioms"])


if __name__ == "__main__":
    unittest.main()
