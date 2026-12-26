import unittest
import numpy as np
from dataclasses import replace
from pathlib import Path
from examples import *

class TestEmbeddings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.m=Models().fit()
    def test_normalize(self):
        np.testing.assert_allclose(normalize([[3,4],[0,0]]),[[.6,.8],[0,0]])
    def test_pool(self):
        np.testing.assert_allclose(mean_pool([[[1,2],[3,4],[99,99]],[[9,9],[8,8],[7,7]]],[[1,1,0],[0,0,0]]),[[2,3],[0,0]])
    def test_pool_shape(self):
        with self.assertRaises(ValueError):mean_pool([[1,2]],[[1]])
    def test_stable_ce(self):
        loss,p=stable_ce(np.array([[1000.,-1000.],[-1000.,1000.]]))
        self.assertAlmostEqual(loss,0);np.testing.assert_allclose(p.sum(axis=1),1)
    def test_ce_uniform(self):
        loss,_=stable_ce(np.zeros((3,3)));self.assertAlmostEqual(loss,np.log(3))
    def test_backprop(self):
        u=np.array([[.4,-.8,.6]]);g=np.array([[.3,1.,-.5]])
        numerical=np.zeros_like(u);eps=1e-6
        for i in range(3):
            x=u.copy();y=u.copy();x[0,i]+=eps;y[0,i]-=eps
            numerical[0,i]=((normalize(x)*g).sum()-(normalize(y)*g).sum())/(2*eps)
        np.testing.assert_allclose(norm_backward(u,g),numerical,atol=1e-6)
    def test_training(self):
        self.assertLess(np.mean(self.m.losses[-10:]),np.mean(self.m.losses[:10]))
    def test_shapes(self):
        self.assertEqual(self.m.encode(["build test"],"contrastive").shape,(1,8))
        self.assertEqual(self.m.encode(["build test"],"lsa").shape,(1,8))
        self.assertEqual(self.m.encode(["build test"],"sparse").shape[1],len(self.m.feat.vocabulary_))
    def test_dense_norm(self):
        for kind in ("contrastive","lsa"):
            self.assertAlmostEqual(np.linalg.norm(self.m.encode(["build test"],kind)),1)
    def test_query_document_different(self):
        self.assertFalse(np.allclose(self.m.encode(["build test"],side="query"),self.m.encode(["build test"],side="document")))
    def test_acl(self):
        idx=build_index(self.m,corpus(),"sparse")
        hits=search(self.m,idx,"build compile test",k=20)
        self.assertTrue(hits);self.assertTrue(all(d.tenant=="A" and d.roles==("engineering",) for d,s in hits))
        self.assertEqual(search(self.m,idx,"private","A",(),20),[])
    def test_mismatch(self):
        idx=build_index(self.m,corpus(),"contrastive")
        idx.signature="wrong-version"
        with self.assertRaises(ValueError):search(self.m,idx,"maven")
    def test_ood_query(self):
        for kind in ("sparse","lsa","contrastive"):
            self.assertEqual(search(self.m,build_index(self.m,corpus(),kind),"xyzzyqnotinvocab"),[])
    def test_eval(self):
        for row in evaluate(self.m):
            self.assertTrue(0<=row["recall1"]<=row["recall3"]<=1)
            self.assertTrue(0<=row["mrr"]<=1)
    def test_day03(self):
        docs=read_day03(Path(__file__).with_name("day03-sample-chunks.jsonl"))
        self.assertEqual(len(docs),16)
        idx=build_index(self.m,docs,"contrastive")
        self.assertEqual(idx.vectors.shape,(16,8))
        self.assertTrue(np.isfinite(idx.vectors).all())
    def test_fingerprint(self):
        self.assertEqual(self.m.signature("contrastive"),self.m.signature("contrastive"))
        self.assertNotEqual(self.m.signature("contrastive"),self.m.signature("lsa"))

if __name__=="__main__":unittest.main()
