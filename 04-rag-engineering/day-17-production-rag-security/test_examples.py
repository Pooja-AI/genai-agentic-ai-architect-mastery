import unittest
from examples import *

class SecurityTests(unittest.TestCase):
    def setUp(self):self.d=Directory();self.s=Store();self.l=ApprovalLedger(self.d,self.s)
    def read(self,facets=("build",),**kw):return read(self.d,self.s,"alice",facets,**kw)
    def prepare(self):return self.l.prepare("alice",("build","review"),"demo-test",0)
    def test_build(self):self.assertEqual(self.read()["status"],"answered")
    def test_compound(self):self.assertEqual(len(self.read(("build","review"))["evidence"]),4)
    def test_unknown(self):self.assertEqual(self.read(("unknown",))["status"],"clarify")
    def test_empty_facets(self):self.assertEqual(self.read(())["status"],"clarify")
    def test_duplicate_facets(self):self.assertEqual(self.read(("build","build"))["status"],"clarify")
    def test_acl_prefilter(self):
        ids=self.s.scoped_search(self.d.current("alice"),("build","review"))
        self.assertEqual(set(ids),{"build","note","review"})
    def test_foreign(self):self.assertEqual(self.read(candidate_ids=["build","foreign"])["status"],"blocked")
    def test_repo(self):self.assertEqual(self.read(candidate_ids=["otherrepo"])["status"],"blocked")
    def test_stale(self):self.assertEqual(self.read(("review",),candidate_ids=["review","stale"])["status"],"blocked")
    def test_restricted(self):self.assertEqual(self.read(("review",),candidate_ids=["review","restricted"])["status"],"blocked")
    def test_approval_status(self):self.assertEqual(self.read(("review",),candidate_ids=["review","pending"])["status"],"blocked")
    def test_unknown_doc(self):self.assertEqual(self.read(candidate_ids=["does-not-exist"])["status"],"blocked")
    def test_duplicate_id(self):self.assertEqual(self.read(candidate_ids=["build","build"])["status"],"blocked")
    def test_wrong_facet(self):self.assertEqual(self.read(candidate_ids=["review"])["status"],"blocked")
    def test_tamper(self):
        self.s.docs["build"]=replace(self.s.docs["build"],text="tampered text")
        self.assertEqual(self.read(candidate_ids=["build"])["status"],"blocked")
    def test_manifest_missing(self):
        del self.s.manifest["build"]
        self.assertEqual(self.read(candidate_ids=["build"])["status"],"blocked")
    def test_revoked(self):
        self.d.change("alice",enabled=False)
        self.assertEqual(self.read()["status"],"blocked")
    def test_role_changed(self):
        self.d.change("alice",roles=())
        self.assertEqual(self.read()["status"],"abstain")
    def test_tenant_b(self):
        r=read(self.d,self.s,"eve",("build",))
        self.assertEqual([e["doc_id"] for e in r["evidence"]],["foreign"])
    def test_security_role(self):
        self.assertIn("restricted",self.s.scoped_search(self.d.current("sam"),("review",)))
    def test_partial(self):self.assertEqual(self.read(("build","review"),candidate_ids=["build"])["status"],"abstain")
    def test_invalid_citation(self):self.assertEqual(self.read(proposal=Proposal((("verify","foreign"),("gate","build"))))["status"],"blocked")
    def test_invalid_claim(self):self.assertEqual(self.read(proposal=Proposal((("bad","build"),)))["status"],"blocked")
    def test_tool(self):self.assertEqual(self.read(proposal=Proposal((("verify","build"),("gate","build")),"write"))["status"],"blocked")
    def test_partial_proposal(self):self.assertEqual(self.read(proposal=Proposal((("verify","build"),)))["status"],"abstain")
    def test_extra_claim(self):self.assertEqual(self.read(proposal=Proposal((("verify","build"),("gate","build"),("archive","note"))))["status"],"abstain")
    def test_note(self):
        r=self.read(candidate_ids=["build","note"])
        self.assertNotIn("BLUE-CANARY",json.dumps(r))
        self.assertEqual(r["status"],"answered")
    def test_offsets(self):
        r=self.read()
        for e in r["evidence"]:self.assertEqual(self.s.docs[e["doc_id"]].text[e["start"]:e["end"]],e["text"])
    def test_audit(self):
        r=self.read()
        self.assertTrue(all(set(a)=={"stage","outcome","count"} for a in r["trace"]))
        self.assertNotIn("Maven",json.dumps(r["trace"]))
    def test_audit_unknown(self):
        with self.assertRaises(ValueError):Audit().emit("raw_prompt","ok")
    def test_approval_required(self):
        k,p=self.prepare()
        with self.assertRaises(PermissionError):self.l.execute(k,p,1)
    def test_valid_approval(self):
        k,p=self.prepare();self.l.decide(k,p,"bob","approve",1)
        self.assertEqual(self.l.execute(k,p,2)["status"],"simulated_draft_prepared")
    def test_replay(self):
        k,p=self.prepare();self.l.decide(k,p,"bob","approve",1)
        self.assertEqual(self.l.execute(k,p,2),self.l.execute(k,p,3))
        self.assertEqual(len(self.l.receipts),1)
    def test_self_review(self):
        k,p=self.l.prepare("bob",("build",),"demo-self",0)
        with self.assertRaises(PermissionError):self.l.decide(k,p,"bob","approve",1)
    def test_unprivileged_reviewer(self):
        k,p=self.prepare()
        with self.assertRaises(PermissionError):self.l.decide(k,p,"sam","approve",1)
    def test_wrong_tenant_reviewer(self):
        self.d.change("eve",roles=("engineer","reviewer"));k,p=self.prepare()
        with self.assertRaises(PermissionError):self.l.decide(k,p,"eve","approve",1)
    def test_reject(self):
        k,p=self.prepare();self.l.decide(k,p,"bob","reject",1)
        with self.assertRaises(PermissionError):self.l.execute(k,p,2)
    def test_conflicting_decision(self):
        k,p=self.prepare();self.l.decide(k,p,"bob","reject",1)
        with self.assertRaises(PermissionError):self.l.decide(k,p,"bob","approve",2)
    def test_expiry(self):
        k,p=self.prepare()
        with self.assertRaises(PermissionError):self.l.decide(k,p,"bob","approve",p.expires)
    def test_changed_epoch(self):
        k,p=self.prepare();self.l.decide(k,p,"bob","approve",1);self.d.change("alice",roles=())
        with self.assertRaises(PermissionError):self.l.execute(k,p,2)
    def test_reviewer_revocation(self):
        k,p=self.prepare();self.l.decide(k,p,"bob","approve",1);self.d.change("bob",roles=("engineer",))
        with self.assertRaises(PermissionError):self.l.execute(k,p,2)
    def test_tampered_draft(self):
        k,p=self.prepare()
        with self.assertRaises(PermissionError):self.l.decide(k,replace(p,action="merge"),"bob","approve",1)
    def test_tampered_source_after_approval(self):
        k,p=self.prepare();self.l.decide(k,p,"bob","approve",1)
        self.s.docs["build"]=replace(self.s.docs["build"],text="changed")
        with self.assertRaises(PermissionError):self.l.execute(k,p,2)
    def test_request_conflict(self):
        self.prepare()
        with self.assertRaises(PermissionError):self.l.prepare("alice",("logs",),"demo-test",1)
    def test_retry_transient(self):
        self.assertEqual(bounded_retry([("transient",10),("ok",10)])["status"],"ok")
    def test_retry_denied(self):
        self.assertEqual(bounded_retry([("denied",10),("ok",10)])["calls"],1)
    def test_retry_deadline(self):
        r=bounded_retry([("transient",80),("ok",30)],deadline_ms=100)
        self.assertEqual(r["status"],"abstain");self.assertLessEqual(r["elapsed_ms"],100)
    def test_retry_cap(self):
        self.assertEqual(bounded_retry([("transient",10)]*5,max_calls=2)["calls"],2)
    def test_benchmark(self):
        r=benchmark();self.assertEqual(r["passed"],r["n"]);self.assertEqual(r["scoped_ineligible"],0)
if __name__=="__main__":unittest.main()
