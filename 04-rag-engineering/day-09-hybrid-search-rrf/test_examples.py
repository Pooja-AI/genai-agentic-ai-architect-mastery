import unittest, math
from examples import *
class TestHybrid(unittest.TestCase):
    def setUp(self): self.ix=Index()
    def test_rrf_manual(self):
        a=[("A",9),("B",5),("C",1)];b=[("B",.9),("D",.8),("A",.7)]
        result=dict(rrf([a,b],60))
        self.assertAlmostEqual(result["B"],1/62+1/61)
        self.assertAlmostEqual(result["A"],1/61+1/63)
        self.assertEqual(rrf([a,b])[0][0],"B")
    def test_absent(self): self.assertAlmostEqual(dict(rrf([[("a",99)],[]]))["a"],1/61)
    def test_scores_ignored(self): self.assertEqual(rrf([[("a",99),("b",.1)]]),rrf([[("a",2),("b",1)]]))
    def test_weights(self): self.assertEqual(rrf([[("a",1)],[("b",1)]],weights=[0,1])[0][0],"b")
    def test_explain(self):
        lists=[[("a",2),("b",1)],[("b",3)]]
        self.assertAlmostEqual(sum(x["contribution"] for x in explain_rrf(lists,"b")),dict(rrf(lists))["b"])
    def test_duplicates(self):
        with self.assertRaises(ValueError):rrf([[("a",3),("a",2)]])
    def test_scope(self):
        with self.assertRaises(PermissionError):rrf([[("private",3)]],eligible={"allowed"})
    def test_scope_fusion(self):
        for m in [self.ix.bm25("Maven dependency tree"),self.ix.dense("Maven dependency tree"),retrieve(self.ix,"Maven dependency tree")]:
            self.assertTrue(set(i for i,s in m)<=self.ix.eligible(Scope()))
    def test_scope_exact(self): self.assertEqual(self.ix.exact("org.springframework.security:spring-security-core"),["core"])
    def test_role(self): self.assertIn("secret",self.ix.eligible(Scope(roles=("security",))))
    def test_no_tenant(self): self.assertEqual(retrieve(self.ix,"Maven",Scope(tenant="NONE")),[])
    def test_no_hit(self): self.assertEqual(retrieve(self.ix,"xxzzunknown"),[])
    def test_exact_routing(self):self.assertEqual(routed(self.ix,"org.springframework.security:spring-security-web"),[("web",1.)])
    def test_exact_miss(self):self.assertEqual(routed(self.ix,"not:found"),[])
    def test_constant(self):
        with self.assertRaises(ValueError): rrf([[]],-1)
    def test_weights_invalid(self):
        with self.assertRaises(ValueError): rrf([[],[]],weights=[0,0])
    def test_empty(self): self.assertEqual(rrf([[],[]]),[])
    def test_ties(self): self.assertEqual([i for i,_ in rrf([[("b",1)],[("a",1)]])],["a","b"])
    def test_minmax(self):
        a=[("a",10),("b",5),("c",0)]; b=[("b",1)]
        result=dict(weighted_minmax([a,b]))
        self.assertAlmostEqual(result["b"],.75)
        self.assertAlmostEqual(result["a"],.5)
    def test_minmax_empty(self): self.assertEqual(weighted_minmax([[],[]]),[])
    def test_topk(self): self.assertEqual(rrf([[("a",1)]],top_k=0),[])
    def test_order(self):
        with self.assertRaises(ValueError): rrf([[("a",1),("b",2)]])
    def test_metrics(self):
        m=metrics([("a",2),("x",1),("b",0)],{"a":2,"b":1},3)
        self.assertEqual(m["recall"],1.);self.assertEqual(m["mrr"],1.)
        self.assertGreater(m["ndcg"],.9);self.assertLess(m["ndcg"],1.)
    def test_benchmark(self):
        report=benchmark(self.ix)
        self.assertEqual(len(report["detail"]),len(QUERIES)*5)
        for row in report["summary"]:
            self.assertTrue(0<=row["ndcg3"]<=1+1e-8)
if __name__=="__main__":unittest.main()
