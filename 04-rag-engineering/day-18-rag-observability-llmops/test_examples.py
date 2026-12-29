import unittest
from dataclasses import replace
from examples import *

class ObservabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events,cls.spans,cls.summary=replay()
    def test_replay_size(self):self.assertEqual(len(self.events),360)
    def test_trace_ids_unique(self):self.assertEqual(len({e.trace_id for e in self.events}),360)
    def test_trace_tree(self):
        e,s=simulate(2,"baseline");r=validate_trace(s)
        self.assertEqual(r.duration,e.latency_ms)
    def test_parallel_branches(self):
        e,s=simulate(2,"baseline")
        by={x.name:x for x in s}
        self.assertEqual(by["lexical"].start_ms,by["vector"].start_ms)
        self.assertEqual(by["retrieve"].duration,max(by["lexical"].duration,by["vector"].duration))
        self.assertGreater(by["lexical"].duration+by["vector"].duration,by["retrieve"].duration)
    def test_orphan(self):
        _,s=simulate(2,"baseline")
        with self.assertRaises(ValueError):validate_trace([replace(s[0],parent_id="a"*16)]+s[1:])
    def test_duplicate(self):
        _,s=simulate(2,"baseline")
        with self.assertRaises(ValueError):validate_trace(s+[s[0]])
    def test_mixed_trace(self):
        _,s=simulate(2,"baseline")
        with self.assertRaises(ValueError):validate_trace([replace(s[0],trace_id="f"*32)]+s[1:])
    def test_child_outside_parent(self):
        _,s=simulate(2,"baseline")
        with self.assertRaises(ValueError):validate_trace([replace(s[0],end_ms=9999)]+s[1:])
    def test_cycle(self):
        _,s=simulate(2,"baseline")
        with self.assertRaises(ValueError):validate_trace([replace(s[0],parent_id=s[0].span_id)]+s[1:])
    def test_no_root(self):
        _,s=simulate(2,"baseline")
        with self.assertRaises(ValueError):validate_trace(s[:-1])
    def test_invalid_stage(self):
        _,s=simulate(2,"baseline")
        with self.assertRaises(ValueError):replace(s[0],name="raw prompt text")
    def test_invalid_duration(self):
        _,s=simulate(2,"baseline")
        with self.assertRaises(ValueError):replace(s[0],end_ms=-1)
    def test_percentile(self):self.assertAlmostEqual(percentile([1,2,3,4,5],95),4.8)
    def test_percentile_empty(self):self.assertIsNone(percentile([],95))
    def test_percentile_boundary(self):self.assertEqual(percentile([1,2,3],100),3)
    def test_invalid_percentile(self):
        with self.assertRaises(ValueError):percentile([1],110)
    def test_denied_exclusion(self):
        e,s=simulate(0,"baseline");m=metrics([e])
        self.assertFalse(e.authorized);self.assertEqual(m["denied"],1)
        self.assertIsNone(m["slo_rate"])
    def test_abstain_slo(self):
        e,s=simulate(11,"baseline")
        self.assertEqual(e.outcome,"abstain");self.assertTrue(slo_good(e))
    def test_slo_timeout(self):
        e=next(e for e in self.events if e.outcome=="timeout")
        self.assertFalse(slo_good(e));self.assertIsNone(e.model_ttft_ms)
    def test_latency_threshold(self):
        e,s=simulate(2,"baseline")
        self.assertTrue(slo_good(e,1000));self.assertFalse(slo_good(e,1))
    def test_cache(self):
        e,s=simulate(1,"baseline")
        self.assertTrue(e.cache_hit);self.assertEqual(e.retrieval_calls,0)
        self.assertNotIn("retrieve",[x.name for x in s])
    def test_model_ttft(self):
        e,s=simulate(2,"baseline")
        self.assertGreater(e.model_ttft_ms,0)
        self.assertLess(e.model_ttft_ms,e.latency_ms)
    def test_tokens_cost(self):
        e,s=simulate(2,"baseline")
        self.assertAlmostEqual(e.modeled_cost,(2*e.input_tokens+8*e.output_tokens)/1e6+e.retrieval_calls*.0002)
    def test_missing_quality(self):
        e=next(e for e in self.events if not e.sampled_eval)
        self.assertIsNone(e.supported_claims)
        self.assertIsNone(metrics([e])["faithfulness"])
    def test_denominator_quality(self):
        m=self.summary[0]
        self.assertEqual(m["eval_answerable_n"],32)
        self.assertEqual(m["faithfulness_n"],31)
    def test_quality_decline(self):
        a,b,c=self.summary
        self.assertLess(b["faithfulness"],a["faithfulness"])
        self.assertLess(b["fact_coverage"],a["fact_coverage"])
        self.assertEqual(c["fact_coverage"],a["fact_coverage"])
    def test_unknown_answer_rate(self):
        self.assertEqual(self.summary[0]["unknown_answer_rate"],0)
        self.assertGreater(self.summary[1]["unknown_answer_rate"],.05)
    def test_policy_separate(self):
        self.assertEqual(self.summary[1]["policy_violations"],1)
        self.assertEqual(self.summary[0]["policy_violations"],0)
    def test_burn_rate(self):
        a=[e for e in self.events if e.phase=="baseline"]
        self.assertAlmostEqual(burn_rate(a), (1/110)/.01)
    def test_burn_empty(self):self.assertIsNone(burn_rate([]))
    def test_burn_target(self):
        with self.assertRaises(ValueError):burn_rate([],1)
    def test_alerts(self):
        a,b,c=self.summary
        self.assertEqual(a["alert_names"],[])
        self.assertIn("slo_burn_high",b["alert_names"])
        self.assertIn("security_violation",b["alert_names"])
        self.assertIn("fact_coverage_low",b["alert_names"])
        self.assertEqual(c["alert_names"],[])
    def test_min_samples(self):
        self.assertIn("quality_sample_insufficient",alerts([]))
        self.assertNotIn("slo_burn_high",alerts([]))
    def test_sampling_errors(self):
        for e in self.events:
            if e.outcome in ("error","timeout"):self.assertTrue(keep_trace(e,head_rate=0))
    def test_sampling_normal(self):
        e=next(e for e in self.events if e.outcome=="answered" and e.latency_ms<750 and not e.policy_violation)
        self.assertFalse(keep_trace(e,head_rate=0));self.assertTrue(keep_trace(e,head_rate=1))
    def test_sampled_trace_complete(self):
        by=defaultdict(list)
        for s in self.spans:by[s.trace_id].append(s)
        for spans in by.values():validate_trace(spans)
    def test_sampling_not_denominator(self):self.assertEqual(self.summary[0]["n"],120)
    def test_safe_serialization(self):
        e,s=simulate(2,"baseline")
        payload=json.loads(serialize_event(e))
        self.assertEqual(set(payload),set(asdict(e)))
        self.assertFalse({"prompt","response","secret","user_id","tenant_id"}&set(payload))
    def test_no_bad_route(self):
        e,s=simulate(2,"baseline")
        with self.assertRaises(ValueError):replace(e,route="untrusted raw content")
    def test_invalid_count(self):
        e,s=simulate(2,"baseline")
        with self.assertRaises(ValueError):replace(e,input_tokens=-1)
    def test_invalid_cost(self):
        e,s=simulate(2,"baseline")
        with self.assertRaises(ValueError):replace(e,modeled_cost=float("nan"))
    def test_invalid_quality(self):
        e=next(e for e in self.events if e.sampled_eval)
        with self.assertRaises(ValueError):replace(e,recovered_facts=e.gold_facts+1)
    def test_unknown_quality_not_zero(self):
        e=next(e for e in self.events if not e.sampled_eval)
        with self.assertRaises(ValueError):replace(e,recovered_facts=0)
    def test_stage_regression(self):
        rows={(r["phase"],r["stage"]):r for r in stage_metrics(self.events)}
        self.assertGreater(rows[("regression","vector")]["p95_ms"],rows[("baseline","vector")]["p95_ms"]+200)
    def test_rollback(self):
        a,b,c=self.summary
        self.assertEqual(a["p95_ms"],c["p95_ms"])
        self.assertGreater(b["p95_ms"],a["p95_ms"])
if __name__=="__main__":unittest.main()
