#!/usr/bin/env python3
"""Mechanical tests for build_notes.py; not proof or Codex behavior tests."""
from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from build_notes import BuildError, build_notes, inspect_log

FIXTURE = r"""\documentclass{article}
\providecommand{\NotesMode}{handout}
\begin{document}
\section{Core}\label{sec:core}
Document mode: \NotesMode. Reference: Section~\ref{sec:core}.
\end{document}
"""


class LogTests(unittest.TestCase):
    def test_clean(self):
        result = inspect_log("Output written on driver.pdf (1 page).")
        self.assertFalse(result["undefined_references_or_citations"])
        self.assertEqual(result["overfull_boxes"], [])

    def test_unresolved_citation(self):
        result = inspect_log("LaTeX Warning: Citation `missing' on page 1 undefined on input line 4.")
        self.assertTrue(result["undefined_references_or_citations"])

    def test_duplicate(self):
        self.assertTrue(inspect_log("LaTeX Warning: Label `x' multiply defined.")["duplicate_labels"])

    def test_overfull_warning(self):
        result = inspect_log(r"Overfull \hbox (2.3pt too wide) in paragraph at lines 10--12")
        self.assertEqual(len(result["overfull_boxes"]), 1)


class SourceTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="serre-note-tests-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root / "notes.tex"
        self.source.write_text(FIXTURE, encoding="utf-8")
        self.output = self.root / "output"

    def test_missing_source(self):
        with self.assertRaisesRegex(BuildError, "not found"):
            build_notes(self.root / "absent.tex", self.output)

    def test_incompatible_source(self):
        self.source.write_text("Not the template convention", encoding="utf-8")
        with self.assertRaisesRegex(BuildError, "NotesMode"):
            build_notes(self.source, self.output)

    def test_invalid_filename(self):
        path = self.root / "bad name.tex"
        path.write_text(FIXTURE, encoding="utf-8")
        with self.assertRaisesRegex(BuildError, "filename"):
            build_notes(path, self.output)

    def test_duplicate_modes(self):
        with self.assertRaisesRegex(BuildError, "distinct modes"):
            build_notes(self.source, self.output, ("board", "board"))

    def test_missing_engine(self):
        with patch("build_notes.shutil.which", return_value=None):
            with self.assertRaisesRegex(BuildError, "unavailable"):
                build_notes(self.source, self.output)

    @unittest.skipUnless(shutil.which("pdflatex"), "pdflatex unavailable")
    def test_three_modes_and_overwrite_protection(self):
        # A parent directory containing spaces is valid; the TeX basename is simple.
        parent = self.root / "folder with spaces"
        parent.mkdir()
        source = parent / "notes.tex"
        source.write_text(FIXTURE, encoding="utf-8")
        report = build_notes(source, self.output, ("handout", "board", "lecturer"))
        self.assertEqual(set(report["modes"]), {"handout", "board", "lecturer"})
        for mode in report["modes"]:
            self.assertTrue((self.output / f"notes-{mode}.pdf").read_bytes().startswith(b"%PDF-"))
        with self.assertRaisesRegex(BuildError, "overwrite"):
            build_notes(source, self.output)
        build_notes(source, self.output, ("board",), force=True)

    @unittest.skipUnless(shutil.which("pdflatex"), "pdflatex unavailable")
    def test_unresolved_reference_is_rejected(self):
        self.source.write_text(FIXTURE.replace("ref{sec:core}", "ref{missing}"), encoding="utf-8")
        with self.assertRaisesRegex(BuildError, "unresolved"):
            build_notes(self.source, self.output, ("board",))
        self.assertFalse((self.output / "notes-board.pdf").exists())

    @unittest.skipUnless(shutil.which("pdflatex"), "pdflatex unavailable")
    def test_tex_error_is_rejected(self):
        self.source.write_text(FIXTURE.replace("Document mode:", r"\UnknownControl Document mode:"), encoding="utf-8")
        with self.assertRaisesRegex(BuildError, "TeX failed"):
            build_notes(self.source, self.output, ("board",))


class TemplateTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("pdflatex"), "pdflatex unavailable")
    def test_actual_template_builds_three_modes(self):
        template = Path(__file__).resolve().parents[1] / "assets" / "lecture-template.tex"
        with tempfile.TemporaryDirectory(prefix="serre-template-tests-") as temporary:
            output = Path(temporary)
            report = build_notes(template, output, ("handout", "board", "lecturer"))
            for mode in report["modes"]:
                self.assertEqual(report["modes"][mode]["status"], "compiled")

    @unittest.skipUnless(shutil.which("pdflatex") and shutil.which("pdftotext"),
                         "pdflatex or pdftotext unavailable")
    def test_actual_template_content_isolation(self):
        template = Path(__file__).resolve().parents[1] / "assets" / "lecture-template.tex"
        with tempfile.TemporaryDirectory(prefix="serre-mode-tests-") as temporary:
            output = Path(temporary)
            report = build_notes(template, output, ("handout", "board", "lecturer"))
            texts = {}
            for mode, result in report["modes"].items():
                extracted = subprocess.run(
                    [shutil.which("pdftotext"), "-layout", result["pdf"], "-"],
                    check=True, capture_output=True, text=True, timeout=30,
                ).stdout
                texts[mode] = " ".join(extracted.split())
                self.assertIn("Theorem 1.1", texts[mode])
                self.assertIn("Maschke, complement form", texts[mode])
                self.assertIn("Why the characteristic matters", texts[mode])
            for mode in ("handout", "lecturer"):
                self.assertIn("Oral comment.", texts[mode])
                self.assertIn("A projection onto a subspace", texts[mode])
                self.assertIn("Appendix A", texts[mode])
            self.assertNotIn("Oral comment.", texts["board"])
            self.assertNotIn("A projection onto a subspace", texts["board"])
            self.assertNotIn("Appendix A", texts["board"])
            self.assertIn("the supplementary handout", texts["board"])
            self.assertIn("Delivery cue.", texts["lecturer"])
            self.assertNotIn("Delivery cue.", texts["board"])
            self.assertNotIn("Delivery cue.", texts["handout"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
