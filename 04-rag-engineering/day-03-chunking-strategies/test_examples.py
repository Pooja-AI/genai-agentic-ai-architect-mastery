import unittest
from dataclasses import replace
from pathlib import Path
from examples import *

class TestChunking(unittest.TestCase):
    def setUp(self):
        self.records=records_fixture()
        self.r=self.records[0]
    def test_formula(self):
        for n in range(101):
            r=replace(self.r,text=" ".join(map(str,range(n))))
            for size,overlap in [(10,0),(10,3),(1,0),(5,4)]:
                self.assertEqual(len(fixed(r,size,overlap)),predicted_count(n,size,overlap))
    def test_invalid(self):
        for size,overlap in [(0,0),(4,4),(4,-1),(-1,0)]:
            with self.assertRaises(ValueError): fixed(self.r,size,overlap)
    def test_coverage(self):
        for chunks in [fixed(self.r,20,5),recursive(self.r,32,4),semantic_proxy(self.r,40,.75)]:
            for m in spans(self.r.text):
                self.assertTrue(any(c.start<=m.start() and c.end>=m.end() for c in chunks))
    def test_slice_and_metadata(self):
        for c in recursive(self.r,32,4):
            self.assertEqual(c.text,self.r.text[c.start:c.end])
            self.assertEqual((c.tenant,c.roles,c.source_revision,c.locator),
                             (self.r.tenant,self.r.roles,self.r.source_revision,self.r.locator))
            self.assertLessEqual(c.words,32)
    def test_ids(self):
        self.assertEqual(fixed(self.r,20,5),fixed(self.r,20,5))
        self.assertNotEqual(fixed(self.r,20,5)[0].chunk_id,fixed(replace(self.r,roles=("security",)),20,5)[0].chunk_id)
    def test_semantic_max(self):
        r=replace(self.r,text="word "*101)
        self.assertTrue(all(c.words<=20 for c in semantic_proxy(r,20)))
    def test_empty(self):
        r=replace(self.r,text="   ")
        self.assertEqual(fixed(r),[])
        self.assertEqual(recursive(r),[])
        self.assertEqual(semantic_proxy(r),[])
        self.assertEqual(hierarchical(r),({},[]))
    def test_hierarchical(self):
        p,c=hierarchical(self.r)
        for child in c:
            parent=p[child.parent_id]
            self.assertTrue(parent.start<=child.start<child.end<=parent.end)
            self.assertLessEqual(child.words,20)
            self.assertLessEqual(parent.words,64)
    def test_acl(self):
        chunks=[c for r in self.records for c in fixed(r,20)]
        hits=retrieve(chunks,"approval",k=20)
        self.assertTrue(hits)
        self.assertTrue(all(c.tenant=="A" and c.roles==("engineering",) for c,_ in hits))
        self.assertEqual(retrieve(chunks,"approval","A",(),20),[])
    def test_parent_budget_and_dedup(self):
        p,c=hierarchical(self.r)
        hits=[(x,1.) for x in c+c]
        selected=expand(hits,p,"A",("engineering",),64)
        self.assertTrue(selected)
        self.assertLessEqual(sum(x.words for x in selected),64)
        self.assertEqual(len(selected),len(set(x.chunk_id for x in selected)))
        self.assertEqual(expand(hits,p,"A",("engineering",),0),[])
    def test_parent_reauthorization(self):
        p,c=hierarchical(self.r)
        first=c[0]
        for altered in [replace(p[first.parent_id],roles=("security",)),replace(p[first.parent_id],tenant="B"),
                        replace(p[first.parent_id],source_revision="stale")]:
            self.assertEqual(expand([(first,1.)],{first.parent_id:altered},"A",("engineering",),200),[])
    def test_strict_span(self):
        q,rid,phrase=GOLD[0]
        self.assertTrue(gold_hit(fixed(self.r,100),self.records,rid,phrase))
        self.assertFalse(gold_hit(fixed(self.r,1),self.records,rid,phrase))
    def test_day02(self):
        records=read_day02(Path(__file__).with_name("day02-parsed-records.jsonl"))
        self.assertEqual(len(records),16)
        self.assertTrue(all(c.record_id==r.record_id for r in records for c in recursive(r)))
    def test_evaluation(self):
        report=evaluate(self.records)
        self.assertEqual(len(report),5)
        self.assertTrue(all(0<=r["span_hit_at_k"]<=1 for r in report))

if __name__=="__main__": unittest.main()
