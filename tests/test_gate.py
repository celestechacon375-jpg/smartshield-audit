import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from gate import AREAS, evaluate

class GateTests(unittest.TestCase):
    def setUp(self):
        self.r = {'scope':'fixture', 'coverage':{a:{'status':'verified','evidence':'fixture evidence'} for a in AREAS},'findings':[]}
    def add(self, severity='high', status='open', **extra):
        self.r['findings'].append(dict(id='F1',severity=severity,status=status,evidence='fixture',**extra))
    def code(self): return evaluate(self.r)[0]
    def test_pass(self): self.assertEqual(self.code(),0)
    def test_high(self): self.add(); self.assertEqual(self.code(),1)
    def test_critical(self): self.add('critical'); self.assertEqual(self.code(),1)
    def test_missing_area(self): del self.r['coverage']['secrets']; self.assertEqual(self.code(),2)
    def test_skipped(self): self.r['coverage']['auth']['status']='not_run'; self.assertEqual(self.code(),2)
    def test_verified_fix(self): self.add(status='verified_fixed',verification='regression passed'); self.assertEqual(self.code(),0)
    def test_unverified_fix(self): self.add(status='verified_fixed'); self.assertEqual(self.code(),1)
    def test_risk_cannot_bypass_high(self): self.add(status='accepted_risk',approved_by='owner',reason='fixture'); self.assertEqual(self.code(),1)
    def test_medium_suspected(self): self.add('medium','suspected'); self.assertEqual(self.code(),2)
    def test_duplicate(self): self.add('low'); self.add('low'); self.assertEqual(self.code(),2)
    def test_redaction(self): self.add(evidence_override='not used'); self.r['findings'][0]['evidence']='secret-example'; self.assertNotIn('secret-example',str(evaluate(self.r)))
    def test_false_positive(self): self.add(status='false_positive',verification='review confirmed'); self.assertEqual(self.code(),0)

if __name__ == '__main__': unittest.main()
