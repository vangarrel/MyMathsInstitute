#!/usr/bin/env python3
"""Regression tests for honest checkpoint review and legacy handoff integrity."""
from __future__ import annotations
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from _common import DiscoveryProofsError, read_json, write_json, sha256_file
from round_compaction import prepare_round_compaction, acknowledge_round_compaction
from validate_round import validate_diversity

SCRIPTS = Path(__file__).resolve().parent

class CheckpointTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='checkpoint-regression-')
        self.addCleanup(self.tmp.cleanup)
        self.problem = Path(self.tmp.name).resolve()
        self.round = self.problem/'rounds/round-001'
        self.round.mkdir(parents=True)
        (self.problem/'contract').mkdir()
        (self.problem/'problem.md').write_text('Prove the exact target.\n')
        (self.problem/'contract/GOAL.md').write_text('Exact current mathematical goal.\n')
        write_json(self.round/'round_manifest.json', {'round':1,'status':'closed','closure_reason':'Unresolved exact obligation.'})
        write_json(self.problem/'state.json', {'problem_id':'fixture','title':'Checkpoint fixture','profile':'focused','current_round':1,'problem_source':'problem.md','root_agent':{'working_name':'root'},'active_rounds':[], 'pending_context_compactions':[]})
        self.record = prepare_round_compaction(self.problem,self.round,closure_kind='non_successful')

    def ack(self, **kwargs):
        return acknowledge_round_compaction(self.problem,self.round,acknowledged_by='root',**kwargs)

    def acknowledgement(self, record):
        return read_json(self.problem/record['acknowledgement'],expected_type=dict)

    def pending(self):
        return read_json(self.problem/'state.json',expected_type=dict)['pending_context_compactions']

    def make_legacy(self):
        # Construct a version-1 fixture; production code never rewrites frozen handoffs.
        manifest=read_json(self.round/'round_manifest.json',expected_type=dict)
        record=manifest['context_compaction']
        payload=read_json(self.problem/record['handoff_json'],expected_type=dict)
        payload['schema_version']=1
        payload['interactive_command']={'command':'/compact','requires_confirmation':True}
        write_json(self.problem/record['handoff_json'],payload)
        (self.problem/record['handoff_markdown']).write_text('# Historical handoff\nRequired interactive command: /compact\n')
        record.update(status='awaiting_interactive_compaction',requires_interactive_confirmation=True)
        for key in ['checkpoint_protocol_version','next_action']: record.pop(key,None)
        for key in ['handoff_json','handoff_markdown']:record[key+'_sha256']=sha256_file(self.problem/record[key])
        write_json(self.round/'round_manifest.json',manifest)
        state=read_json(self.problem/'state.json',expected_type=dict);state['context_compactions']=[record];write_json(self.problem/'state.json',state)
        self.record=record

    def test_prepare_requires_review_not_host_compaction(self):
        self.assertEqual(self.record['status'],'awaiting_checkpoint_review')
        self.assertEqual(self.record['next_action'],'review_checkpoint')
        self.assertFalse(self.record['requires_interactive_confirmation'])
        self.assertEqual(self.pending(),[1])

    def test_review_without_host_event_completes_honestly(self):
        result=self.ack(checkpoint_review_confirmed=True);ack=self.acknowledgement(result)
        self.assertEqual(self.pending(),[])
        self.assertEqual(ack['completion_mode'],'checkpoint_review_only')
        self.assertIsNone(ack['command'])
        self.assertIs(ack['interactive_command_confirmed'],False)
        self.assertEqual(ack['attestation_kind'],'operator_attestation')
        self.assertTrue(ack['artifact_review'])

    def test_no_attestation_does_not_clear_gate(self):
        with self.assertRaisesRegex(DiscoveryProofsError,'requires checkpoint review'):self.ack()
        self.assertEqual(self.pending(),[1])

    def test_actual_compaction_remains_optional_explicit_attestation(self):
        result=self.ack(interactive_command_confirmed=True);ack=self.acknowledgement(result)
        self.assertTrue(ack['interactive_command_confirmed'])
        self.assertEqual(ack['command'],'/compact')
        self.assertEqual(ack['completion_mode'],'interactive_compaction_confirmed')

    def test_legacy_review_preserves_frozen_handoffs(self):
        self.make_legacy()
        before={key:(self.problem/self.record[key]).read_bytes() for key in ['handoff_json','handoff_markdown']}
        result=self.ack(checkpoint_review_confirmed=True);ack=self.acknowledgement(result)
        self.assertEqual(ack['prior_prepared_status'],'awaiting_interactive_compaction')
        self.assertFalse(ack['interactive_command_confirmed'])
        for key,data in before.items():self.assertEqual((self.problem/self.record[key]).read_bytes(),data)
        self.assertEqual(self.pending(),[])

    def test_legacy_interactive_flag_still_supported(self):
        self.make_legacy()
        self.assertTrue(self.acknowledgement(self.ack(interactive_command_confirmed=True))['interactive_command_confirmed'])

    def test_changed_json_handoff_rejected(self):
        (self.problem/self.record['handoff_json']).write_text('{}')
        with self.assertRaisesRegex(DiscoveryProofsError,'missing or changed'):self.ack(checkpoint_review_confirmed=True)
        self.assertEqual(self.pending(),[1])

    def test_changed_markdown_handoff_rejected(self):
        (self.problem/self.record['handoff_markdown']).write_text('Changed')
        with self.assertRaisesRegex(DiscoveryProofsError,'missing or changed'):self.ack(checkpoint_review_confirmed=True)

    def test_changed_immutable_goal_rejected_for_both_paths(self):
        (self.problem/'contract/GOAL.md').write_text('Different goal')
        for flag in ['checkpoint_review_confirmed','interactive_command_confirmed']:
            with self.subTest(flag=flag),self.assertRaisesRegex(DiscoveryProofsError,'immutable handoff artifact changed'):self.ack(**{flag:True})
        self.assertEqual(self.pending(),[1])

    def test_legacy_changed_source_rejected(self):
        self.make_legacy();(self.problem/'problem.md').write_text('Different source')
        with self.assertRaisesRegex(DiscoveryProofsError,'immutable handoff artifact changed'):self.ack(checkpoint_review_confirmed=True)

    def test_wrong_root_rejected(self):
        with self.assertRaisesRegex(DiscoveryProofsError,'configured root'):
            acknowledge_round_compaction(self.problem,self.round,acknowledged_by='worker',checkpoint_review_confirmed=True)
        self.assertEqual(self.pending(),[1])

    def test_other_pending_rounds_preserved(self):
        state=read_json(self.problem/'state.json',expected_type=dict);state['pending_context_compactions']=[1,2];write_json(self.problem/'state.json',state)
        self.ack(checkpoint_review_confirmed=True);self.assertEqual(self.pending(),[2])

    def test_completed_record_idempotent_without_inventing_later_event(self):
        result=self.ack(checkpoint_review_confirmed=True);before=(self.problem/result['acknowledgement']).read_bytes()
        again=self.ack(interactive_command_confirmed=True)
        self.assertEqual(again,result)
        self.assertEqual((self.problem/result['acknowledgement']).read_bytes(),before)
        self.assertFalse(again['interactive_command_confirmed'])

    def test_tampered_completed_acknowledgement_rejected(self):
        result=self.ack(checkpoint_review_confirmed=True)
        (self.problem/result['acknowledgement']).write_text('{}')
        with self.assertRaisesRegex(DiscoveryProofsError,'acknowledgement is missing or changed'):self.ack(checkpoint_review_confirmed=True)

    def test_existing_uncommitted_acknowledgement_not_overwritten(self):
        ackpath=(self.problem/self.record['handoff_json']).parent/'acknowledgement.json'
        ackpath.write_text('Evidence from interrupted write')
        with self.assertRaisesRegex(DiscoveryProofsError,'already exists'):self.ack(checkpoint_review_confirmed=True)
        self.assertEqual(ackpath.read_text(),'Evidence from interrupted write')

    def test_pending_gate_blocks_new_work(self):
        for script,extra in [('start_round.py',['--proposal-id','RP0001']),('new_programme_synthesis.py',['--canonical-author','root','--author-team','independent-team'])]:
            with self.subTest(script=script):
                result=subprocess.run([sys.executable,'-B',str(SCRIPTS/script),'--problem-dir',str(self.problem),*extra],capture_output=True,text=True)
                self.assertNotEqual(result.returncode,0)
                self.assertIn('checkpoint',result.stderr)

    def test_cli_review_path(self):
        result=subprocess.run([sys.executable,'-B',str(SCRIPTS/'round_compaction.py'),'acknowledge','--round-dir',str(self.round),'--acknowledged-by','root','--checkpoint-reviewed'],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(json.loads(result.stdout)['completion_mode'],'checkpoint_review_only')

    def test_prepare_is_idempotent(self):
        again=prepare_round_compaction(self.problem,self.round,closure_kind='non_successful')
        self.assertEqual(again,self.record)

    def test_mutable_frontier_change_recorded_without_faking_identity(self):
        # Start a separate round whose prepared bundle includes a mutable frontier.
        frontier=self.problem/'portfolio/frontier.md';frontier.parent.mkdir();frontier.write_text('Initial frontier')
        second=self.problem/'rounds/round-002';second.mkdir()
        write_json(second/'round_manifest.json',{'round':2,'status':'closed'})
        prepare_round_compaction(self.problem,second,closure_kind='non_successful')
        frontier.write_text('Reconciled frontier after another active round')
        result=acknowledge_round_compaction(self.problem,second,acknowledged_by='root',checkpoint_review_confirmed=True)
        ack=self.acknowledgement(result)
        entry=next(x for x in ack['artifact_review'] if x['path']=='portfolio/frontier.md')
        self.assertTrue(entry['changed']);self.assertEqual(entry['current_sha256'],sha256_file(frontier))

class AdaptiveAllocationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='allocation-regression-');self.addCleanup(self.tmp.cleanup)
        self.problem=Path(self.tmp.name).resolve();(self.problem/'portfolio').mkdir()
        write_json(self.problem/'portfolio/round_proposals.json',{'proposals':[{'proposal_id':'RP1','status':'launched','launched_round':1,'proposal_sha256':'fixture'}]})
        write_json(self.problem/'portfolio/cross_pollination_registry.json',{'packets':[]})
        allocations=[]
        for i,role in enumerate(['domain expert','counterexample hunter'],1):
            filename=f'assignment-{i}.md';(self.problem/filename).write_text('Independent mathematical task')
            allocations.append({'phase':'discovery','family_id':'F1','variant_id':f'V{i}','blind_to_other_current_round_teams':True,'assignment_path':filename,'role':role,'allocation_id':f'A{i}'})
        self.manifest={'round':1,'allocation_policy':'adaptive-v1','round_granularity':'one_primary_mechanism_with_internal_variants','primary_family_id':'F1','internal_variants':[{'variant_id':'V1'},{'variant_id':'V2'}],'allocations':allocations,'blind_discovery':True,'literature_exposure_plan':{'blind_teams':['A1'],'full_literature_teams':['A2'],'release_checkpoint':'after first artifacts'},'proposal_id':'RP1','proposal_sha256':'fixture'}
    def check(self):return validate_diversity(self.problem,self.manifest,{}, {}, {})
    def test_two_distinct_adaptive_tasks_need_no_jester(self):self.assertTrue(self.check()['passed'],self.check())
    def test_legacy_policy_keeps_existing_minimum(self):
        self.manifest.pop('allocation_policy');errors=self.check()['errors'];self.assertTrue(any('four' in x or '4 independent' in x for x in errors));self.assertTrue(any('jester' in x for x in errors))
    def test_missing_independent_variant_still_fails(self):
        self.manifest['allocations'][1]['variant_id']='V1';self.assertFalse(self.check()['passed'])
    def test_shared_write_path_still_fails(self):
        self.manifest['allocations'][1]['assignment_path']='assignment-1.md';self.assertFalse(self.check()['passed'])
    def test_contaminated_initial_route_still_fails(self):
        self.manifest['favored_route_disclosed_to_independent_teams']=True;self.assertFalse(self.check()['passed'])
    def test_stale_proposal_still_fails(self):
        self.manifest['proposal_sha256']='changed';self.assertFalse(self.check()['passed'])

if __name__=='__main__':unittest.main(verbosity=2)
