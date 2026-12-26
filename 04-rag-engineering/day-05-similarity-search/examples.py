"""Exact vector search: metric semantics, filtering, bounded block scoring and calibration.
Synthetic offline lab; static ACL snapshot, not a production authorization service.
"""
from dataclasses import dataclass
from pathlib import Path
import json
import numpy as np

METRICS={"cosine","dot","l2","l2sq","l1"}
HIGHER={"cosine","dot"}

def vector(x):
    v=np.asarray(x,dtype=np.float64)
    if v.ndim!=1 or not v.size or not np.isfinite(v).all():raise ValueError("nonempty finite vector required")
    return v

def matrix(x):
    m=np.asarray(x,dtype=np.float64)
    if m.ndim!=2 or not m.shape[1] or not np.isfinite(m).all():raise ValueError("finite [N,d] matrix required")
    return m

def unit_rows(x):
    x=matrix(x);n=np.linalg.norm(x,axis=1,keepdims=True)
    return np.divide(x,n,out=np.zeros_like(x),where=n>1e-12)

def metric_values(q,D,metric):
    q=vector(q);D=matrix(D)
    if D.shape[1]!=q.size:raise ValueError("dimension mismatch")
    if metric not in METRICS:raise ValueError("unknown metric")
    if metric=="dot":return D@q
    if metric=="cosine":
        nq=np.linalg.norm(q);nd=np.linalg.norm(D,axis=1)
        if nq<=1e-12:raise ValueError("cosine query has zero norm")
        return np.clip(np.divide(D@q,nq*nd,out=np.full(len(D),np.nan),where=nd>1e-12),-1,1)
    delta=D-q
    if metric=="l1":return np.abs(delta).sum(axis=1)
    sq=(delta*delta).sum(axis=1)
    return sq if metric=="l2sq" else np.sqrt(sq)

@dataclass(frozen=True)
class Row:
    chunk_id:str
    source_revision:str
    tenant:str
    roles:tuple

@dataclass(frozen=True)
class Hit:
    chunk_id:str
    value:float

def authorized(row,tenant,roles,revision=None):
    return row.tenant==tenant and bool(set(row.roles)&set(roles)) and (revision is None or row.source_revision==revision)

def exact_search(q,D,rows,*,metric="cosine",k=5,tenant="A",roles=("engineering",),
                 revision=None,threshold=None,block_size=4096,index_signature=None,query_signature=None):
    """Rank only eligible rows. Threshold is raw similarity minimum or distance maximum.
    Stable tie-break by chunk_id; blocks cap scoring working memory, not full matrix storage.
    """
    q=vector(q);D=matrix(D)
    if q.size!=D.shape[1] or len(rows)!=len(D):raise ValueError("shape/metadata mismatch")
    if metric not in METRICS or block_size<=0:raise ValueError("invalid metric/block size")
    if len({r.chunk_id for r in rows})!=len(rows):raise ValueError("duplicate chunk ids")
    if (index_signature is not None or query_signature is not None) and index_signature!=query_signature:
        raise ValueError("incompatible embedding spaces")
    if threshold is not None and not np.isfinite(threshold):raise ValueError("nonfinite threshold")
    if metric=="cosine" and np.linalg.norm(q)<=1e-12:raise ValueError("zero cosine query")
    if k<=0:return []
    higher=metric in HIGHER
    best=[]
    def key(h):return (-h.value if higher else h.value,h.chunk_id)
    for start in range(0,len(D),block_size):
        ids=[i for i in range(start,min(start+block_size,len(D))) if authorized(rows[i],tenant,roles,revision)]
        if not ids:continue
        values=metric_values(q,D[ids],metric)
        hits=[]
        for i,s in zip(ids,values):
            if not np.isfinite(s):continue
            if threshold is not None and (s<threshold if higher else s>threshold):continue
            hits.append(Hit(rows[i].chunk_id,float(s)))
        best=sorted(best+sorted(hits,key=key)[:k],key=key)[:k]
    return best

def rank_demo():
    q=np.array([1.,0.])
    D=np.array([[.8,.6],[2.,2.],[.4,0.],[-1.,0.]])
    ids=["aligned-A","large-B","short-C","opposite-D"]
    rows=[Row(i,"v1","A",("engineering",)) for i in ids]
    return q,D,rows

def binary_metrics(pred,truth):
    p=np.asarray(pred,dtype=bool);t=np.asarray(truth,dtype=bool)
    if p.shape!=t.shape or p.ndim!=1:raise ValueError("shape mismatch")
    tp=int((p&t).sum());fp=int((p&~t).sum());fn=int((~p&t).sum());tn=int((~p&~t).sum())
    precision=tp/(tp+fp) if tp+fp else 0.
    recall=tp/(tp+fn) if tp+fn else 0.
    return dict(tp=tp,fp=fp,fn=fn,tn=tn,precision=precision,recall=recall,
                f1=2*precision*recall/(precision+recall) if precision+recall else 0.)

def select_threshold(scores,truth):
    """Development-set F1 policy; tie-break toward higher threshold.
    Scores are top-candidate cosine values; label says candidate truly supports query.
    """
    scores=np.asarray(scores,dtype=float);truth=np.asarray(truth,dtype=bool)
    if scores.ndim!=1 or scores.shape!=truth.shape or not len(scores) or not np.isfinite(scores).all():raise ValueError("bad calibration inputs")
    thresholds=np.r_[np.unique(scores),np.nextafter(scores.max(),np.inf)]
    results=[(float(v),binary_metrics(scores>=v,truth)) for v in thresholds]
    return max(results,key=lambda item:(item[1]["f1"],item[0])),results

DEV_SCORES=np.array([.92,.85,.79,.70,.61,.58,.37,.20])
DEV_LABELS=np.array([1,1,0,1,0,1,0,0],dtype=bool)
TEST_SCORES=np.array([.95,.83,.75,.68,.60,.50,.32,.12])
TEST_LABELS=np.array([1,0,1,1,0,0,0,0],dtype=bool)

def recall_at_k(returned,gold):
    gold=set(gold)
    if not gold:return None # separate unanswerable cases
    return len(set(returned)&gold)/len(gold)

def mrr_one(returned,gold):
    return next((1/(i+1) for i,x in enumerate(returned) if x in set(gold)),0.)

def compare_random_geometry(seed=5):
    rng=np.random.default_rng(seed);out=[]
    for d in (2,16,128,768):
        a=unit_rows(rng.normal(size=(2000,d)));b=unit_rows(rng.normal(size=(2000,d)))
        cos=(a*b).sum(axis=1)
        out.append((d,float(cos.mean()),float(cos.std()),cos))
    return out

def load_day04(directory):
    """Verify artifact and matching model; regenerate with Day 04 code if byte fingerprint differs."""
    from day04_encoder import Models,read_day03
    p=Path(directory);model=Models().fit()
    docs=read_day03(p/"day03-sample-chunks.jsonl")
    manifest=json.loads((p/"embedding-manifest.json").read_text())
    with np.load(p/"sample-embeddings.npz",allow_pickle=False) as f:
        old=f["vectors"];old_ids=f["chunk_ids"].tolist();old_sig=str(f["signature"].item())
    ids=[d.chunk_id for d in docs]
    if old_ids!=ids or [r["chunk_id"] for r in manifest["rows"]]!=ids or old_sig!=manifest["signature"]:
        raise ValueError("artifact manifest mismatch")
    if old.shape!=(len(docs),manifest["dimension"]):raise ValueError("artifact shape mismatch")
    for d,r in zip(docs,manifest["rows"]):
        if (d.source_revision,d.tenant,d.roles)!=(r["source_revision"],r["tenant"],tuple(r["roles"])):
            raise ValueError("artifact lineage mismatch")
    sig=model.signature("contrastive")
    current=model.encode([d.text for d in docs],"contrastive","document")
    reused=sig==old_sig
    if reused and not np.allclose(old,current,rtol=1e-10,atol=1e-12):raise ValueError("artifact values mismatch")
    D=old if reused else current
    rows=[Row(d.chunk_id,d.source_revision,d.tenant,d.roles) for d in docs]
    return model,docs,D,rows,sig,reused

if __name__=="__main__":
    q,D,rows=rank_demo()
    for metric in ("cosine","dot","l2","l2sq","l1"):
        hits=exact_search(q,D,rows,metric=metric,k=4,block_size=2)
        print(metric,[(x.chunk_id,round(x.value,4)) for x in hits])
    U=unit_rows(D)
    print("Normalized cosine/dot/l2:",[[h.chunk_id for h in exact_search(q,U,rows,metric=m,k=4)] for m in ("cosine","dot","l2")])
    (t,dev),sweep=select_threshold(DEV_SCORES,DEV_LABELS)
    print("Threshold",t,"development",dev,"held-out",binary_metrics(TEST_SCORES>=t,TEST_LABELS))
    model,docs,D,rows,sig,reused=load_day04(Path(__file__).parent)
    q=model.encode(["Maven build verification"],"contrastive","query")[0]
    print("Day04 artifact reused:",reused,"matrix",D.shape)
    for hit in exact_search(q,D,rows,metric="cosine",k=3,index_signature=sig,query_signature=sig):
        d=next(x for x in docs if x.chunk_id==hit.chunk_id)
        print(round(hit.value,4),d.text)
