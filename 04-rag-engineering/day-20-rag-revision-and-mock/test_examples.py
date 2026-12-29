import unittest
from examples import *
class RevisionTests(unittest.TestCase):
    def test_words(self): self.assertEqual(words("Atlas 2.4.1!"),["atlas","2.4.1"])
    def test_chunk(self): self.assertEqual(chunk("a b c d e",3,1),["a b c","c d e"])
    def test_no_overlap(self): self.assertEqual(chunk("a b c d e",2,0),["a b","c d","e"])
    def test_short(self): self.assertEqual(chunk("one two",8,0),["one two"])
    def test_empty(self): self.assertEqual(chunk("",3,1),[])
    def test_chunk_bad(self):
        with self.assertRaises(ValueError): chunk("a",2,2)
    def test_chunk_negative(self):
        with self.assertRaises(ValueError): chunk("a",2,-1)
    def test_cosine_equal(self): self.assertAlmostEqual(cosine([1,2],[1,2]),1)
    def test_orthogonal(self): self.assertEqual(cosine([1,0],[0,1]),0)
    def test_zero_vector(self): self.assertEqual(cosine([0,0],[1,2]),0)
    def test_shape(self):
        with self.assertRaises(ValueError): cosine([1],[1,2])
    def test_vector_stable(self): self.assertEqual(vector("Atlas"),vector("Atlas"))
    def test_alias(self): self.assertEqual(vector("jdk"),vector("java"))
    def test_bm25_empty(self): self.assertEqual(bm25("q",[]),{})
    def test_bm25_match(self): self.assertGreater(bm25("Boreal",DOCS)["a6"],0)
    def test_bm25_nonmatch(self): self.assertEqual(bm25("Boreal",DOCS)["a1"],0)
    def test_rank_ties(self): self.assertEqual(rank({"b":1,"a":1,"c":0}),["a","b"])
    def test_rrf_agreement(self): self.assertEqual(rrf([["a","b"],["b","c"]])[0],"b")
    def test_rrf_dedup(self): self.assertEqual(rrf([["a","a","b"]]),["a","b"])
    def test_retrieval_tenants(self):
        for mode in ("sparse","hash","hybrid","rerank"):
            self.assertTrue(all(i.startswith(("a","s")) for i in retrieve("Atlas","alpha","reader",mode,50)))
    def test_beta_scope(self): self.assertEqual(retrieve("Atlas upgrade","beta","reader","hybrid",1),["b1"])
    def test_reader(self): self.assertNotIn("a4",retrieve("Atlas approval","alpha","reader","hybrid",50))
    def test_admin(self): self.assertIn("a4",retrieve("Atlas approval","alpha","admin","hybrid",50))
    def test_unknown_role(self): self.assertEqual(retrieve("Atlas","alpha","guest"),[])
    def test_unknown_tenant(self): self.assertEqual(retrieve("Atlas","gamma","admin"),[])
    def test_inactive(self): self.assertNotIn("a5",retrieve("obsolete 2.2.0","alpha","admin","sparse",50))
    def test_unknown_mode(self):
        with self.assertRaises(ValueError): retrieve("Atlas",mode="unknown")
    def test_invalid_k(self):
        with self.assertRaises(ValueError): retrieve("Atlas",k=0)
    def test_decompose(self): self.assertEqual(set(decompose("Atlas version; Atlas Java; Atlas tests")),{"a1","a2","a3"})
    def test_decompose_budget(self):
        with self.assertRaises(ValueError): decompose("a;b;c;d;e")
    def test_precision_recall(self):
        m=metrics(["x","a","b"],{"a","b","c"},3)
        self.assertAlmostEqual(m["precision"],2/3); self.assertAlmostEqual(m["recall"],2/3); self.assertEqual(m["mrr"],0.5)
    def test_ndcg(self): self.assertEqual(metrics(["a","b"],{"a","b"},2)["ndcg"],1)
    def test_no_retrieval(self): self.assertEqual(metrics([],{"a"},1),{"recall":0,"precision":0,"mrr":0,"ndcg":0})
    def test_dedup_metric(self): self.assertEqual(metrics(["a","a"],{"a"},2)["precision"],.5)
    def test_eval_range(self):
        for mode in ("sparse","hash","hybrid","rerank","decompose"):
            self.assertTrue(all(0<=v<=1 for v in evaluate(mode).values()))
    def test_valid_cite(self): self.assertTrue(citation_check(["a1"],"alpha","reader"))
    def test_wrong_tenant_cite(self): self.assertFalse(citation_check(["b1"],"alpha","reader"))
    def test_revoked_cite(self): self.assertFalse(citation_check(["a5"],"alpha","admin"))
    def test_empty_cite(self): self.assertFalse(citation_check([],"alpha","admin"))
    def test_graph_depth(self): self.assertEqual(graph_walk({"a":["b"],"b":["c"]},"a",1),[("a",0),("b",1)])
    def test_graph_cycle(self): self.assertEqual(graph_walk({"a":["b"],"b":["a"]},"a"),[("a",0),("b",1)])
    def test_graph_budget(self): self.assertEqual(graph_walk({"a":["b","c"]},"a",3,1),[("a",0)])
    def test_cache_version(self):
        self.assertNotEqual(cache_key("a","role","1","1","1","1","q"),cache_key("a","role","2","1","1","1","q"))
    def test_cache_tenant(self):
        self.assertNotEqual(cache_key("a","role","1","1","1","1","q"),cache_key("b","role","1","1","1","1","q"))
    def test_quantile(self): self.assertAlmostEqual(quantile([100,200,300],.95),290)
    def test_quantile_invalid(self):
        with self.assertRaises(ValueError): quantile([],0.5)
    def test_cost(self): self.assertAlmostEqual(monthly_cost(2400000,.25,1800,300,1,4),5400)
    def test_cache_all(self): self.assertEqual(monthly_cost(100,1,1800,300,1,4),0)
    def test_bad_rate(self): self.assertAlmostEqual(burn_rate(500,100000,.999),5)
    def test_vector_storage(self): self.assertAlmostEqual(vector_gb(1000000,768),9.216)
if __name__=="__main__": unittest.main()
