"""Regression tests for formal evidence and claim-map alignment gate."""
import hashlib
import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from validate_round import validate_lean


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


class LeanGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.task = self.root/'critic'/'lean'/'task-01'
        self.task.mkdir(parents=True)
        (self.root/'answer.tex').write_text('Exact current theorem and proof')
        (self.task/'Main.lean').write_text('theorem audited : True := True.intro\n')
        (self.task/'lakefile.toml').write_text('name = "audit"\n')
        self.mapping = {'natural_claim_id':'C1', 'natural_statement':'True',
                        'lean_declaration':'audited', 'lean_file':'Main.lean',
                        'assumption_mapping':[], 'coverage':'exact',
                        'uses_axioms_or_sorry':False,
                        'canonical_proof_sha256':digest(self.root/'answer.tex'),
                        'lean_source_sha256':digest(self.task/'Main.lean'),
                        'alignment_review':'alignment_review.json'}
        self.review = {'reviewer':'independent-reviewer','formalizer':'author',
                       'verdict':'accept','coverage':'exact','reason':'Exact proposition and hypotheses match.',
                       'canonical_proof_sha256':self.mapping['canonical_proof_sha256'],
                       'lean_source_sha256':self.mapping['lean_source_sha256']}
        self.save()

    def save(self):
        (self.task/'claim_map.json').write_text(json.dumps(self.mapping))
        self.review['claim_map_sha256']=digest(self.task/'claim_map.json')
        (self.task/'alignment_review.json').write_text(json.dumps(self.review))

    def gate(self, mechanical=True):
        with patch('validate_round.collect_lean_audit',return_value={
                'formal_evidence_passed':mechanical,'errors':[]}) as mocked:
            result=validate_lean(self.root,{'lean':{'required_for_acceptance':True}},60)
        return result,mocked.call_count

    @unittest.skipUnless(os.environ.get('LEAN_AUDIT_TEST_LAKE'), 'Set LEAN_AUDIT_TEST_LAKE for real compiler integration')
    def test_real_compiler_through_gate(self):
        lean = str(Path(os.environ['LEAN_AUDIT_TEST_LAKE']).with_name('lean'))
        version = subprocess.run([lean, '--version'], capture_output=True, text=True, check=True, timeout=10)
        release = re.search(r'Lean \(version ([^, ]+)', version.stdout).group(1)
        (self.task/'lean-toolchain').write_text(f'leanprover/lean4:v{release}\n')
        (self.task/'lake-manifest.json').write_text(json.dumps({'version':'1.1.0', 'packages':[], 'name':'audit', 'lakeDir':'.lake', 'packagesDir':'.lake/packages'}))
        self.mapping['lake_executable']=os.environ['LEAN_AUDIT_TEST_LAKE']
        self.save()
        result=validate_lean(self.root,{'lean':{'required_for_acceptance':True}},60)
        self.assertTrue(result['gate_passed'], result)

    def test_bound_review_and_mechanical_evidence_pass(self):
        result,calls=self.gate()
        self.assertTrue(result['gate_passed'],result)
        self.assertEqual(calls,1)

    def test_failed_mechanical_evidence_rejected(self):
        self.assertFalse(self.gate(False)[0]['gate_passed'])

    def test_bare_coverage_label_rejected_before_compiler(self):
        self.mapping={'coverage':'exact'}
        self.save()
        result,calls=self.gate()
        self.assertFalse(result['gate_passed'])
        self.assertEqual(calls,0)

    def test_stale_source_and_canonical_proof_rejected(self):
        for target in (self.root/'answer.tex',self.task/'Main.lean'):
            original=target.read_text()
            target.write_text(original+' changed')
            self.assertFalse(self.gate()[0]['gate_passed'])
            target.write_text(original)

    def test_stale_map_review_rejected(self):
        self.mapping['natural_statement']='An altered claim'
        (self.task/'claim_map.json').write_text(json.dumps(self.mapping))
        self.assertFalse(self.gate()[0]['gate_passed'])

    def test_self_review_rejected(self):
        self.review['reviewer']='author'
        self.save()
        self.assertFalse(self.gate()[0]['gate_passed'])

    def test_stronger_requires_implication(self):
        self.mapping['coverage']=self.review['coverage']='stronger'
        self.save()
        self.assertFalse(self.gate()[0]['gate_passed'])
        self.review['implication']='A separately checked implication to the named natural claim.'
        self.save()
        self.assertTrue(self.gate()[0]['gate_passed'])

    def test_absent_required_task_rejected(self):
        (self.task/'Main.lean').unlink()
        (self.task/'claim_map.json').unlink()
        self.assertFalse(self.gate()[0]['gate_passed'])

    def test_unmapped_source_and_invalid_map_rejected(self):
        (self.task/'claim_map.json').unlink()
        self.assertFalse(self.gate()[0]['gate_passed'])
        (self.task/'claim_map.json').write_text('[]')
        self.assertFalse(self.gate()[0]['gate_passed'])


if __name__=='__main__':
    unittest.main()
