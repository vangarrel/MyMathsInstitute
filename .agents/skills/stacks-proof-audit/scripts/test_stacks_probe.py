"""Candidate-retrieval tests; no Lean execution or theorem certification."""
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

import stacks_probe


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def file(self, name, text='@[stacks 02LS "clause"]\ntheorem fixture : True := True.intro\n'):
        path = self.root/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def test_explicit_mathlib_root_is_searched(self):
        self.file('Mathlib/AlgebraicGeometry/Fixture.lean')
        result=stacks_probe.tag_candidates(self.root,'02LS',50)
        self.assertEqual(result['candidate_count'],1)
        self.assertEqual(result['candidates'][0]['tier'],'Mathlib')
        self.assertEqual(result['candidates'][0]['path'],'Mathlib/AlgebraicGeometry/Fixture.lean')

    def test_stacks_tiers_and_root_are_preserved(self):
        for p in ['StacksCore/A.lean','StacksFrontier/B.lean','Root.lean']:self.file(p)
        result=stacks_probe.tag_candidates(self.root,'02LS',50)
        self.assertEqual({x['tier'] for x in result['candidates']},{'StacksCore','StacksFrontier','project_root'})

    def test_nested_dependencies_are_not_silently_searched(self):
        self.file('.lake/packages/mathlib/Mathlib/Fixture.lean')
        result=stacks_probe.tag_candidates(self.root,'02LS',50)
        self.assertEqual(result['candidate_count'],0)
        selected=stacks_probe.tag_candidates(self.root/'.lake/packages/mathlib','02LS',50)
        self.assertEqual(selected['candidate_count'],1)

    def test_truncation_keeps_total_count(self):
        self.file('Mathlib/A.lean');self.file('Mathlib/B.lean')
        result=stacks_probe.tag_candidates(self.root,'02LS',1)
        self.assertEqual(result['candidate_count'],2)
        self.assertEqual(len(result['candidates']),1)
        self.assertTrue(result['truncated'])

    @unittest.skipUnless(shutil.which('rg'),'rg backend is optional')
    def test_python_and_rg_backends_agree(self):
        self.file('Mathlib/A.lean');self.file('StacksCore/B.lean','add_to_stacks "02LS" fixture\n')
        actual=stacks_probe.tag_candidates(self.root,'02LS',50)
        with patch.object(stacks_probe.shutil,'which',return_value=None):
            fallback=stacks_probe.tag_candidates(self.root,'02LS',50)
        self.assertEqual(actual['candidates'],fallback['candidates'])
        self.assertEqual(actual['candidate_count'],fallback['candidate_count'])


if __name__=='__main__':unittest.main(verbosity=2)
