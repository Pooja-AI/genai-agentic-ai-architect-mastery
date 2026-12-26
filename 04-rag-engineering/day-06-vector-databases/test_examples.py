import unittest, tempfile
from pathlib import Path
from examples import *

class TestStore(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.p=Path(self.tmp.name)/"test.db"
        self.db=Store(self.p);seed_demo(self.db);self.scope=Scope("A",("engineering",))
    def tearDown(self):self.db.close();self.tmp.cleanup()
    def search(self,**kw):return self.db.search("kb-v1",self.scope,[1,0,0],"toy-v1",**kw)
    def test_contract(self):
        self.assertEqual(self.db.contract("kb-v1"),(3,"cosine","toy-v1"))
        with self.assertRaises(ValueError):self.db.create_collection("kb-v1",4,"toy-v1")
    def test_reopen(self):
        self.db.close();self.db=Store(self.p)
        self.assertEqual(self.search()[0]["chunk_id"],"build")
    def test_acl(self):
        self.assertEqual([h["chunk_id"] for h in self.search()],["build","logs"])
        self.assertIsNone(self.db.get("kb-v1",self.scope,"private"))
        self.assertEqual(self.db.search("kb-v1",Scope("A",()),[1,0,0],"toy-v1"),[])
    def test_tenant_same_id(self):
        self.assertEqual(self.db.get("kb-v1",Scope("B",("engineering",)),"build")["text"],"Foreign tenant record.")
        self.assertNotEqual(self.db.get("kb-v1",self.scope,"build")["text"],"Foreign tenant record.")
    def test_filter(self):
        self.assertEqual(len(self.search(revision="commit-1",source_id="build-guide")),2)
        self.assertEqual(self.search(revision="obsolete"),[])
    def test_threshold(self):self.assertEqual([h["chunk_id"] for h in self.search(threshold=.99)],["build"])
    def test_version(self):
        with self.assertRaises(ValueError):self.db.search("kb-v1",self.scope,[1,0,0],"other")
    def test_shape(self):
        with self.assertRaises(ValueError):self.db.search("kb-v1",self.scope,[1,0],"toy-v1")
    def test_zero(self):
        with self.assertRaises(ValueError):self.db.search("kb-v1",self.scope,[0,0,0],"toy-v1")
    def test_replace(self):
        self.assertTrue(self.db.replace_source("kb-v1","A","build-guide","commit-2",2,[Point("new","line:1","New",("engineering",),[1,0,0])],"toy-v1"))
        self.assertEqual([h["chunk_id"] for h in self.search()],["new"])
        self.assertIsNone(self.db.get("kb-v1",self.scope,"build"))
    def test_stale(self):
        self.assertFalse(self.db.replace_source("kb-v1","A","build-guide","commit-1",1,[Point("new","line:1","Old",("engineering",),[1,0,0])],"toy-v1"))
        self.assertEqual(len(self.search()),2)
    def test_acl_revision(self):
        self.db.replace_source("kb-v1","A","build-guide","commit-1",2,[Point("build","line:3","New role",("security",),[1,0,0])],"toy-v1")
        self.assertEqual(self.search(),[])
        self.assertIsNotNone(self.db.get("kb-v1",Scope("A",("security",)),"build"))
    def test_delete_tombstone(self):
        self.db.replace_source("kb-v1","A","build-guide","commit-2",2,[],"toy-v1",deleted=True)
        self.assertEqual(self.search(),[])
        self.assertFalse(self.db.replace_source("kb-v1","A","build-guide","commit-1",1,[Point("x","line:1","Stale",("engineering",),[1,0,0])],"toy-v1"))
    def test_invalid_revision_atomic(self):
        with self.assertRaises(ValueError):self.db.replace_source("kb-v1","A","build-guide","commit-2",2,[Point("x","line:1","Invalid",("engineering",),[1,2])],"toy-v1")
        self.assertEqual(len(self.search()),2)
    def test_conflict_rollback(self):
        with self.assertRaises(sqlite3.IntegrityError):self.db.replace_source("kb-v1","A","build-guide","commit-2",2,[Point("private","line:1","Conflict",("engineering",),[1,2,3])],"toy-v1")
        self.assertEqual(len(self.search()),2)
    def test_backup(self):
        p=Path(self.tmp.name)/"backup.db";self.db.backup(p);b=Store(p)
        try:self.assertEqual(b.get("kb-v1",self.scope,"build"),self.db.get("kb-v1",self.scope,"build"))
        finally:b.close()
    def test_shard_merge(self):
        h=shard_merge([[{"chunk_id":"a","score":.8}],[{"chunk_id":"b","score":.9}]],1)
        self.assertEqual(h[0]["chunk_id"],"b")
    def test_replica_not_shard(self):
        h={"chunk_id":"a","score":.8}
        with self.assertRaises(ValueError):shard_merge([[h],[h]],2)
    def test_handoff(self):
        m,sig,reused,skipped=import_day04(self.db,Path(__file__).parent)
        self.assertEqual(self.db.contract("day04")[0],8)
        self.assertEqual(skipped,4)
        q=m.encode(["Maven build verification"],"contrastive","query")[0]
        self.assertTrue(self.db.search("day04",self.scope,q,sig))

if __name__=="__main__":unittest.main()
