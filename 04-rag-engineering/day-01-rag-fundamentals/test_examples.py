import unittest
from examples import *

class TestRAG(unittest.TestCase):
    def setUp(self):
        self.docs=fixtures()
        self.p=Principal("A",frozenset({"engineering"}))
        self.query="Which remediation pull request approval and Maven tests are required?"
    def test_chunk_overlap(self):
        d=Document("D","1","A",frozenset({"engineering"}),"T","one two three four five six seven")
        c=chunk_document(d,4,1)
        self.assertEqual([x.text for x in c],["one two three four","four five six seven"])
        self.assertEqual(c[1].start_word,3)
        with self.assertRaises(ValueError): chunk_document(d,4,4)
    def test_authorization_and_version(self):
        cs=authorized_chunks(self.docs,self.p)
        self.assertEqual({c.source.doc_id for c in cs},{"A-PR","A-MAVEN","A-RAG","A-CAFE"})
        self.assertTrue(all(c.source.active for c in cs))
        self.assertIn("A-PR@2#c1",{c.ref for c in cs})
    def test_rank(self):
        h=retrieve(self.docs,self.p,self.query,k=2)
        self.assertEqual(h[0].chunk.ref,"A-PR@2#c1")
        self.assertGreaterEqual(h[0].score,h[-1].score)
    def test_unknown(self):
        self.assertEqual(rag_demo(self.docs,self.p,"Neptune orbital period")["response"]["status"],"insufficient_evidence")
        self.assertEqual(rag_demo(self.docs,Principal("Z",frozenset({"engineering"})),self.query)["packed"],[])
    def test_cross_tenant(self):
        h=retrieve(self.docs,Principal("B",frozenset({"engineering"})),self.query)
        self.assertTrue(h)
        self.assertTrue(all(x.chunk.source.tenant=="B" for x in h))
        self.assertTrue(all(x.chunk.source.tenant=="A" for x in retrieve(self.docs,self.p,self.query)))
    def test_budget_and_defense_in_depth(self):
        h=retrieve(self.docs,self.p,self.query,k=4)
        packed,remain=pack_evidence(h,self.p,0)
        self.assertEqual(packed,[])
        self.assertEqual(evidence_response(packed)["status"],"insufficient_evidence")
        b=retrieve(self.docs,Principal("B",frozenset({"engineering"})),self.query)
        packed,remain=pack_evidence(h+b,self.p,50)
        self.assertTrue(all(allowed(self.p,x.chunk.source) for x in packed))
        self.assertLessEqual(sum(len(x.chunk.text.split()) for x in packed),50)
    def test_citations(self):
        out=rag_demo(self.docs,self.p,self.query,k=2)
        self.assertTrue(out["response"]["citations"])
        data=json.loads(out["prompt"][1]["content"])
        self.assertEqual(set(out["response"]["citations"]),{x["ref"] for x in data["evidence"]})
        self.assertNotIn("B-PR",str(out["prompt"]))
    def test_dense_vectors(self):
        s,o,l2=toy_dense()
        np.testing.assert_allclose(s,[.8,.96,.6])
        np.testing.assert_allclose(l2,[.4,.08,.8])
        self.assertEqual(o.tolist(),[1,0,2])
    def test_metrics(self):
        m=retrieval_metrics(["P2","X","P1"],{"P1","P2","P3","P4"},3)
        self.assertAlmostEqual(m["recall"],.5)
        self.assertAlmostEqual(m["precision"],2/3)
        self.assertEqual(m["reciprocal_rank"],1.)
        self.assertIsNone(retrieval_metrics([],set(),3))
    def test_empty(self):
        self.assertEqual(TfidfIndex([]).search("foo"),[])
        d=Document("D","1","A",frozenset({"engineering"}),"T","the and")
        self.assertEqual(TfidfIndex(chunk_document(d)).search("foo"),[])

if __name__=="__main__": unittest.main()
