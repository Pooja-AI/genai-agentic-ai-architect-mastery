"""Offline embedding lab: TF-IDF, LSA and a trained linear contrastive dual encoder.
No pretrained Transformer is downloaded; optional real neural code is separate.
"""
from dataclasses import dataclass, asdict
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD

def normalize(x):
    x=np.asarray(x,dtype=float)
    norms=np.linalg.norm(x,axis=-1,keepdims=True)
    return np.divide(x,norms,out=np.zeros_like(x),where=norms>1e-12)

def mean_pool(states, mask):
    """Masked mean over sequence dimension; all-padding rows become zeros."""
    states=np.asarray(states,dtype=float); mask=np.asarray(mask,dtype=bool)
    if states.ndim!=3 or mask.shape!=states.shape[:2]:
        raise ValueError("expected [batch, seq, hidden] and [batch, seq]")
    return np.where(mask[...,None],states,0).sum(axis=1)/np.maximum(mask.sum(axis=1,keepdims=True),1)

def stable_ce(scores):
    # Targets are diagonal positive pairs, others in batch are assumed negatives.
    if scores.ndim!=2 or scores.shape[0]!=scores.shape[1] or scores.shape[0]<2:
        raise ValueError("need square positive-pair score matrix, batch >= 2")
    z=scores-scores.max(axis=1,keepdims=True)
    logp=z-np.log(np.exp(z).sum(axis=1,keepdims=True))
    return -float(np.diag(logp).mean()), np.exp(logp)

def norm_backward(u,grad):
    n=np.linalg.norm(u,axis=1,keepdims=True)
    v=normalize(u)
    return (grad-v*(v*grad).sum(axis=1,keepdims=True))/np.maximum(n,1e-12)

# Training positives deliberately distinct from evaluation text. Synthetic topics.
TRAIN=[
("build compile test", "execute mvn clean verify Java compile automated tests"),
("transitive dependency path", "resolve indirect library through Maven dependency tree"),
("parent managed version", "change dependencyManagement property in parent pom"),
("review merge approval", "pull request reviewer approval required before merge"),
("scan vulnerable library", "security scanner detects vulnerable artifact coordinates"),
("rollback revert release", "restore previous deployment and revert change"),
("clone branch commit", "git checkout approved branch commit source changes"),
("log diagnostic failure", "preserve failure stack trace build log diagnostic")
]
TRAIN2=[
("validate tests build", "run Maven verify to validate Java compilation and tests"),
("indirect dependency tree", "inspect dependency path for transitive artifact"),
("central property version", "parent pom dependencyManagement owns centrally managed version"),
("approve pull request", "required reviewer must approve pull request before merge"),
("security artifact advisory", "scan library vulnerability advisory and artifact coordinates"),
("restore prior deployment", "rollback release by reverting to previous version"),
("git checkout changes", "clone repo create branch then commit approved changes"),
("inspect failure log", "capture diagnostic stack trace logs after failure")
]
@dataclass(frozen=True)
class Doc:
    chunk_id:str
    source_revision:str
    tenant:str
    roles:tuple
    text:str

def corpus():
    docs=[
      ("build","Before opening a pull request execute Maven clean verify with Java to compile source and run automated tests."),
      ("tree","Inspect Maven dependency tree to trace the indirect artifact path for a transitive library."),
      ("pom","The centrally managed dependency version belongs in the parent POM dependencyManagement property."),
      ("pr","A pull request requires reviewer approval before merge; attach the validation report."),
      ("scan","A security scanner identifies vulnerable artifacts using library coordinates and advisory information."),
      ("rollback","For a failed release restore the previous deployment by reverting the change."),
      ("git","Clone the approved repository, check out the branch and commit source changes."),
      ("logs","After a failure preserve the build log and diagnostic stack trace.")
    ]
    out=[Doc(k,"rev-01","A",("engineering",),t) for k,t in docs]
    out.extend([Doc("private","rev-01","A",("security",),"review merge approval exception private"),
                Doc("foreign","rev-01","B",("engineering",),"build compile test private")])
    return out

GOLD=[
 ("compile and validate Java tests","build"),
 ("which indirect library path","tree"),
 ("where change central version property","pom"),
 ("who must approve before merge","pr"),
 ("detect security advisory coordinates","scan"),
 ("how revert prior release","rollback"),
 ("checkout repository and commit","git"),
 ("retrieve diagnostic logs after failure","logs"),
]

class Models:
    def __init__(self,seed=7):
        self.seed=seed
        # Fit ONLY on synthetic training text, not test queries/docs.
        self.feat=TfidfVectorizer(token_pattern=r"(?u)\b[\w-]+\b",ngram_range=(1,1),sublinear_tf=True)
        train_text=[t for pair in TRAIN+TRAIN2 for t in pair]
        train_x=self.feat.fit_transform(train_text)
        self.lsa=TruncatedSVD(n_components=8,random_state=seed).fit(train_x)
        rng=np.random.default_rng(seed)
        v=train_x.shape[1]
        self.Wq=rng.normal(0,.15,(v,8)); self.Wd=rng.normal(0,.15,(v,8))
        self.losses=[]
    def fit(self,epochs=220,lr=.1,tau=.2):
        if tau<=0:raise ValueError("positive temperature required")
        for step in range(epochs):
            batch=TRAIN if step%2==0 else TRAIN2
            X=self.feat.transform([q for q,d in batch]).toarray()
            Y=self.feat.transform([d for q,d in batch]).toarray()
            uq=X@self.Wq; ud=Y@self.Wd
            q,d=normalize(uq),normalize(ud)
            loss,p=stable_ce(q@d.T/tau)
            self.losses.append(loss)
            g=(p-np.eye(len(batch)))/len(batch)/tau
            dq=g@d; dd=g.T@q
            # Chain rule through rowwise unit normalization.
            self.Wq-=lr*(X.T@norm_backward(uq,dq))
            self.Wd-=lr*(Y.T@norm_backward(ud,dd))
        return self
    def encode(self,texts,kind="contrastive",side="query"):
        if side not in ("query","document"):raise ValueError("bad side")
        X=self.feat.transform(texts)
        if kind=="sparse":return X  # sklearn TF-IDF defaults to L2 normalized rows
        if kind=="lsa":return normalize(self.lsa.transform(X))
        if kind=="contrastive":return normalize(X@(self.Wq if side=="query" else self.Wd))
        raise ValueError("unknown embedding kind")
    def signature(self,kind):
        # Fingerprint vectorizer vocabulary/IDF and projection weights; demo manifest.
        h=sha256(json.dumps(self.feat.vocabulary_,sort_keys=True).encode())
        h.update(self.feat.idf_.tobytes())
        if kind=="lsa":h.update(self.lsa.components_.tobytes())
        elif kind=="contrastive":
            h.update(self.Wq.tobytes());h.update(self.Wd.tobytes())
        elif kind!="sparse":raise ValueError(kind)
        return "day04-v1:"+kind+":"+h.hexdigest()

@dataclass
class Index:
    docs:list
    vectors:object
    signature:str
    kind:str

def build_index(model,docs,kind):
    return Index(docs,model.encode([d.text for d in docs],kind,"document"),model.signature(kind),kind)

def search(model,index,query,tenant="A",roles=("engineering",),k=3):
    if index.signature!=model.signature(index.kind):raise ValueError("incompatible embedding space")
    if k<=0:return []
    eligible=[i for i,d in enumerate(index.docs) if d.tenant==tenant and set(d.roles)&set(roles)]
    if not eligible:return []
    q=model.encode([query],index.kind,"query")
    if index.kind=="sparse":
        if q.nnz==0:return []
        scores=(index.vectors[eligible]@q.T).toarray().ravel()
    else:
        if np.linalg.norm(q)<1e-12:return []
        scores=(index.vectors[eligible]@q.T).ravel()
    # Require positive similarity as a toy abstention rule, not a calibrated threshold.
    hits=sorted(((index.docs[i],float(s)) for i,s in zip(eligible,scores) if s>0),
                key=lambda hit:(-hit[1],hit[0].chunk_id))
    return hits[:k]

def evaluate(model,docs=None):
    docs=corpus() if docs is None else docs
    out=[]
    for kind in ("sparse","lsa","contrastive"):
        idx=build_index(model,docs,kind)
        ranks=[]
        for q,gold in GOLD:
            ids=[d.chunk_id for d,s in search(model,idx,q,k=len(docs))]
            ranks.append(ids.index(gold)+1 if gold in ids else None)
        out.append(dict(model=kind,dimension=idx.vectors.shape[1],
                        recall1=sum(r==1 for r in ranks)/len(ranks),
                        recall3=sum(r is not None and r<=3 for r in ranks)/len(ranks),
                        mrr=sum(1/r if r else 0 for r in ranks)/len(ranks),ranks=ranks))
    return out

def read_day03(path):
    return [Doc(x["chunk_id"],x["source_revision"],x["tenant"],tuple(x["roles"]),x["text"])
            for x in map(json.loads,Path(path).read_text().splitlines())]

if __name__=="__main__":
    m=Models().fit()
    print("Training first/last CE",round(m.losses[0],5),round(m.losses[-1],5))
    for row in evaluate(m):print(row)
    path=Path(__file__).with_name("day03-sample-chunks.jsonl")
    if path.exists():
        docs=read_day03(path); idx=build_index(m,docs,"contrastive")
        print("Day 03 handoff",idx.vectors.shape)
        np.savez_compressed(Path(__file__).with_name("sample-embeddings.npz"),vectors=idx.vectors,
                            chunk_ids=np.array([d.chunk_id for d in docs]),signature=idx.signature)
        Path(__file__).with_name("embedding-manifest.json").write_text(json.dumps(
            {"signature":idx.signature,"dimension":idx.vectors.shape[1],"count":len(docs),
             "metric":"cosine via normalized dot", "dtype":str(idx.vectors.dtype),
             "rows":[dict(chunk_id=d.chunk_id,source_revision=d.source_revision,tenant=d.tenant,roles=d.roles)
                     for d in docs]},indent=2))
