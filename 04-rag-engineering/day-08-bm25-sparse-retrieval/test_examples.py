import unittest
import numpy as np
from examples import *
from day04_encoder import Models

class TestBM25(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.idx=InvertedIndex(corpus());cls.model=Models().fit()
    def test_analyzer(self):
        self.assertEqual(analyze("Spring-Security 6.5.10 café"),["spring","security","6","5","10","café"])
    def test_postings(self):
        self.assertEqual(self.idx.term_ids("Maven"),["build","logs"])
        self.assertEqual(self.idx.postings["dependency"]["tree"],(0,4))
    def test_phrase(self):
        self.assertEqual(self.idx.phrase("dependency tree"),["tree"]);self.assertEqual(self.idx.phrase("tree dependency"),[])
    def test_repeated_phrase(self):
        i=InvertedIndex([Doc("a","","x x y"),Doc("b","","x y x")]);self.assertEqual(i.phrase("x x"),["a"])
    def test_idf(self):
        self.assertGreater(idf_bm25(100,1),idf_bm25(100,50));self.assertGreater(idf_bm25(100,100),0)
    def test_tf_saturation(self):
        scores=[tf_factor(f,20,20) for f in (1,2,3,100)]
        self.assertGreater(scores[1]-scores[0],scores[2]-scores[1]);self.assertLess(scores[-1],2.2)
    def test_b_zero(self):
        self.assertEqual(tf_factor(2,10,20,b=0),tf_factor(2,100,20,b=0))
    def test_length(self):
        self.assertGreater(tf_factor(2,10,20),tf_factor(2,100,20))
    def test_k1_zero(self):
        self.assertEqual(tf_factor(10,20,20,k1=0),1);self.assertEqual(tf_factor(0,20,20,k1=0),0)
    def test_explain(self):
        q="Maven dependency tree";hits=dict(self.idx.search(q,k=20))
        self.assertAlmostEqual(sum(r["contribution"] for r in self.idx.explain(q,"tree")),hits["tree"])
    def test_filters(self):
        self.assertEqual(self.idx.keyword_lookup("org.springframework.security:spring-security-core"),["core"])
        self.assertEqual([i for i,_ in self.idx.search("spring-security-core",artifact="org.springframework.security:spring-security-web")],["web"])
        self.assertEqual(self.idx.search("Maven",scope=Scope("A",(), "r1")),[])
    def test_authorization(self):
        for method in (lambda:self.idx.search("Maven approval",k=50),lambda:tfidf_search(self.idx,"Maven approval",k=50),lambda:dense_search(self.idx,self.model,"Maven approval",k=50)):
            ids={i for i,_ in method()};self.assertFalse(ids&{"foreign","private","stale"})
        with self.assertRaises(PermissionError):self.idx.explain("approval","private")
    def test_scoped_idf(self):
        more=InvertedIndex(corpus()+[Doc("more","Maven Maven","Maven",tenant="B")])
        self.assertEqual(self.idx.search("Maven"),more.search("Maven"))
    def test_and_or(self):
        self.assertEqual(self.idx.search("dependency tree",operator="and")[0][0],"tree")
        self.assertEqual(self.idx.search("dependency nonexisting",operator="and"),[])
        self.assertTrue(self.idx.search("dependency nonexisting",operator="or"))
    def test_no_match(self):
        self.assertEqual(self.idx.search("xxnotfoundyy"),[]);self.assertEqual(self.idx.search(""),[])
        self.assertEqual(InvertedIndex([Doc("a","","")]).search("x"),[])
    def test_dedup_query(self):
        self.assertEqual(self.idx.search("Maven Maven"),self.idx.search("Maven"))
    def test_bad_params(self):
        with self.assertRaises(ValueError):self.idx.search("x",k1=-1)
        with self.assertRaises(ValueError):self.idx.search("x",b=1.1)
        with self.assertRaises(ValueError):InvertedIndex([Doc("x","a","b"),Doc("x","c","d")])
    def test_eval(self):
        for r in evaluate(self.idx,self.model):
            for m in r["segments"].values():self.assertTrue(0<=m["recall1"]<=m["recall3"]<=1)
    def test_tie(self):
        i=InvertedIndex([Doc("z","","java"),Doc("a","","java")]);self.assertEqual([d for d,_ in i.search("java")],["a","z"])
if __name__=="__main__":unittest.main()
