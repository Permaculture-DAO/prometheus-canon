import importlib.util
import unittest
from copy import deepcopy
from pathlib import Path

spec=importlib.util.spec_from_file_location('evaluator',Path(__file__).parents[1]/'evaluate.py')
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def complete():
    return {'profile':'florida-land-v0.1','case_id':'SYNTHETIC','as_of':'2026-11-29',
      'jurisdiction':'Synthetic Florida county','parcel_id':'SYNTHETIC','objective':'Synthetic checks only',
      'evidence':[{'id':'E','state':'VERIFIED','source':'synthetic fixture, not real evidence',
        'reviewed_on':'2026-11-29','valid_until':'2026-11-30','applies_to':[f'G{i}' for i in range(1,7)]}],
      'gates':[{'id':f'G{i}','status':'PASS','reviewer':'synthetic reviewer','reviewed_on':'2026-11-29',
        'rationale':'synthetic review','evidence_ids':['E']} for i in range(1,7)]}

class GateTests(unittest.TestCase):
    def test_complete_never_authorizes(self):
        result=m.evaluate(complete())
        self.assertEqual(result['outcome'],'REVIEW_COMPLETE_NOT_AUTHORIZATION')
        self.assertFalse(result['action_authorized'])
        self.assertFalse(result['legal_applicability_verified_by_software'])
    def test_missing_gate(self):
        c=complete(); c['gates'].pop()
        with self.assertRaises(ValueError): m.evaluate(c)
    def test_duplicate_gate(self):
        c=complete(); c['gates'][1]=deepcopy(c['gates'][0])
        with self.assertRaises(ValueError): m.evaluate(c)
    def test_absent_evidence(self):
        c=complete(); c['evidence']=[]
        self.assertEqual(m.evaluate(c)['outcome'],'HOLD')
    def test_disputed_and_unknown(self):
        for state in ['DISPUTED','UNKNOWN','ASSUMPTION']:
            c=complete(); c['evidence'][0]['state']=state
            self.assertEqual(m.evaluate(c)['outcome'],'HOLD')
    def test_stale_evidence(self):
        c=complete(); c['evidence'][0]['valid_until']='2026-11-28'
        self.assertEqual(m.evaluate(c)['outcome'],'HOLD')
    def test_future_evidence(self):
        c=complete(); c['evidence'][0]['reviewed_on']='2026-11-30'
        self.assertEqual(m.evaluate(c)['outcome'],'HOLD')
    def test_wrong_scope(self):
        c=complete(); c['evidence'][0]['applies_to']=[]
        self.assertEqual(m.evaluate(c)['outcome'],'HOLD')
    def test_no_reviewer(self):
        c=complete(); c['gates'][0]['reviewer']=None
        self.assertEqual(m.evaluate(c)['outcome'],'HOLD')
    def test_na_cannot_hide_unknown(self):
        c=complete(); c['gates'][0]['status']='N/A'
        self.assertEqual(m.evaluate(c)['outcome'],'HOLD')
    def test_na_documented(self):
        c=complete(); c['gates'][0].update(status='N/A',scope_determination='synthetic reason')
        self.assertEqual(m.evaluate(c)['outcome'],'REVIEW_COMPLETE_NOT_AUTHORIZATION')
    def test_fail_dominates_hold(self):
        c=complete(); c['gates'][0]['status']='FAIL'; c['gates'][1]['status']='HOLD'
        self.assertEqual(m.evaluate(c)['outcome'],'STOP')
    def test_duplicate_evidence(self):
        c=complete(); c['evidence']*=2
        with self.assertRaises(ValueError): m.evaluate(c)
    def test_profile_isolation(self):
        c=complete(); c['profile']='other-state'
        with self.assertRaises(ValueError): m.evaluate(c)
    def test_real_intake_holds(self):
        import json
        c=json.loads((Path(__file__).parents[1]/'case-template.json').read_text())
        self.assertEqual(m.evaluate(c)['outcome'],'HOLD')

if __name__=='__main__': unittest.main()
