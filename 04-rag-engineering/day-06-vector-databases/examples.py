"""Persistent, exact SQLite+NumPy learning store, not a specialized vector database.
Synthetic fixtures, tenant/role scope assumed derived by a trusted caller.
"""
from dataclasses import dataclass
from pathlib import Path
from collections import defaultdict
from hashlib import sha256
import json, sqlite3, tempfile
import numpy as np

@dataclass(frozen=True)
class Scope:
    tenant:str
    roles:tuple
@dataclass(frozen=True)
class Point:
    chunk_id:str
    locator:str
    text:str
    roles:tuple
    vector:object

def blob(v,dim):
    a=np.asarray(v,dtype=np.float64)
    if a.shape!=(dim,) or not np.isfinite(a).all():raise ValueError("bad vector")
    n=float(np.linalg.norm(a))
    if not np.isfinite(n) or n<=1e-12:raise ValueError("bad cosine norm")
    return (a/n).astype("<f4").tobytes()

DDL="""
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS collections(
  name TEXT PRIMARY KEY, dimension INTEGER NOT NULL CHECK(dimension>0),
  metric TEXT NOT NULL CHECK(metric='cosine'), signature TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS sources(
  collection TEXT NOT NULL, tenant TEXT NOT NULL, source_id TEXT NOT NULL,
  seq INTEGER NOT NULL, revision TEXT NOT NULL, deleted INTEGER NOT NULL,
  PRIMARY KEY(collection,tenant,source_id),
  FOREIGN KEY(collection) REFERENCES collections(name));
CREATE TABLE IF NOT EXISTS points(
  collection TEXT NOT NULL, tenant TEXT NOT NULL, source_id TEXT NOT NULL,
  chunk_id TEXT NOT NULL, revision TEXT NOT NULL, locator TEXT NOT NULL, text TEXT NOT NULL,
  embedding BLOB NOT NULL,
  PRIMARY KEY(collection,tenant,chunk_id),
  FOREIGN KEY(collection,tenant,source_id) REFERENCES sources(collection,tenant,source_id));
CREATE TABLE IF NOT EXISTS roles(
  collection TEXT NOT NULL, tenant TEXT NOT NULL, chunk_id TEXT NOT NULL, role TEXT NOT NULL,
  PRIMARY KEY(collection,tenant,chunk_id,role),
  FOREIGN KEY(collection,tenant,chunk_id) REFERENCES points(collection,tenant,chunk_id) ON DELETE CASCADE);
CREATE INDEX IF NOT EXISTS points_by_source ON points(collection,tenant,source_id);
CREATE INDEX IF NOT EXISTS role_lookup ON roles(collection,tenant,role,chunk_id);
"""
class Store:
    def __init__(self,path):
        self.conn=sqlite3.connect(str(path))
        self.conn.row_factory=sqlite3.Row
        self.conn.executescript(DDL)
    def close(self):self.conn.close()
    def create_collection(self,name,dim,signature):
        if not name or not signature or not isinstance(dim,int) or dim<=0:raise ValueError("bad schema")
        with self.conn:
            self.conn.execute("INSERT OR IGNORE INTO collections VALUES (?,?,?,?)",(name,dim,"cosine",signature))
            if self.contract(name)!=(dim,"cosine",signature):raise ValueError("collection contract mismatch")
    def contract(self,name):
        r=self.conn.execute("SELECT dimension,metric,signature FROM collections WHERE name=?",(name,)).fetchone()
        if not r:raise ValueError("unknown collection")
        return tuple(r)
    def replace_source(self,name,tenant,source_id,revision,seq,points,signature,*,deleted=False):
        """Full snapshot of a single source; monotonic event seq, atomic update/delete.
        Equal seq is rejected as no-op for idempotent retries; upstream must ensure immutable event IDs.
        """
        dim,_,sig=self.contract(name)
        if sig!=signature:raise ValueError("embedding contract mismatch")
        if not tenant or not source_id or not revision or not isinstance(seq,int) or seq<1:raise ValueError("invalid event")
        points=list(points)
        if deleted and points:raise ValueError("deleted snapshot must be empty")
        if not deleted and not points:raise ValueError("empty snapshot requires explicit deletion")
        ids=[p.chunk_id for p in points]
        if len(ids)!=len(set(ids)):raise ValueError("duplicate chunk IDs")
        packed=[]
        for p in points:
            if not p.chunk_id or not p.locator or not p.text.strip() or not p.roles or any(not r for r in p.roles):
                raise ValueError("missing evidence or roles")
            packed.append((p,blob(p.vector,dim)))
        # Begin immediate makes seq check and replace atomic with a single SQLite writer.
        self.conn.execute("BEGIN IMMEDIATE")
        try:
            old=self.conn.execute("SELECT seq FROM sources WHERE collection=? AND tenant=? AND source_id=?",
                                  (name,tenant,source_id)).fetchone()
            if old and seq<=old["seq"]:
                self.conn.rollback();return False
            self.conn.execute("""INSERT INTO sources VALUES (?,?,?,?,?,?)
                ON CONFLICT(collection,tenant,source_id) DO UPDATE SET seq=excluded.seq,
                revision=excluded.revision,deleted=excluded.deleted""",(name,tenant,source_id,seq,revision,int(deleted)))
            self.conn.execute("DELETE FROM points WHERE collection=? AND tenant=? AND source_id=?",(name,tenant,source_id))
            for p,data in packed:
                self.conn.execute("INSERT INTO points VALUES (?,?,?,?,?,?,?,?)",
                                  (name,tenant,source_id,p.chunk_id,revision,p.locator,p.text,data))
                self.conn.executemany("INSERT INTO roles VALUES (?,?,?,?)",
                                      [(name,tenant,p.chunk_id,r) for r in sorted(set(p.roles))])
            self.conn.commit();return True
        except Exception:
            self.conn.rollback();raise
    def candidates(self,name,scope,revision=None,source_id=None):
        if not scope.tenant or not scope.roles:return []
        marks=",".join("?" for _ in scope.roles)
        sql=f"""SELECT p.* FROM points p JOIN sources s
            ON p.collection=s.collection AND p.tenant=s.tenant AND p.source_id=s.source_id
            WHERE p.collection=? AND p.tenant=? AND s.deleted=0 AND p.revision=s.revision
            AND EXISTS(SELECT 1 FROM roles r WHERE r.collection=p.collection AND r.tenant=p.tenant
             AND r.chunk_id=p.chunk_id AND r.role IN ({marks}))"""
        args=[name,scope.tenant,*scope.roles]
        if revision is not None:sql+=" AND p.revision=?";args.append(revision)
        if source_id is not None:sql+=" AND p.source_id=?";args.append(source_id)
        return self.conn.execute(sql,args).fetchall()
    def search(self,name,scope,query,signature,k=3,revision=None,source_id=None,threshold=None):
        dim,_,sig=self.contract(name)
        if signature!=sig:raise ValueError("embedding contract mismatch")
        q=np.frombuffer(blob(query,dim),dtype="<f4").astype(float)
        if k<=0:return []
        if threshold is not None and not np.isfinite(threshold):raise ValueError("bad threshold")
        # Explicit prefilter before scoring. Real application must also reauthorize returned citations.
        rows=self.candidates(name,scope,revision,source_id)
        results=[]
        for r in rows:
            v=np.frombuffer(r["embedding"],dtype="<f4").astype(float)
            if v.size!=dim or not np.isfinite(v).all() or np.linalg.norm(v)<=1e-12:raise ValueError("corrupt stored vector")
            score=float(np.clip(q@v/(np.linalg.norm(q)*np.linalg.norm(v)),-1,1))
            if threshold is not None and score<threshold:continue
            results.append(dict(chunk_id=r["chunk_id"],source_id=r["source_id"],revision=r["revision"],
                                locator=r["locator"],text=r["text"],score=score))
        return sorted(results,key=lambda r:(-r["score"],r["chunk_id"]))[:k]
    def get(self,name,scope,chunk_id):
        # Same authorization policy as search; demo scans eligible metadata.
        return next(({k:r[k] for k in ("chunk_id","source_id","revision","locator","text")}
                     for r in self.candidates(name,scope) if r["chunk_id"]==chunk_id),None)
    def backup(self,dest):
        with sqlite3.connect(str(dest)) as other:self.conn.backup(other)

def seed_demo(store):
    store.create_collection("kb-v1",3,"toy-v1")
    store.replace_source("kb-v1","A","build-guide","commit-1",1,[
       Point("build","line:3","Run Maven verify before publishing.",("engineering",),[1,.1,0]),
       Point("logs","line:7","Preserve build logs after failed tests.",("engineering",),[.8,.3,0])],"toy-v1")
    store.replace_source("kb-v1","A","restricted","commit-3",1,[
       Point("private","line:1","Private exception approval.",("security",),[1,0,0])],"toy-v1")
    # Same chunk ID in another tenant: composite key prevents overwrite.
    store.replace_source("kb-v1","B","other","commit-7",1,[
       Point("build","line:5","Foreign tenant record.",("engineering",),[1,0,0])],"toy-v1")

def import_day04(store,directory):
    """Regenerate matching encoder and reuse Day 04 vectors only under matching fingerprint."""
    from day04_encoder import Models
    p=Path(directory)
    chunks=[json.loads(s) for s in (p/"day03-sample-chunks.jsonl").read_text().splitlines()]
    manifest=json.loads((p/"embedding-manifest.json").read_text())
    with np.load(p/"sample-embeddings.npz",allow_pickle=False) as saved:
        D=saved["vectors"];ids=saved["chunk_ids"].tolist();oldsig=str(saved["signature"].item())
    if ids!=[x["chunk_id"] for x in chunks] or ids!=[x["chunk_id"] for x in manifest["rows"]] or oldsig!=manifest["signature"]:
        raise ValueError("handoff identity mismatch")
    for c,r in zip(chunks,manifest["rows"]):
        if any(c[k]!=r[k] for k in ("source_revision","tenant","roles")):raise ValueError("handoff lineage mismatch")
    model=Models().fit();sig=model.signature("contrastive")
    current=model.encode([x["text"] for x in chunks],"contrastive","document")
    if D.shape!=current.shape:raise ValueError("handoff shape mismatch")
    reused=oldsig==sig
    if reused and not np.allclose(D,current,rtol=1e-10,atol=1e-12):raise ValueError("handoff data mismatch")
    D=D if reused else current
    store.create_collection("day04",D.shape[1],sig)
    groups=defaultdict(list);skipped=0
    for x,v in zip(chunks,D):
        # Zero vectors cannot participate in cosine; quarantine them for this demo.
        if np.linalg.norm(v)<=1e-12:skipped+=1;continue
        groups[(x["tenant"],x["source_id"],x["source_revision"])].append(
            Point(x["chunk_id"],x["locator"],x["text"],tuple(x["roles"]),v))
    # Fixture has a single current revision per source. No incremental production connector.
    if len({(t,s) for t,s,r in groups})!=len(groups):raise ValueError("multiple source revisions")
    for (tenant,source,rev),points in groups.items():
        store.replace_source("day04",tenant,source,rev,1,points,sig)
    return model,sig,reused,skipped

def shard_merge(local_hits,k):
    """Exact local top-k + global merge for DISJOINT shard key spaces, same metric/snapshot."""
    all_hits=[h for shard in local_hits for h in shard]
    if len({h["chunk_id"] for h in all_hits})!=len(all_hits):raise ValueError("require disjoint IDs; replicas aren't shards")
    return sorted(all_hits,key=lambda h:(-h["score"],h["chunk_id"]))[:k]

if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/"example.db";db=Store(p);seed_demo(db);scope=Scope("A",("engineering",))
        q=[1,0,0]
        print("Initial",[(h["chunk_id"],round(h["score"],4)) for h in db.search("kb-v1",scope,q,"toy-v1")])
        db.close();db=Store(p)
        print("Reopened",db.get("kb-v1",scope,"build"))
        print("Update",db.replace_source("kb-v1","A","build-guide","commit-2",2,[
              Point("build-v2","line:3","Run Maven clean verify.",("engineering",),[1,.2,0])],"toy-v1"))
        print("Stale event accepted?",db.replace_source("kb-v1","A","build-guide","commit-1",1,[
              Point("build","line:3","Old text.",("engineering",),[1,0,0])],"toy-v1"))
        print("Old chunk visible?",db.get("kb-v1",scope,"build"))
        db.backup(Path(tmp)/"backup.db")
        db.replace_source("kb-v1","A","build-guide","commit-3",3,[],"toy-v1",deleted=True)
        print("After delete",db.search("kb-v1",scope,q,"toy-v1"))
        model,sig,reused,skipped=import_day04(db,Path(__file__).parent)
        print("Day04 vectors reused",reused,"zero vectors excluded",skipped)
        query=model.encode(["Maven build verification"],"contrastive","query")[0]
        for h in db.search("day04",scope,query,sig,k=3):print(round(h["score"],4),h["text"])
        db.close()
