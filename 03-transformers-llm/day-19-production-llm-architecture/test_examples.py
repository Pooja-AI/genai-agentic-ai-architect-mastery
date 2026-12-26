import unittest
from examples import *
class TestArchitecture(unittest.TestCase):
    def test_traffic(self):
        self.assertEqual(traffic(3,4,1200,150),dict(calls_per_s=12,input_tokens_per_s=14400,output_tokens_per_s=1800))
    def test_zone(self):
        a=zone_capacity(12,2.5)
        self.assertEqual(a['total_replicas'],9)
        self.assertEqual(a['degraded_capacity'],12)
        self.assertEqual(zone_capacity(12,2.5,gpus_per_replica=2)['total_gpus'],18)
        with self.assertRaises(ValueError): zone_capacity(12,2.5,zones=1,lost_zones=1)
    def test_queues(self):
        self.assertEqual(littles_law(12,2.5),30)
        self.assertAlmostEqual(mm1(1.8,2.5)['mean_w'],1/.7)
        self.assertFalse(mm1(2.5,2.5)['stable'])
        a=[24]*60+[12]*70; c=[18]*130
        n=queue_simulation(a,c,10000); b=queue_simulation(a,c,60)
        self.assertEqual(n[59]['queued'],360)
        self.assertEqual(n[119]['queued'],0)
        self.assertEqual(sum(r['rejected'] for r in b),300)
        self.assertEqual(b[69]['queued'],0)
        for rows in (n,b):
            self.assertEqual(sum(a),sum(r['completed']+r['rejected'] for r in rows)+rows[-1]['queued'])
    def test_slo(self):
        self.assertAlmostEqual(budget(1_000_000,.999,50_000,500)['allowed_bad'],1000)
        self.assertAlmostEqual(budget(1_000_000,.999,50_000,500)['burn_rate'],10)
        self.assertAlmostEqual(series_availability([.9999,.999,.9995]),.99840064995)
        self.assertAlmostEqual(redundant_availability([.99,.99]),.9999)
    def test_cost(self):
        r=cost_per_success(3,.95,9,2,4)
        self.assertEqual(r['successful_tasks_hour'],10260)
        self.assertAlmostEqual(r['cost_per_success'],22/10260)
        self.assertAlmostEqual(managed_cost(1200,150,4,.5,2,.95)['cost_per_attempt'],.0036)
    def test_canary(self):
        c=canary_difference(960,1000,950,1000)
        self.assertAlmostEqual(c['difference'],-.01)
        self.assertLess(c['lower'],-.01)
        self.assertGreater(c['upper'],0)
    def test_route(self):
        r=[Route('small',.94,True,frozenset({'A'}),frozenset({'qa'}),.001),
           Route('large',.98,True,frozenset({'A'}),frozenset({'qa','tool-json'}),.004),
           Route('down',.99,False,frozenset({'A'}),frozenset({'tool-json'}),.0001)]
        self.assertEqual(choose_model(r,'A','qa',.9,.005),'small')
        self.assertEqual(choose_model(r,'A','tool-json',.96,.005),'large')
        self.assertIsNone(choose_model(r,'B','qa',.9,.005))
        self.assertIsNone(choose_model(r,'A','tool-json',.96,.002))
if __name__=='__main__': unittest.main()
