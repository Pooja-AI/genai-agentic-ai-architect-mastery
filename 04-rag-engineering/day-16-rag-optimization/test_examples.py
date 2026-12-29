import unittest
from dataclasses import replace
from examples import *

class OptimizationTests(unittest.TestCase):
    def test_cache_miss_hit(self):
        c=RetrievalCache();key=build_key("Maven clean verify")
        a,h=c.get(key,0);b,h2=c.get(key,1)
        self.assertFalse(h);self.assertTrue(h2);self.assertEqual(a,b)
        self.assertEqual(c.backend_calls,1)
    def test_exact_query(self):
        c=RetrievalCache();c.get(build_key("Maven verify"),0)
        self.assertFalse(c.get(build_key("maven verify"),1)[1])
    def test_ttl(self):
        c=RetrievalCache(ttl=5);k=build_key("Maven verify")
        c.get(k,0);self.assertFalse(c.get(k,5)[1])
    def test_before_expiry(self):
        c=RetrievalCache(ttl=5);k=build_key("Maven verify");c.get(k,0)
        self.assertTrue(c.get(k,4)[1])
    def test_principal(self):
        c=RetrievalCache();k=build_key("Maven verify");c.get(k,0)
        self.assertFalse(c.get(replace(k,principal="other"),1)[1])
    def test_tenant(self):
        c=RetrievalCache();k=build_key("Maven verify");c.get(k,0)
        self.assertFalse(c.get(replace(k,scope=Scope(tenant="B")),1)[1])
    def test_roles(self):
        c=RetrievalCache();k=build_key("Maven verify");c.get(k,0)
        self.assertFalse(c.get(replace(k,scope=Scope(roles=())),1)[1])
    def test_revision(self):
        c=RetrievalCache();k=build_key("Maven verify");c.get(k,0)
        self.assertFalse(c.get(replace(k,scope=Scope(revision="r14")),1)[1])
    def test_index(self):
        c=RetrievalCache();k=build_key("Maven verify");c.get(k,0)
        self.assertFalse(c.get(replace(k,index_version="i16"),1)[1])
    def test_policy(self):
        c=RetrievalCache();k=build_key("Maven verify");c.get(k,0)
        self.assertFalse(c.get(replace(k,policy_version="p2"),1)[1])
    def test_retriever_version(self):
        c=RetrievalCache();k=build_key("Maven verify");c.get(k,0)
        self.assertFalse(c.get(replace(k,retriever_version="v2"),1)[1])
    def test_k(self):
        c=RetrievalCache();k=build_key("Maven verify");c.get(k,0)
        self.assertFalse(c.get(replace(k,k=1),1)[1])
    def test_mode(self):
        c=RetrievalCache();k=build_key("Maven verify");c.get(k,0)
        self.assertFalse(c.get(replace(k,mode="baseline"),1)[1])
    def test_tamper_scope(self):
        c=RetrievalCache();k=build_key("Maven verify")
        c.entries[k]=(100,("foreign",))
        r,h=c.get(k,1);self.assertFalse(h);self.assertTrue(set(r)<=scoped_ids())
    def test_backend_scope(self):
        c=RetrievalCache()
        with self.assertRaises(PermissionError):c.get(build_key("policy"),1,backend=lambda *a,**k:["foreign"])
    def test_backend_too_many(self):
        c=RetrievalCache()
        with self.assertRaises(PermissionError):c.get(build_key("policy",k=1),1,backend=lambda *a,**k:["tree","pom"])
    def test_cache_immutable(self):
        c=RetrievalCache();k=build_key("Maven verify")
        a,_=c.get(k,0);a.append("foreign")
        b,_=c.get(k,1);self.assertNotIn("foreign",b)
    def test_evict(self):
        c=RetrievalCache(capacity=1);k=build_key("Maven verify")
        c.get(k,0);c.get(build_key("dependency tree"),1)
        self.assertFalse(c.get(k,2)[1])
    def test_invalidate(self):
        c=RetrievalCache();k=build_key("Maven verify");c.get(k,0)
        c.invalidate();self.assertFalse(c.get(k,1)[1])
    def test_clock(self):
        c=RetrievalCache();k=build_key("Maven verify");c.get(k,1)
        with self.assertRaises(ValueError):c.get(k,0)
    def test_empty_cache(self):
        c=RetrievalCache();key=build_key("zzzzunknown")
        c.get(key,0);c.get(key,1);self.assertEqual(c.backend_calls,2)
    def test_exact_spans(self):
        for s in claim_bundle("pr"):
            self.assertEqual(BY_ID["pr"].text[s["start"]:s["end"]],s["text"])
    def test_preserve_qualifier(self):
        p=pack_context(["pr"],mode="compressed")
        self.assertEqual(set(p["claim_ids"]),{"review","noself"})
    def test_atomic_skip(self):
        p=pack_context(["pr"],budget=1,mode="compressed")
        self.assertEqual(p["claim_ids"],[]);self.assertEqual(p["skipped"],["pr"])
    def test_budget(self):
        p=pack_context(["verify","pr"],budget=20,mode="compressed")
        self.assertLessEqual(p["words"],20)
    def test_scope_pack(self):
        with self.assertRaises(PermissionError):pack_context(["foreign"],mode="compressed")
    def test_stale_pack(self):
        with self.assertRaises(PermissionError):pack_context(["stale"],mode="full")
    def test_unverified(self):
        p=pack_context(["restricted"],scope=Scope(roles=("engineering","security")),mode="compressed")
        self.assertEqual(p["invalid"],["restricted"]);self.assertEqual(p["claim_ids"],[])
    def test_no_gold(self):self.assertIsNone(coverage(pack_context(["tree"]),[]))
    def test_compression(self):
        a=pack_context(["tree","pom","verify"]);b=pack_context(["tree","pom","verify"],mode="compressed")
        self.assertLess(b["words"],a["words"])
    def test_benchmark(self):
        a,b=[r for r in compression_benchmark()["summary"] if r["slice"]=="all"]
        self.assertEqual((a["words"],b["words"]),(61.5,43.9))
        self.assertEqual(a["coverage"],b["coverage"])
    def test_similarity_trap(self):
        a="Can an engineer approve their own pull request before merge?"
        b="Can an engineer not approve their own pull request before merge?"
        self.assertGreater(bow_cosine(a,b),.85)
    def test_semantic_guard(self):
        a="Can an engineer approve their own pull request before merge?"
        b="Can an engineer not approve their own pull request before merge?"
        x=Signature("policy","PR","r15","positive","read");y=replace(x,polarity="negative")
        self.assertFalse(semantic_candidate(b,a,build_key(b),build_key(a),y,x))
    def test_semantic_scope(self):
        q="Maven verify";x=Signature("policy","verify","r15","positive","read")
        self.assertFalse(semantic_candidate(q,q,build_key(q,principal="other"),build_key(q),x,x))
    def test_semantic_missing(self):
        q="Maven verify"
        self.assertFalse(semantic_candidate(q,q,build_key(q),build_key(q),None,None))
    def test_semantic_candidate(self):
        q="Maven verify";x=Signature("policy","verify","r15","positive","read")
        self.assertTrue(semantic_candidate(q,q,build_key(q),build_key(q),x,x))
    def test_workload(self):
        a,b=workload()["summary"]
        self.assertEqual((a["backend_calls"],b["backend_calls"]),(30,10))
        self.assertAlmostEqual(b["hit_rate"],2/3)
        self.assertEqual(a["coverage"],b["coverage"])
    def test_ttl_workload(self):
        self.assertEqual(workload(ttl=1)["summary"][1]["backend_calls"],30)
    def test_capacity_workload(self):
        self.assertEqual(workload(capacity=1)["summary"][1]["backend_calls"],30)
    def test_latency(self):
        self.assertEqual(model_latency(40,False,True)["total_ms"]-model_latency(40,True,True)["total_ms"],55)
    def test_cost(self):self.assertLess(model_cost(30,True,True)["dollars"],model_cost(50,False,False)["dollars"])
    def test_expectation(self):self.assertAlmostEqual(expected_latency(.7,100,10,3),40)
    def test_little(self):self.assertEqual(little_law(50,.4),20)
    def test_invalid(self):
        with self.assertRaises(ValueError):RetrievalCache(capacity=0)
if __name__=="__main__":unittest.main()
