import unittest
import numpy as np
from examples import *

class TestANN(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.D,cls.Q=fixture(n=240,d=16,nq=8);cls.ivf=IVFFlat(cls.D,12);cls.graph=TeachingHNSW(cls.D,6,32);cls.pq=ProductQuantizer(cls.D,4,3)
    def test_exact(self):
        ids,ds=exact(np.array([[0,0],[1,1],[3,3]]),[1,0],2)
        self.assertEqual(ids.tolist(),[0,1]);np.testing.assert_allclose(ds,[1,1])
    def test_ivf_all(self):
        for q in self.Q:
            ids,d,_=self.ivf.search(q,10,12);a,b=exact(self.D,q,10)
            np.testing.assert_array_equal(ids,a);np.testing.assert_allclose(d,b)
    def test_ivf_partition(self):
        self.assertEqual(sorted(np.concatenate(self.ivf.lists).tolist()),list(range(len(self.D))))
    def test_ivf_more_probes(self):
        for q in self.Q:
            g=exact(self.D,q,10)[0]
            r=[recall_at_k(self.ivf.search(q,10,p)[0],g) for p in (1,2,4,12)]
            self.assertEqual(r,sorted(r))
    def test_ivf_filter(self):
        mask=np.arange(len(self.D))%3==0;q=self.Q[0]
        ids,_,n=self.ivf.search(q,10,12,mask)
        np.testing.assert_array_equal(ids,exact(self.D,q,10,mask)[0]);self.assertEqual(n,int(mask.sum()))
    def test_no_eligible(self):
        self.assertEqual(len(self.ivf.search(self.Q[0],10,12,np.zeros(len(self.D),dtype=bool))[0]),0)
    def test_bad_ivf_probe(self):
        with self.assertRaises(ValueError):self.ivf.search(self.Q[0],10,0)
    def test_hierarchy(self):
        self.assertEqual(len(self.graph.layers[0]),len(self.D))
        self.assertEqual(self.graph.max_level,len(self.graph.layers)-1)
        for level,g in enumerate(self.graph.layers):
            self.assertEqual(set(g),{i for i,l in enumerate(self.graph.levels) if l>=level})
            for i,neighbors in g.items():
                self.assertNotIn(i,neighbors);self.assertTrue(neighbors<=set(g))
                self.assertLessEqual(len(neighbors),self.graph.M*(2 if level==0 else 1))
    def test_graph_results(self):
        q=self.Q[0];ids,ds,n=self.graph.search(q,10,40)
        self.assertEqual(len(ids),10);self.assertEqual(len(set(ids)),10)
        self.assertGreater(n,0);self.assertTrue((np.diff(ds)>=0).all())
        np.testing.assert_allclose(ds,dist2(q,self.D[ids]),rtol=1e-6)
    def test_graph_ef(self):
        with self.assertRaises(ValueError):self.graph.search(self.Q[0],10,5)
    def test_deterministic_graph(self):
        other=TeachingHNSW(self.D,6,32)
        self.assertEqual(other.layers,self.graph.layers)
    def test_pq_shape(self):
        self.assertEqual(self.pq.codes.shape,(len(self.D),4));self.assertEqual(self.pq.reconstruct().shape,self.D.shape)
        self.assertLess(self.pq.codes.max(),8)
    def test_pq_adc(self):
        q=self.Q[0];np.testing.assert_allclose(self.pq.approx_distances(q),dist2(q,self.pq.reconstruct()),rtol=2e-6)
    def test_pq_rerank_all(self):
        q=self.Q[0];ids,d=self.pq.search(q,10,len(self.D),self.D)
        np.testing.assert_array_equal(ids,exact(self.D,q,10)[0])
    def test_pq_params(self):
        with self.assertRaises(ValueError):ProductQuantizer(self.D,3,4)
        with self.assertRaises(ValueError):self.pq.search(self.Q[0],10,5,self.D)
    def test_recall(self):
        self.assertEqual(recall_at_k([2,3],[1,2]),.5);self.assertIsNone(recall_at_k([],[]))
    def test_input(self):
        with self.assertRaises(ValueError):exact(self.D,[1,2],5)
        with self.assertRaises(ValueError):exact(self.D,np.full(16,np.nan),5)
    def test_ties(self):
        ids,_=topk([5,2,1],[.1,.1,.1],2);self.assertEqual(ids.tolist(),[1,2])
if __name__=="__main__":unittest.main()
