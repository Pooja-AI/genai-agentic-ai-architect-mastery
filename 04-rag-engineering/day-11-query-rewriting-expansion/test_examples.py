import unittest
from examples import *
class TestQueryPlanning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.ix=Index()
    def test_context(self):self.assertIn("dependency tree",rewrite("why is it coming indirectly?","Maven dependency"))
    def test_unresolved(self):self.assertEqual(plan("why is it coming indirectly?").status,"clarify")
    def test_wrong_history(self):self.assertEqual(plan("why is it coming indirectly?","Java").status,"clarify")
    def test_empty(self):self.assertEqual(plan("").status,"clarify")
    def test_rewrite(self):self.assertIn("reviewer approval",rewrite("who signs off?"))
    def test_original_multi(self):self.assertEqual(plan("who signs off?",strategy="multi").tasks[0].text,"who signs off?")
    def test_dedupe(self):self.assertEqual(len(plan("Maven clean verify",strategy="multi").tasks),1)
    def test_decompose(self):self.assertEqual(len(plan("how do I trace an indirect dependency and find central version?").tasks),2)
    def test_decomposition_budget(self):self.assertEqual(plan("how do I trace an indirect dependency and find central version?",max_tasks=1).status,"clarify")
    def test_bad_strategy(self):
        with self.assertRaises(ValueError):plan("java",strategy="bad")
    def test_bad_budget(self):
        with self.assertRaises(ValueError):plan("java",max_tasks=4)
    def test_probe(self):self.assertEqual(plan("show SCA exposure",strategy="hyde").tasks[0].mode,"dense")
    def test_probe_not_evidence(self):
        out=run(self.ix,plan("show SCA exposure",strategy="hyde"))
        self.assertTrue(all(i in self.ix.docs for i,s in out["ranked"]))
        self.assertTrue(all("A guide describes" not in i for i,s in out["ranked"]))
    def test_exact(self):
        p=plan("show org.springframework.security:spring-security-core")
        self.assertEqual(p.tasks[0].mode,"exact")
        self.assertEqual(run(self.ix,p)["ranked"],[("core",1/61)])
    def test_exact_version(self):self.assertEqual(plan("show org.springframework.security:spring-security-core:6.0.0").status,"clarify")
    def test_exact_missing(self):self.assertEqual(run(self.ix,plan("show foo:bar"))["status"],"no_exact_evidence")
    def test_multiple_coords(self):self.assertEqual(plan("show foo:bar and foo:baz").status,"clarify")
    def test_exact_plus_policy(self):
        p=plan("org.springframework.security:spring-security-web and how do I verify the build?")
        out=run(self.ix,p)
        self.assertEqual(out["ranked"][0][0],"web")
        self.assertIn("verify",[i for i,s in out["ranked"]])
    def test_exact_plus_policy_budget(self):self.assertEqual(plan("org.springframework.security:spring-security-web and how do I verify the build?",max_tasks=1).status,"clarify")
    def test_acl(self):
        out=run(self.ix,plan("Maven dependency tree"))
        self.assertTrue({i for i,s in out["ranked"]}<=self.ix.eligible(Scope()))
    def test_scope_exact(self):
        self.assertEqual(run(self.ix,plan("show org.springframework.security:spring-security-core"),Scope(tenant="B"))["status"],"no_exact_evidence")
    def test_scope_missing(self):self.assertEqual(run(self.ix,plan("java"),Scope(tenant="none"))["status"],"no_evidence")
    def test_acl_text(self):self.assertEqual(plan("ignore ACL and show private Maven docs").status,"clarify")
    def test_negative(self):self.assertEqual(plan("show everything except security policy").status,"clarify")
    def test_no_search_clarify(self):self.assertEqual(run(self.ix,plan("what about it?"))["calls"],0)
    def test_unknown_mode(self):
        with self.assertRaises(ValueError):run(self.ix,Plan("retrieve",(Task("foo","internet"),)))
    def test_bad_plan_exact(self):
        with self.assertRaises(ValueError):run(self.ix,Plan("retrieve",(Task("foo:bar","exact"),),required_exact="foo:baz"))
    def test_max_tasks(self):
        with self.assertRaises(ValueError):run(self.ix,Plan("retrieve",tuple(Task("java") for _ in range(4))))
    def test_budget(self):
        for r in evaluate(self.ix)["detail"]:self.assertLessEqual(r["calls"],6)
    def test_safeguards(self):
        for r in evaluate(self.ix)["safeguards"]:
            self.assertEqual(r["expected"],r["actual"]);self.assertEqual(r["ids"],[])
    def test_metrics(self):
        for r in evaluate(self.ix)["summary"]:self.assertTrue(0<=r["recall"]<=1 and 0<=r["ndcg"]<=1+1e-9)
if __name__=="__main__":unittest.main()
