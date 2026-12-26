import unittest
from examples import *

class TestServing(unittest.TestCase):
    def test_latency(self):
        r=latency_metrics(0,[.8,.85,.91,.96,1])
        self.assertAlmostEqual(r['ttft'],.8)
        self.assertAlmostEqual(r['tpot'],.05)
        self.assertIsNone(latency_metrics(0,[1])['tpot'])
        self.assertEqual(percentile(list(range(1,101)),95),95)
        with self.assertRaises(ValueError): latency_metrics(0,[2,1])
    def test_goodput(self):
        r=throughput_metrics([(True,50,.5,.025)]*15+[(True,50,2,.025)]*3+[(False,0,None,None)]*2,10,1,.05)
        self.assertEqual(r['goodput'],1.5)
        self.assertEqual(r['output_tokens_per_s'],90)
        self.assertEqual(r['attainment'],.75)
    def test_capacity(self):
        kv=kv_bytes_per_token(32,8,128,2)
        self.assertEqual(kv,131072)
        r=capacity(24,8_000_000_000,2,3,kv,16,4096)
        self.assertEqual(r['ideal_requests'],12)
        self.assertEqual(r['block_tokens'],49952)
    def test_blocks(self):
        r=block_utilization([17,31,50],16)
        self.assertEqual(r['slots'],128)
        self.assertEqual(r['waste'],30)
        p=BlockPool(12)
        a=p.allocate('A',148)
        b=p.allocate('B',148,'A',128)
        self.assertEqual(a[:8],b[:8])
        self.assertEqual(len(p.ref),12)
        self.assertEqual(p.lookup('B',33),(b[2],1))
        with self.assertRaises(MemoryError): p.allocate('C',1)
        p.release('A')
        self.assertEqual(len(p.ref),10)
        p.release('B')
        self.assertEqual(len(p.free),12)
        self.assertEqual(reusable_prefix_tokens(list(range(70))+[99],list(range(70))+[100]),64)
    def test_scheduler(self):
        w=[Request('A',0,2),Request('B',0,5),Request('C',2,2)]
        s=simulate_batch(w,continuous=False)
        c=simulate_batch(w,continuous=True)
        self.assertEqual((s['steps'],c['steps']),(7,5))
        self.assertEqual((s['useful'],c['useful']),(9,9))
        self.assertAlmostEqual(s['occupancy'],9/14)
        self.assertAlmostEqual(c['occupancy'],.9)
        self.assertEqual(c['wait_to_first']['C'],1)
        self.assertEqual(simulate_batch([Request('D',3,1)])['steps'],4)
if __name__=='__main__':
    unittest.main()
