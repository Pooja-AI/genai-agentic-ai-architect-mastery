import unittest
from pathlib import Path
import numpy as np
from examples import *

class TestSimilarity(unittest.TestCase):
    def setUp(self):self.q,self.D,self.rows=rank_demo()
    def test_known_cos(self):np.testing.assert_allclose(metric_values(self.q,self.D,"cosine"),[.8,2/np.sqrt(8),1,-1])
    def test_known_dot(self):np.testing.assert_allclose(metric_values(self.q,self.D,"dot"),[.8,2,.4,-1])
    def test_l2sq(self):np.testing.assert_allclose(metric_values(self.q,self.D,"l2")**2,metric_values(self.q,self.D,"l2sq"))
    def test_l1(self):np.testing.assert_allclose(metric_values(self.q,self.D,"l1"),[.8,3,.6,2])
    def test_rank_difference(self):
        self.assertEqual(exact_search(self.q,self.D,self.rows,metric="cosine",k=1)[0].chunk_id,"short-C")
        self.assertEqual(exact_search(self.q,self.D,self.rows,metric="dot",k=1)[0].chunk_id,"large-B")
    def test_normalized_equivalence(self):
        U=unit_rows(self.D)
        cos=metric_values(self.q,U,"cosine")
        np.testing.assert_allclose(metric_values(self.q,U,"dot"),cos)
        np.testing.assert_allclose(metric_values(self.q,U,"l2sq"),2-2*cos)
        self.assertEqual([h.chunk_id for h in exact_search(self.q,U,self.rows,k=4)],
                         [h.chunk_id for h in exact_search(self.q,U,self.rows,k=4,metric="l2")])
    def test_zero(self):
        with self.assertRaises(ValueError):metric_values([0,0],self.D,"cosine")
        self.assertTrue(np.isnan(metric_values(self.q,[[0,0]],"cosine")[0]))
        self.assertEqual(exact_search(self.q,[[0,0]],[self.rows[0]]),[])
    def test_bad_values(self):
        for q in [[1],[np.nan,1],[np.inf,1]]:
            with self.assertRaises(ValueError):metric_values(q,self.D,"cosine")
    def test_blockwise(self):
        rng=np.random.default_rng(11);D=rng.normal(size=(111,8));q=rng.normal(size=8)
        rows=[Row(str(i),"v1","A",("engineering",)) for i in range(len(D))]
        for m in METRICS:
            a=exact_search(q,D,rows,metric=m,k=9,block_size=1000)
            for b in (1,7,19):
                c=exact_search(q,D,rows,metric=m,k=9,block_size=b)
                self.assertEqual([h.chunk_id for h in a],[h.chunk_id for h in c])
                np.testing.assert_allclose([h.value for h in a],[h.value for h in c])
    def test_tie(self):
        d=[[1,0],[1,0],[1,0]]
        r=[Row(x,"v1","A",("engineering",)) for x in ["c","a","b"]]
        self.assertEqual([h.chunk_id for h in exact_search(self.q,d,r,k=2,block_size=1)],["a","b"])
    def test_filter(self):
        r=[Row("x","v1","B",("engineering",)),Row("y","v1","A",("security",)),
           Row("z","v2","A",("engineering",)),Row("w","v1","A",("engineering",))]
        a=exact_search(self.q,self.D,r,k=4,revision="v1")
        self.assertEqual([h.chunk_id for h in a],["w"])
        self.assertEqual(exact_search(self.q,self.D,r,k=4,roles=()),[])
    def test_threshold(self):
        self.assertEqual([h.chunk_id for h in exact_search(self.q,self.D,self.rows,threshold=.8,k=4)],["short-C","aligned-A"])
        self.assertEqual([h.chunk_id for h in exact_search(self.q,self.D,self.rows,metric="l2",threshold=.61,k=4)],["short-C"])
        self.assertEqual(exact_search(self.q,self.D,self.rows,threshold=1.1),[])
    def test_signature(self):
        with self.assertRaises(ValueError):exact_search(self.q,self.D,self.rows,index_signature="old",query_signature="new")
    def test_duplicate_ids(self):
        with self.assertRaises(ValueError):exact_search(self.q,self.D,self.rows[:1]*4)
    def test_k(self):
        self.assertEqual(exact_search(self.q,self.D,self.rows,k=0),[])
        self.assertEqual(len(exact_search(self.q,self.D,self.rows,k=20)),4)
    def test_calibration(self):
        (t,m),_=select_threshold(DEV_SCORES,DEV_LABELS)
        self.assertEqual(t,.58);self.assertAlmostEqual(m["f1"],.8)
        self.assertAlmostEqual(binary_metrics(TEST_SCORES>=t,TEST_LABELS)["f1"],.75)
    def test_recall(self):
        self.assertAlmostEqual(recall_at_k(["a","b","c"],["a","d"]),.5)
        self.assertIsNone(recall_at_k([],[]))
        self.assertEqual(mrr_one(["b","a"],["a"]),.5)
    def test_handoff(self):
        m,docs,D,rows,sig,reused=load_day04(Path(__file__).parent)
        self.assertEqual(D.shape,(16,8))
        q=m.encode(["Maven build verification"],"contrastive","query")[0]
        hits=exact_search(q,D,rows,k=3,index_signature=sig,query_signature=sig)
        self.assertTrue(hits); self.assertTrue(all(np.isfinite(h.value) for h in hits))

if __name__=="__main__":unittest.main()
