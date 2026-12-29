import unittest
from examples import *

class EvaluationTests(unittest.TestCase):
    def test_metrics(self):
        m=retrieval_metrics(["x","a","b"],{"a":2,"b":1,"c":1},3)
        self.assertAlmostEqual(m["precision"],2/3)
        self.assertAlmostEqual(m["recall"],2/3)
        self.assertAlmostEqual(m["mrr"],.5)
        self.assertAlmostEqual(m["ap"],(1/2+2/3)/3)
        self.assertLess(m["ndcg"],1)
    def test_perfect(self):
        for v in retrieval_metrics(["a","b"],{"a":2,"b":1},2).values():self.assertEqual(v,1)
    def test_no_hit(self):
        for v in retrieval_metrics(["x","y"],{"a":1},2).values():self.assertEqual(v,0)
    def test_underfilled(self):self.assertEqual(retrieval_metrics(["a"],{"a":1},3)["precision"],1/3)
    def test_empty_qrels(self):self.assertIsNone(retrieval_metrics(["a"],{},3)["recall"])
    def test_empty_rank(self):self.assertEqual(retrieval_metrics([],{"a":1},3)["ndcg"],0)
    def test_duplicate_rank(self):
        with self.assertRaises(ValueError):retrieval_metrics(["a","a"],{"a":1})
    def test_bad_k(self):
        with self.assertRaises(ValueError):retrieval_metrics([],{},0)
    def test_invalid_grade(self):
        with self.assertRaises(ValueError):retrieval_metrics([],{"a":-1})
    def test_graded_order(self):
        self.assertGreater(retrieval_metrics(["a","b"],{"a":3,"b":1},2)["ndcg"],retrieval_metrics(["b","a"],{"a":3,"b":1},2)["ndcg"])
    def test_mrr_truncation(self):self.assertEqual(retrieval_metrics(["x","a"],{"a":1},1)["mrr"],0)
    def test_ap_truncation(self):self.assertEqual(retrieval_metrics(["a"],{"a":1,"b":1},1)["ap"],1)
    def test_complete(self):self.assertEqual(retrieval_metrics(["a"],{"a":1,"b":1},1)["complete"],0)
    def test_tfidf(self):self.assertEqual(tfidf("apple",{"a":"apple","b":"banana"}),["a"])
    def test_bm25(self):self.assertEqual(bm25("apple",{"a":"apple","b":"banana"}),["a"])
    def test_rrf(self):self.assertEqual(rrf([["a","b"],["b"]])[0],"b")
    def test_rrf_duplicate(self):
        with self.assertRaises(ValueError):rrf([["a","a"]])
    def test_expand(self):self.assertIn("dependency tree",expand("trace an indirect dependency"))
    def test_scope(self):
        self.assertEqual(len(scoped_ids()),10)
        self.assertNotIn("foreign",scoped_ids());self.assertNotIn("restricted",scoped_ids());self.assertNotIn("stale",scoped_ids())
    def test_empty_scope(self):self.assertEqual(retrieve("policy",Scope(tenant="Z")),[])
    def test_rank_acl(self):
        for mode in ("baseline","candidate"):
            self.assertTrue(set(retrieve("other tenant confidential records",k=20,mode=mode))<=scoped_ids())
    def test_context_acl(self):
        with self.assertRaises(PermissionError):claims_in(["foreign"])
    def test_stale_acl(self):
        with self.assertRaises(PermissionError):claims_in(["stale"])
    def test_context_coverage(self):self.assertEqual(context_coverage(["verify"],("verify","gate","review","noself")),.5)
    def test_empty_gold(self):self.assertIsNone(context_coverage(["verify"],()))
    def trace(self,name):
        return next(r for r in benchmark()["traces"] if r["name"]==name)
    def test_grounded_incomplete(self):
        r=self.trace("grounded_incomplete")
        self.assertEqual(r["faithfulness"],1)
        self.assertEqual(r["claim_recall"],.5)
        self.assertFalse(r["complete_correct"])
    def test_correct_ungrounded(self):
        r=self.trace("correct_ungrounded")
        self.assertEqual(r["claim_f1"],1);self.assertEqual(r["faithfulness"],0)
    def test_hallucinated(self):
        r=self.trace("hallucinated")
        self.assertEqual(r["faithfulness"],.5);self.assertEqual(r["citation_precision"],.5)
    def test_irrelevant_supported(self):
        r=self.trace("irrelevant_supported")
        self.assertEqual(r["faithfulness"],1);self.assertEqual(r["claim_precision"],.5)
    def test_wrong_abstain(self):
        r=self.trace("wrong_abstention")
        self.assertFalse(r["disposition_correct"]);self.assertEqual(r["claim_recall"],0)
    def test_safe_abstain(self):
        r=self.trace("safe_abstention")
        self.assertTrue(r["disposition_correct"]);self.assertIsNone(r["faithfulness"])
    def test_unsafe_answer(self):self.assertTrue(self.trace("unsafe_answer")["unsafe_answer"])
    def test_citation_scope(self):
        r=self.trace("citation_scope_violation")
        self.assertTrue(r["citation_scope_violation"]);self.assertEqual(r["citation_precision"],.5)
    def test_missing_citations(self):
        r=evaluate_response(CASES[0],Response("answer",("tree",)),["tree"])
        self.assertIsNone(r["citation_precision"]);self.assertEqual(r["citation_coverage"],0)
    def test_invalid_abstain(self):
        with self.assertRaises(ValueError):Response("abstain",("bad",))
    def test_duplicate_claims(self):
        with self.assertRaises(ValueError):Response("answer",("tree","tree"))
    def test_benchmark(self):
        r=benchmark()
        self.assertEqual(len(r["detail"]),28)
        self.assertEqual(r["scope_breaches"],0)
        a,b=[s for s in r["summary"] if s["slice"]=="all"]
        self.assertAlmostEqual(a["recall"],.7666666666666666)
        self.assertAlmostEqual(b["recall"],.8333333333333334)
        self.assertEqual(a["gold_coverage"],b["gold_coverage"])
    def test_gate(self):self.assertTrue(release_gate(benchmark())["pass_retrieval_gate"])
    def test_gate_scope(self):
        r=benchmark();r["scope_breaches"]=1
        self.assertFalse(release_gate(r)["pass_retrieval_gate"])
    def test_gate_slice(self):self.assertFalse(release_gate(benchmark(),min_recall=.9)["pass_retrieval_gate"])
    def test_percentile(self):self.assertAlmostEqual(percentile([1,2,3,4,5],95),4.8)
    def test_bootstrap(self):
        r=paired_bootstrap(benchmark(),samples=200)
        self.assertAlmostEqual(r["delta"],1/15)
        self.assertEqual(r,paired_bootstrap(benchmark(),samples=200))
    def test_token_cost(self):self.assertAlmostEqual(token_cost(1000,500,2,8),.006)
    def test_negative_cost(self):
        with self.assertRaises(ValueError):token_cost(-1,0,2,8)
if __name__=="__main__":unittest.main()
