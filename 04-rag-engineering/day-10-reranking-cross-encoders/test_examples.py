import unittest
from examples import *
class TestReranking(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ix=Index();cls.rank=PairRanker().fit(cls.ix)
    def test_train_disjoint(self):self.assertFalse({q for q,_ in TRAIN}&{q for q,_,_ in QUERIES})
    def test_pair_shapes(self): self.assertEqual(len(pair_features("java",self.ix.docs["jdk"])),len(FEATURES))
    def test_exact_artifact(self): self.assertEqual(pair_features("spring-security-core",self.ix.docs["core"])[4],1)
    def test_mismatch(self): self.assertEqual(pair_features("spring-security-core",self.ix.docs["web"])[5],1)
    def test_no_substring_false_positive(self): self.assertEqual(pair_features("spring-security-core-extra",self.ix.docs["core"])[4],0)
    def test_coordinate_mismatch(self): self.assertEqual(pair_features("other.group:spring-security-core",self.ix.docs["core"])[4],0)
    def test_empty_pair(self): self.assertTrue(np.isfinite(pair_features("",self.ix.docs["core"])).all())
    def test_rerank_subset(self):
        c=shortlist(self.ix,"Maven dependency tree")
        out=rerank(self.ix,self.rank,"Maven dependency tree",c)
        self.assertTrue({i for i,s in out}<={i for i,s in c})
    def test_required_exact(self):
        c=[("web",1.),("core",.2)]
        self.assertEqual([i for i,s in rerank(self.ix,self.rank,"security",c,required_artifact="org.springframework.security:spring-security-core")],["core"])
    def test_missing_required_exact(self):
        self.assertEqual(rerank(self.ix,self.rank,"core",[("web",1.)],required_artifact="org.springframework.security:spring-security-core"),[])
    def test_scope_reject(self):
        with self.assertRaises(PermissionError):rerank(self.ix,self.rank,"Maven",[("foreign",1.)])
    def test_role_reject(self):
        with self.assertRaises(PermissionError):rerank(self.ix,self.rank,"Maven",[("secret",1.)])
    def test_stale_reject(self):
        with self.assertRaises(PermissionError):rerank(self.ix,self.rank,"Maven",[("stale",1.)])
    def test_duplicate_reject(self):
        with self.assertRaises(ValueError):rerank(self.ix,self.rank,"Maven",[("tree",1.),("tree",.9)])
    def test_empty(self): self.assertEqual(rerank(self.ix,self.rank,"Maven",[]),[])
    def test_zero_topk(self):self.assertEqual(rerank(self.ix,self.rank,"Maven",[("tree",1.)],top_k=0),[])
    def test_negative_topk(self):
        with self.assertRaises(ValueError):rerank(self.ix,self.rank,"Maven",[],top_k=-1)
    def test_depth(self):self.assertLessEqual(len(shortlist(self.ix,"java",candidate_k=1)),1)
    def test_no_tenant(self):self.assertEqual(shortlist(self.ix,"Maven",Scope(tenant="NONE")),[])
    def test_unfit(self):
        with self.assertRaises(RuntimeError):PairRanker().scores("java",[self.ix.docs["jdk"]])
    def test_explain(self):
        d=self.ix.docs["core"];q="spring-security-core"
        self.assertAlmostEqual(sum(self.rank.explain(q,d).values())+self.rank.model.intercept_[0],self.rank.scores(q,[d])[0])
    def test_attention_rows(self):
        _,A,_=attention_demo(["java"],["compiler","runtime"])
        np.testing.assert_allclose(A.sum(axis=1),1)
    def test_interaction(self):
        _,_,a=attention_demo(["java"],["compiler"])
        _,_,b=attention_demo(["java"],["security"])
        self.assertFalse(np.allclose(a[1],b[1]))
    def test_softmax(self):np.testing.assert_allclose(stable_softmax([1000,1000]),[.5,.5])
    def test_candidate_ceiling(self):
        report=evaluate(self.ix,self.rank,branch_depth=1,candidate_k=2)
        for row in report["detail"]:self.assertLessEqual(row["recall"],row["candidate_recall"]+1e-9)
    def test_fixed_precision(self):self.assertAlmostEqual(precision([("a",1.)],{"a":2},3),1/3)
if __name__=="__main__":unittest.main()
