import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from review_gate import AREAS, evaluate_review


class ReviewGateTests(unittest.TestCase):
    def setUp(self):
        self.rev = 'a'*40
        self.r = {'scope':'synthetic', 'coverage':{a:{'status':'verified','evidence':'fixture','revision':self.rev} for a in AREAS}, 'findings':[],
                  'review':{'revision':self.rev,'max_rounds':5,'rounds':[{'number':i,'revision':self.rev,'reviewer':f'R{i}','method':f'M{i}','evidence':'fixture','new_findings':0,'tests_pass':True} for i in (1,2)]}}
    def code(self):
        return evaluate_review(self.r, self.rev)[0]
    def test_pass(self): self.assertEqual(self.code(),0)
    def test_missing_review(self): del self.r['review']; self.assertEqual(self.code(),2)
    def test_revision(self): self.r['review']['revision']='b'*40; self.assertEqual(self.code(),2)
    def test_stale_coverage(self): self.r['coverage']['auth']['revision']='b'*40; self.assertEqual(self.code(),2)
    def test_budget(self): self.r['review']['max_rounds']=1; self.assertEqual(self.code(),2)
    def test_only_one_round(self): self.r['review']['rounds'].pop(); self.assertEqual(self.code(),2)
    def test_same_reviewer(self): self.r['review']['rounds'][1]['reviewer']='R1'; self.assertEqual(self.code(),2)
    def test_same_method(self): self.r['review']['rounds'][1]['method']='M1'; self.assertEqual(self.code(),2)
    def test_new_findings(self): self.r['review']['rounds'][1]['new_findings']=1; self.assertEqual(self.code(),2)
    def test_failed_tests(self): self.r['review']['rounds'][1]['tests_pass']=False; self.assertEqual(self.code(),2)
    def test_block_precedence(self): self.r['findings']=[{'id':'F1','severity':'critical','status':'open','evidence':'fixture'}]; del self.r['review']; self.assertEqual(self.code(),1)
    def test_independent_fix(self):
        f={'id':'F1','severity':'high','status':'verified_fixed','evidence':'fixture','verification':'fixture','reviewer':'R1','verifier':'R1','verification_revision':self.rev}
        self.r['findings']=[f]; self.assertEqual(self.code(),2)
        f['verifier']='R2'; self.assertEqual(self.code(),0)
        f['verification_revision']='b'*40; self.assertEqual(self.code(),2)


if __name__ == '__main__': unittest.main()
