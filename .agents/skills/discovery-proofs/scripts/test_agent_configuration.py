#!/usr/bin/env python3
"""Validate inherited configurations and optional overrides without fixed model tiers."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

class AgentConfigurationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='skill-agent-config-')
        self.addCleanup(self.temp.cleanup)
        self.skill=Path(self.temp.name)/'discovery-proofs'
        shutil.copytree(Path(__file__).resolve().parents[1],self.skill,ignore=shutil.ignore_patterns('__pycache__'))
        self.agent=self.skill/'assets/codex-agents/dp-proof-builder.toml'
    def validate(self):
        env=os.environ.copy();env['PYTHONDONTWRITEBYTECODE']='1'
        return subprocess.run([sys.executable,'-B',str(self.skill/'scripts/validate_skill.py'),str(self.skill)],capture_output=True,text=True,env=env)
    def test_defaults_inherit(self):
        r=self.validate();self.assertEqual(r.returncode,0,r.stderr)
        result=json.loads(r.stdout);self.assertEqual(result['models'],[]);self.assertEqual(result['inherited_agents'],31)
    def test_mixed_inherited_and_supported_override(self):
        self.agent.write_text('model = "gpt-5.6-sol"\nmodel_reasoning_effort = "max"\n'+self.agent.read_text())
        r=self.validate();self.assertEqual(r.returncode,0,r.stderr)
        result=json.loads(r.stdout);self.assertEqual(result['models'],['gpt-5.6-sol']);self.assertEqual(result['inherited_agents'],30)
    def test_empty_model_override_rejected(self):
        self.agent.write_text('model = ""\n'+self.agent.read_text())
        r=self.validate();self.assertNotEqual(r.returncode,0);self.assertIn('nonempty string',r.stderr)
    def test_nonstring_reasoning_override_rejected(self):
        self.agent.write_text('model_reasoning_effort = 3\n'+self.agent.read_text())
        r=self.validate();self.assertNotEqual(r.returncode,0);self.assertIn('reasoning override',r.stderr)

if __name__=='__main__':unittest.main(verbosity=2)
