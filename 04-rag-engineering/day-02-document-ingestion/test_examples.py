import unittest
from examples import *

class TestIngestion(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
        self.sources=build_fixtures(self.root)
        self.snapshot,self.events=reconcile(self.root,self.sources)
    def tearDown(self): self.temp.cleanup()
    def entry(self,path,snapshot=None):
        return next(e for e in (self.snapshot if snapshot is None else snapshot).values() if e.source.path==path)
    def test_pdf(self):
        r=self.entry("policy.pdf").records
        self.assertEqual([x.locator for x in r],["page:1","page:2"])
        self.assertIn("Maven verify",r[0].text)
        self.assertTrue(all(x.method=="native" for x in r))
    def test_scan_default(self):
        self.assertFalse(any(e.source.path=="scan.pdf" for e in self.snapshot.values()))
        event=next(e for e in self.events if e["source"]=="scan.pdf")
        self.assertEqual((event["action"],event["error"]),("quarantine","NeedsOCR"))
    @unittest.skipUnless(shutil.which("tesseract"),"optional Tesseract CLI not installed")
    def test_ocr_if_available(self):
        # Actual local Tesseract, generated clean English scan; not broad OCR quality eval.
        records=parse_pdf((self.root/"scan.pdf").read_bytes(),True)
        self.assertEqual(records[0].method,"ocr")
        self.assertIn("maven verify",records[0].text.lower())
    def test_docx_table_order(self):
        r=self.entry("compatibility.docx").records
        self.assertEqual([x.kind for x in r],["heading","paragraph","table_row","paragraph"])
        self.assertIn("Current: 1.2.0 | Target: 1.2.1",r[2].text)
    def test_html(self):
        r=self.entry("runbook.html").records
        self.assertNotIn("IGNORE",str(r))
        self.assertIn("Step: Review | Owner: Engineering",str(r))
        self.assertTrue(all(x.locator.startswith("/") for x in r))
    def test_json_allowlist_and_csv(self):
        r=self.entry("inventory.json").records[0]
        self.assertNotIn("DO_NOT_INDEX",r.text)
        self.assertEqual(r.locator,"/dependencies/0")
        self.assertIn("current_version: 1.2.0",r.text)
        self.assertIn("build, tests complete",self.entry("jobs.csv").records[0].text)
        with self.assertRaises(IngestionError): parse_json(b'{"dependencies":[{}]}')
    def test_markdown(self):
        r=self.entry("README.md").records
        self.assertTrue(any("mvn verify" in x.text and x.section=="Verification" for x in r))
        self.assertTrue(all(x.locator.startswith("line") for x in r))
    def test_same_fingerprint_unchanged(self):
        new,events=reconcile(self.root,self.sources,self.snapshot)
        self.assertEqual(self.snapshot,new)
        self.assertEqual(sum(x["action"]=="unchanged" for x in events),6)
        self.assertEqual(sum(x["action"]=="quarantine" for x in events),1)
    def test_incremental(self):
        changed=[replace(s,roles=("security",)) if s.path=="runbook.html" else s
                 for s in self.sources if s.path!="jobs.csv"]
        (self.root/"README.md").write_text("# Updated",encoding="utf-8")
        (self.root/"new.txt").write_text("New document",encoding="utf-8")
        changed.append(Source("new.txt","A",("engineering",)))
        new,events=reconcile(self.root,changed,self.snapshot)
        actions={x["source"]:x["action"] for x in events}
        self.assertEqual(actions["jobs.csv"],"delete")
        self.assertEqual(actions["new.txt"],"create")
        self.assertEqual(actions["README.md"],"update")
        self.assertEqual(actions["runbook.html"],"update")
        old=self.entry("runbook.html")
        latest=self.entry("runbook.html",new)
        self.assertEqual(old.content_sha256,latest.content_sha256)
        self.assertNotEqual(old.fingerprint,latest.fingerprint)
        self.assertEqual(latest.records[0].roles,("security",))
        self.assertNotEqual(old.records[0].record_id,latest.records[0].record_id)
    def test_incomplete_listing(self):
        with self.assertRaises(IngestionError):
            reconcile(self.root,self.sources[:3],self.snapshot,complete=False)
        self.assertEqual(len(self.snapshot),6)
    def test_fail_closed_on_update(self):
        (self.root/"inventory.json").write_text("INVALID",encoding="utf-8")
        current,events=reconcile(self.root,self.sources,self.snapshot)
        event=next(e for e in events if e["source"]=="inventory.json")
        self.assertEqual(event["action"],"quarantine")
        self.assertEqual(event["retract"],1)
        self.assertFalse(any(e.source.path=="inventory.json" for e in current.values()))
    def test_path_and_tenant(self):
        with self.assertRaises(IngestionError): read_scoped(self.root,Source("../outside.txt","A",("engineering",)))
        same=Source("policy.pdf","B",("engineering",))
        new,events=reconcile(self.root,[self.sources[0],same])
        ids=list(new)
        self.assertNotEqual(ids[0],ids[1])
        self.assertNotEqual(new[ids[0]].records[0].record_id,new[ids[1]].records[0].record_id)
    def test_export(self):
        target=self.root/"parsed.jsonl"
        export_jsonl(self.snapshot,target)
        records=[json.loads(line) for line in target.read_text().splitlines()]
        self.assertEqual(len(records),16)
        self.assertEqual(len({r["record_id"] for r in records}),16)
        self.assertTrue(all(r["tenant"]=="A" and r["source_revision"] for r in records))
        self.assertNotIn("DO_NOT_INDEX_SYNTHETIC_DEBUG",target.read_text())

if __name__=="__main__": unittest.main()
