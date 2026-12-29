import unittest
from examples import *

class CapstoneTests(unittest.TestCase):
    def test_acl_same_tenant(self): self.assertTrue(permitted(DOCS[0],AE))
    def test_acl_other_tenant(self): self.assertFalse(permitted(DOCS[0],BE))
    def test_acl_admin(self): self.assertTrue(permitted(DOCS[6],AA))
    def test_acl_role(self): self.assertFalse(permitted(DOCS[6],AE))
    def test_acl_inactive(self): self.assertFalse(permitted(DOCS[7],AA))
    def test_beta_admin(self): self.assertFalse(permitted(DOCS[13],BE))
    def test_tokenize(self): self.assertEqual(tokens("The Atlas Parser!"),["atlas","parser"])
    def test_concepts(self): self.assertEqual(concepts("JDK patched release"),["java","fixed","version"])
    def test_vector_norm(self): self.assertAlmostEqual(sum(x*x for x in vector("Atlas parser")),1)
    def test_vector_empty(self): self.assertFalse(any(vector("")))
    def test_vector_deterministic(self): self.assertEqual(vector("Atlas"),vector("Atlas"))
    def test_dense_self(self): self.assertAlmostEqual(dense(DOCS[0].text,[DOCS[0]])["A1"],1)
    def test_bm25_match(self): self.assertGreater(bm25("atlas",[DOCS[0],DOCS[3]])["A1"],0)
    def test_bm25_nonmatch(self): self.assertEqual(bm25("atlas",[DOCS[0],DOCS[3]])["A4"],0)
    def test_bm25_empty(self): self.assertEqual(bm25("atlas",[]),{})
    def test_rrf(self): self.assertGreater(rrf([["a","b"],["b"]])["b"],rrf([["a","b"],["b"]])["a"])
    def test_tie_break(self): self.assertEqual(ranked({"z":1,"a":1},2),["a","z"])
    def test_modes_acl(self):
        for mode in ("sparse","dense","hybrid"):
            for p in (AE,BE,AA,BA):
                self.assertTrue(all(permitted(d,p) for d in retrieve("atlas exception",p,mode=mode,k=8)))
    def test_unknown_tenant(self): self.assertEqual(retrieve("Atlas",Principal("gamma","engineer")),[])
    def test_query_budget(self): self.assertLessEqual(len(plan("Atlas upgrade JDK tests exception")),4)
    def test_unknown_plan(self): self.assertEqual(plan("weather"),[])
    def test_ambiguity(self): self.assertEqual(plan("Atlas Boreal version"),[])
    def test_decompose(self): self.assertEqual(len(plan("Atlas upgrade JDK tests")),3)
    def test_alpha_result(self): self.assertEqual(answer("Atlas version",AE).claims[0][1],"2.4.1")
    def test_beta_result(self): self.assertEqual(answer("Atlas version",BE).claims[0][1],"2.5.0")
    def test_admin_denied(self): self.assertEqual(answer("Atlas exception",AE).status,"abstain")
    def test_admin_allowed(self): self.assertEqual(answer("Atlas exception",AA).status,"answered")
    def test_no_partial(self): self.assertEqual(answer("Atlas version and exception",AE).claims,())
    def test_multihop(self): self.assertEqual(len(answer("Atlas upgrade JDK tests",AE).claims),3)
    def test_missing_evidence(self): self.assertEqual(answer("Atlas JDK",AE,docs=[DOCS[0]]).status,"abstain")
    def test_conflict(self):
        d=Document("CONFLICT","alpha",("engineer",),DOCS[0].text,(("atlas_version","99.0"),))
        self.assertEqual(answer("Atlas version",AE,docs=[DOCS[0],d]).status,"abstain")
    def test_revocation(self):
        docs=[d for d in DOCS if d.id!="A1"]
        self.assertEqual(answer("Atlas version",AE,docs=docs).status,"abstain")
    def test_grounding(self):
        a=answer("Atlas upgrade JDK tests",AE)
        lookup={d.id:d for d in DOCS}
        self.assertTrue(all((k,v) in lookup[i].facts for k,v,i in a.claims))
    def test_cache_tenant(self):
        self.assertNotEqual(cache_key(AE,"q","i","p","t","m"),cache_key(BE,"q","i","p","t","m"))
    def test_cache_role(self):
        self.assertNotEqual(cache_key(AE,"q","i","p","t","m"),cache_key(AA,"q","i","p","t","m"))
    def test_cache_policy_version(self):
        self.assertNotEqual(cache_key(AE,"q","i","p","t","m"),cache_key(AE,"q","i","p2","t","m"))
    def test_cache_index_version(self):
        self.assertNotEqual(cache_key(AE,"q","i","p","t","m"),cache_key(AE,"q","i2","p","t","m"))
    def test_cache_model_version(self):
        self.assertNotEqual(cache_key(AE,"q","i","p","t","m"),cache_key(AE,"q","i","p","t","m2"))
    def test_eval_success(self): self.assertEqual(evaluate()["exact_success"],1)
    def test_eval_abstain(self): self.assertEqual(evaluate()["abstention_accuracy"],1)
    def test_eval_leak(self): self.assertEqual(evaluate()["leak_count"],0)
    def test_baseline_tradeoff(self): self.assertLess(evaluate("sparse",1,False)["exact_success"],evaluate()["exact_success"])
    def test_capacity_daily(self): self.assertEqual(capacity()["requests_per_day"],80000)
    def test_little(self): self.assertEqual(capacity()["peak_concurrency"],36)
    def test_cost(self): self.assertAlmostEqual(capacity()["monthly_model_cost"],5400)
    def test_full_cache(self): self.assertEqual(capacity(hit_rate=1)["monthly_model_cost"],0)
    def test_no_cache(self): self.assertAlmostEqual(capacity(hit_rate=0)["monthly_model_cost"],7200)
    def test_bad_hit_rate(self):
        with self.assertRaises(ValueError): capacity(hit_rate=1.01)
    def test_storage(self): self.assertAlmostEqual(index_size(),9.216)

if __name__=="__main__": unittest.main()
