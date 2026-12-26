import unittest
from dataclasses import replace
from examples import *
class TestHierarchy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.store=Store()
    def test_counts(self):self.assertEqual(len(self.store.spans),37);self.assertEqual(len(self.store.allowed(Scope())),31)
    def test_parent_mapping(self):self.assertEqual(self.store.spans["tree_cmd"].parent,"tree")
    def test_offsets(self):
        for s in self.store.spans.values():self.assertEqual(self.store.raw[s.parent][s.start:s.end],s.text)
    def test_parent_rechecks_acl(self):self.assertNotIn("tree_private",self.store.parent_ids("tree",Scope()))
    def test_parent_omits_secret(self):self.assertNotIn("Privileged exception",self.store.documents(Scope(),"parent")["tree"])
    def test_root_omits_secret(self):self.assertNotIn("Privileged exception",self.store.documents(Scope(),"root")["dependencies"])
    def test_foreign(self):self.assertNotIn("foreign_secret",self.store.allowed(Scope()))
    def test_revision(self):self.assertNotIn("stale_cmd",self.store.allowed(Scope()))
    def test_missing_qualifier(self):self.assertNotIn("mixed_anchor",self.store.allowed(Scope()))
    def test_allowed_security(self):self.assertIn("mixed_anchor",self.store.allowed(Scope(roles=("engineering","security"))))
    def test_bundle(self):self.assertEqual(self.store.require_bundle("tree_cmd",Scope()),["tree_cmd","tree_scope"])
    def test_bundle_denial(self):
        with self.assertRaises(PermissionError):self.store.require_bundle("mixed_anchor",Scope())
    def test_citation_scope(self):
        with self.assertRaises(PermissionError):self.store.citation("tree_private",Scope())
    def test_citation_offset(self):
        c=self.store.citation("tree_scope",Scope())
        self.assertEqual(self.store.raw[c["parent"]][c["start"]:c["end"]],self.store.spans["tree_scope"].text)
        self.assertEqual(c["revision"],"r1")
    def test_pack_dedup(self):
        out=pack(self.store,[["tree_cmd","tree_scope"],["tree_cmd"]],Scope(),100)
        self.assertEqual(out["ids"],["tree_cmd","tree_scope"])
    def test_pack_atomic(self):
        out=pack(self.store,[["tree_cmd","tree_scope"]],Scope(),words(self.store.spans["tree_cmd"].text))
        self.assertEqual(out["ids"],[]);self.assertEqual(out["skipped_groups"],1)
    def test_pack_reject(self):
        with self.assertRaises(PermissionError):pack(self.store,[["foreign_secret"]],Scope(),90)
    def test_budget(self):
        for q,g,s in GOLD:
            for m in MODES:self.assertLessEqual(retrieve(self.store,q,mode=m,budget=50)["words"],50)
    def test_per_mode_security(self):
        for m in MODES:
            x=retrieve(self.store,"Maven dependency tree",mode=m)
            self.assertTrue(set(x["ids"])<=self.store.allowed(Scope()))
    def test_child_incomplete(self):
        x=retrieve(self.store,"Maven dependency tree transitive path",mode="child",k=1)
        self.assertIn("tree_cmd",x["incomplete_anchors"])
    def test_compressed_complete(self):
        for q,g,s in GOLD:self.assertFalse(retrieve(self.store,q,mode="compressed")["incomplete_anchors"])
    def test_parent_complete(self):
        for q,g,s in GOLD:
            for m in ("parent","small_to_large","topdown"):self.assertFalse(retrieve(self.store,q,mode=m)["incomplete_anchors"])
    def test_unknown_mode(self):
        with self.assertRaises(ValueError):retrieve(self.store,"Maven",mode="bad")
    def test_empty_scope(self):self.assertEqual(retrieve(self.store,"Maven",Scope(tenant="NONE"))["ids"],[])
    def test_bad_budget(self):
        with self.assertRaises(ValueError):retrieve(self.store,"Maven",budget=0)
    def test_bm25(self):self.assertEqual(bm25("dependency tree",{"a":"dependency tree","b":"build"})[0][0],"a")
    def test_bm25_empty(self):self.assertEqual(bm25("java",{}),[])
    def test_root_pruning(self):
        q="Maven clean verify and pull request reviewer approval"
        a=retrieve(self.store,q,mode="topdown");self.assertEqual(len(a["trace"][0]["ids"]),1)
        roots={self.store.parents[self.store.spans[i].parent].root for i in a["ids"]};self.assertLessEqual(len(roots),1)
    def test_duplicate(self):
        r,p,s,raw=fixture()
        with self.assertRaises(ValueError):Store(r,p,s+[s[0]],raw)
    def test_bad_link(self):
        r,p,s,raw=fixture();s[0]=replace(s[0],requires=("unknown",))
        with self.assertRaises(ValueError):Store(r,p,s,raw)
    def test_cycle(self):
        r,p,s,raw=fixture();s[1]=replace(s[1],requires=("tree_cmd",))
        with self.assertRaises(ValueError):Store(r,p,s,raw)
    def test_bad_offset(self):
        r,p,s,raw=fixture();s[0]=replace(s[0],start=1)
        with self.assertRaises(ValueError):Store(r,p,s,raw)
    def test_metrics(self):
        for r in evaluate(self.store)["summary"]:self.assertTrue(0<=r["recall"]<=1 and 0<=r["complete"]<=1)
    def test_strict_context_budget(self):
        x=retrieve(self.store,"Maven dependency tree transitive path",mode="small_to_large",k=1,budget=20)
        self.assertEqual(x["ids"],[]);self.assertEqual(x["skipped_groups"],1)
    def test_render_context(self):
        out=retrieve(self.store,"Maven dependency tree",mode="compressed")
        for e in render_context(self.store,out):
            c=e["citation"]
            self.assertEqual(self.store.raw[c["parent"]][c["start"]:c["end"]],e["text"])
    def test_render_reject_incomplete(self):
        out=retrieve(self.store,"Maven dependency tree transitive path",mode="child",k=1)
        with self.assertRaises(ValueError):render_context(self.store,out)
    def test_render_reject_scope(self):
        with self.assertRaises(PermissionError):render_context(self.store,{"ids":["tree_private"]})
if __name__=="__main__":unittest.main()
