import unittest
from dataclasses import replace
from examples import *

class GraphRAGTests(unittest.TestCase):
    def setUp(self): self.g=Graph()
    def test_fixture(self): self.assertEqual((len(self.g.nodes),len(self.g.edges)),(20,24))
    def test_scope_nodes(self): self.assertEqual(len(self.g.allowed(Scope())[0]),17)
    def test_scope_edges(self): self.assertEqual(len(self.g.allowed(Scope())[1]),18)
    def test_duplicate_nodes(self):
        with self.assertRaises(ValueError): Graph(NODES+[NODES[0]],EDGES)
    def test_duplicate_edges(self):
        with self.assertRaises(ValueError): Graph(NODES,EDGES+[EDGES[0]])
    def test_dangling(self):
        with self.assertRaises(ValueError): Graph(NODES,[replace(EDGES[0],dst="missing")])
    def test_bad_schema(self):
        with self.assertRaises(ValueError): Graph(NODES,[replace(EDGES[0],rel="AFFECTED_BY")])
    def test_no_provenance(self):
        with self.assertRaises(ValueError): Graph(NODES,[replace(EDGES[0],source="")])
    def test_resolve(self): self.assertEqual(self.g.resolve("portal SERVICE","service",Scope()),"portal")
    def test_ambiguous(self):
        g=Graph(NODES+[replace(NODES[0],id="duplicate")],EDGES)
        self.assertIsNone(g.resolve("Portal service","service",Scope()))
    def test_wrong_kind(self): self.assertIsNone(self.g.resolve("Portal service","advisory",Scope()))
    def test_path(self):
        s=answer("Payments service","VULN-DEMO-002")
        self.assertIn(("e02","e08","e16"),s["paths"])
    def test_two_paths(self):
        s=answer("Portal service","VULN-DEMO-001")
        self.assertEqual(len(s["paths"]),2)
    def test_path_continuity(self):
        self.assertFalse(validate_path(self.g,("e01","e13","e15"),"portal","a1"))
    def test_reverse_direction(self):
        self.assertFalse(validate_path(self.g,("e15","e13","e06","e01"),"a1","portal"))
    def test_wrong_target(self):
        self.assertFalse(validate_path(self.g,("e01","e07","e17"),"portal","a2"))
    def test_cycle(self):
        paths,_,_=traverse(self.g,"portal","a1",limits=Limits(hops=8))
        self.assertTrue(paths)
        for p in paths: self.assertTrue(validate_path(self.g,p,"portal","a1",hops=8))
    def test_hop_bound(self):
        self.assertEqual(answer("Portal service","VULN-DEMO-001",limits=Limits(hops=3))["status"],"abstain")
    def test_expansion_bound(self):
        s=answer("Portal service","VULN-DEMO-001",limits=Limits(expanded=1))
        self.assertEqual(s["expanded"],1); self.assertTrue(s["truncated"])
    def test_path_cap(self):
        s=answer("Portal service","VULN-DEMO-001",limits=Limits(paths=1))
        self.assertEqual(len(s["paths"]),1);self.assertTrue(s["truncated"])
    def test_atomic_budget(self):
        s=answer("Portal service","VULN-DEMO-001",limits=Limits(words=5))
        self.assertEqual(s["status"],"abstain");self.assertEqual(s["evidence"],[])
    def test_stale(self): self.assertNotIn("e19",self.g.allowed(Scope())[1])
    def test_cross_tenant(self): self.assertNotIn("e20",self.g.allowed(Scope())[1])
    def test_restricted(self): self.assertNotIn("e23",self.g.allowed(Scope())[1])
    def test_inaccessible_endpoint(self): self.assertNotIn("e24",self.g.allowed(Scope())[1])
    def test_restricted_path(self):
        self.assertEqual(answer("Jobs service","VULN-DEMO-003")["status"],"abstain")
    def test_scoped_role(self):
        s=answer("Jobs service","VULN-DEMO-003",scope=Scope(roles=("engineering","security")))
        self.assertEqual(s["status"],"path_found")
    def test_no_permission(self):
        self.assertEqual(answer("Jobs service","VULN-DEMO-003",scope=Scope(roles=()))["status"],"clarify")
    def test_unknown(self): self.assertEqual(answer("Unknown","VULN-DEMO-003")["status"],"clarify")
    def test_citations(self):
        s=answer("Portal service","VULN-DEMO-001")
        self.assertTrue(all(e["source"] and e["text"] for e in s["evidence"]))
    def test_sparse_rank(self):
        self.assertEqual(tfidf_rank("apple",{"a":"apple","b":"orange"})[0][0],"a")
    def test_sparse_abstention(self):
        self.assertEqual(answer("Portal service","VULN-DEMO-001",mode="sparse")["status"],"abstain")
    def test_benchmark(self):
        a,b=benchmark()["summary"]
        self.assertEqual((a["n"],b["n"]),(8,8));self.assertEqual(b["complete"],1)
        self.assertLess(a["complete"],b["complete"])
    def test_math(self): self.assertEqual(tree_bound(3,4),121)
    def test_ppr(self):
        r=personalized_pagerank(self.g,"portal")
        self.assertAlmostEqual(sum(r.values()),1.0);self.assertNotIn("secret",r)
    def test_ppr_bad_seed(self):
        with self.assertRaises(PermissionError): personalized_pagerank(self.g,"secret")
    def test_impact(self):
        impact=impact_scan("VULN-DEMO-001")
        self.assertEqual(sum(v["status"]=="path_found" for v in impact.values()),4)
    def test_invalid_limits(self):
        with self.assertRaises(ValueError): Limits(hops=0)
if __name__=="__main__": unittest.main()
