import unittest
from examples import *
class TestModuleRevision(unittest.TestCase):
    def test_cosine(self):
        self.assertAlmostEqual(cosine([1,2],[2,1]),.8)
        with self.assertRaises(ValueError): cosine([0,0],[2,1])
    def test_ce(self):
        self.assertAlmostEqual(cross_entropy([[2,1,0]],[0]),log(1+exp(-1)+exp(-2)))
        self.assertTrue(np.isfinite(cross_entropy([[10000.,9999.]],[0])))
    def test_gqa_cache(self):
        m=TinyDecoder()
        ids=[1,3,2,4,7]
        full,fc=m.forward(ids)
        pre,c=m.forward(ids[:3])
        rest,c=m.forward(ids[3:],c)
        self.assertEqual(fc[0][0].shape,(2,5,2))
        np.testing.assert_allclose(pre,full[:3],rtol=1e-10,atol=1e-10)
        np.testing.assert_allclose(rest,full[3:],rtol=1e-10,atol=1e-10)
        for (k,v),(fk,fv) in zip(c,fc):
            np.testing.assert_allclose(k,fk,atol=1e-10)
            np.testing.assert_allclose(v,fv,atol=1e-10)
    def test_causal(self):
        m=TinyDecoder()
        a,_=m.forward([1,2,3]); b,_=m.forward([1,2,9])
        np.testing.assert_allclose(a[:2],b[:2],atol=1e-10)
        with self.assertRaises(ValueError): m.forward([1]*33)
    def test_generation(self):
        m=TinyDecoder()
        self.assertEqual(m.greedy_generate([1,3,2],5,True),m.greedy_generate([1,3,2],5,False))
    def test_tuning(self):
        self.assertEqual(lora_params(4096,4096,8),65536)
        self.assertAlmostEqual(dpo_loss(-1,-4,-2,-3,.1),log(1+exp(-.2)))
    def test_sampling(self):
        p=top_p_probs([2,1,0,-1],1,.8)
        self.assertEqual(np.count_nonzero(p),2)
        self.assertAlmostEqual(sum(p),1)
    def test_quantization(self):
        q,s,deq=int8_roundtrip([-1,.3,1])
        self.assertEqual(q.tolist(),[-127,38,127])
        self.assertLessEqual(np.max(np.abs(deq-[-1,.3,1])),s/2)
    def test_capacity(self):
        self.assertEqual(kv_bytes_per_token(32,8,128,2),131072)
        self.assertEqual(kv_bytes_per_token(32,32,128,2)*4096/GIB,2)
        self.assertEqual(replica_plan(12,2.5,.8,3,1)['total'],9)
if __name__=='__main__': unittest.main()
