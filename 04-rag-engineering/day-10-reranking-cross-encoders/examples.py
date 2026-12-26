"""Day 10: offline reranking with learned pair features and a toy attention head.

Reuses Day 09 synthetic retrieval, not real neural embeddings. The learned
pointwise ranker is logistic regression, NOT a pretrained Transformer.
"""
import math, json, re
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from day09_retrieval import Index, Scope, DOCS, QUERIES, tokens, encode, order, rrf, metrics

# Distinct training query strings; documents and handcrafted semantic
# vocabulary are shared with the illustrative evaluation. Not independent IR data.
TRAIN = [
    ("find spring-security-config artifact",{"config":2}),
    ("where spring-security-core library",{"core":2}),
    ("metadata spring-security-web",{"web":2}),
    ("jackson-databind artifact details",{"jackson":2}),
    ("org.springframework.security:spring-security-core",{"core":2}),
    ("show transitive dependency lineage",{"tree":2}),
    ("pin centrally managed library",{"pom":2}),
    ("run compile validation checks",{"verify":2,"jdk":1}),
    ("who must signoff on merge",{"pr":2}),
    ("reverse release recovery",{"rollback":2}),
    ("find cve exposure",{"advisory":2}),
    ("debugging errors stack trace",{"log":2}),
    ("choose JDK toolchain",{"jdk":2}),
    ("dependency precedence resolution",{"lock":2}),
    ("segregated build secrets",{"sandbox":2}),
    ("commit provenance records",{"audit":2}),
    ("shared bom version precedence",{"pom":2,"lock":1}),
    ("isolated checks before merge",{"sandbox":2,"verify":1,"pr":1}),
]
FEATURES=["query_coverage","doc_coverage","jaccard","concept_cosine","exact_artifact","artifact_mismatch","query_bigram_coverage"]
ARTIFACT_RE=re.compile(r"(?<![\w.-])(?:[\w.-]+:)?(?:spring-security-[\w-]+|jackson-databind)(?![\w.-])")

def artifact_mentions(query):
    # Educational closed-domain parser. Never infer authorization or version.
    return set(ARTIFACT_RE.findall(query.casefold()))

def pair_features(q,doc):
    qt,dt=tokens(q),tokens(doc.text)
    Q,D=set(qt),set(dt)
    inter=len(Q&D); union=len(Q|D)
    qb=set(zip(qt,qt[1:])); db=set(zip(dt,dt[1:]))
    a=doc.artifact.casefold()
    # Full coordinate equality or artifactId equality, not substring.
    mention=artifact_mentions(q)
    candidates={a,a.split(":")[-1]} if a else set()
    exact=bool(mention & candidates)
    mismatch=bool(mention and a and not exact)
    return np.array([inter/max(1,len(Q)),inter/max(1,len(D)),
        inter/max(1,union),float(encode(q)@encode(doc.text)),
        float(exact),float(mismatch),len(qb&db)/max(1,len(qb))])

class PairRanker:
    def __init__(self):
        self.model=LogisticRegression(C=4.,max_iter=1000,random_state=7,class_weight="balanced")
        self.ready=False
    def fit(self,index,scope=Scope()):
        X=[];y=[]
        ids=sorted(index.eligible(scope))
        for q,gold in TRAIN:
            for i in ids:
                X.append(pair_features(q,index.docs[i]))
                y.append(int(gold.get(i,0)>0))
        self.model.fit(np.array(X),y)
        self.ready=True
        return self
    def scores(self,q,docs):
        if not self.ready: raise RuntimeError("fit first")
        if not docs: return np.array([])
        # Raw decision logits, not calibrated probabilities.
        return self.model.decision_function(np.array([pair_features(q,d) for d in docs]))
    def explain(self,q,doc):
        if not self.ready: raise RuntimeError("fit first")
        x=pair_features(q,doc)
        return dict(zip(FEATURES,(x*self.model.coef_[0]).tolist()))

def shortlist(ix,q,scope=Scope(),branch_depth=5,candidate_k=8):
    if branch_depth<0 or candidate_k<0: raise ValueError("negative budget")
    a=ix.bm25(q,scope,branch_depth);b=ix.dense(q,scope,branch_depth)
    return rrf([a,b],60,top_k=candidate_k,eligible=ix.eligible(scope))

def rerank(ix,ranker,q,candidates,scope=Scope(),top_k=3,required_artifact=None):
    """Same candidate set; scope and optional identity enforced before scoring."""
    if top_k<0: raise ValueError("negative top_k")
    ids=[i for i,s in candidates]
    if len(ids)!=len(set(ids)): raise ValueError("duplicate candidate IDs")
    if not set(ids)<=ix.eligible(scope): raise PermissionError("unscoped candidate")
    if required_artifact is not None:
        ids=[i for i in ids if ix.docs[i].artifact==required_artifact]
    if not ids or top_k==0:return []
    scores=ranker.scores(q,[ix.docs[i] for i in ids])
    if len(scores)!=len(ids) or not np.isfinite(scores).all(): raise ValueError("invalid scores")
    return sorted(zip(ids,map(float,scores)),key=lambda row:(-row[1],row[0]))[:top_k]

def precision(ranked,gold,k):
    # Fixed denominator K: unfilled positions count as no hit.
    if k<1: raise ValueError("k positive")
    return sum(gold.get(i,0)>0 for i,_ in ranked[:k])/k

def evaluate(ix,ranker,branch_depth=5,candidate_k=8,top_k=3):
    if top_k<1: raise ValueError("k positive")
    rows=[]
    for q,gold,kind in QUERIES:
        c=shortlist(ix,q,branch_depth=branch_depth,candidate_k=candidate_k)
        post=rerank(ix,ranker,q,c,top_k=top_k)
        ceiling=metrics(c,gold,max(1,len(c)))["recall"]
        for method,ranked in [("RRF",c[:top_k]),("Pair rerank",post)]:
            m=metrics(ranked,gold,top_k)
            rows.append(dict(query=q,slice=kind,method=method,candidates=len(c),
              candidate_recall=ceiling,ids=[i for i,_ in ranked],
              hit1=float(bool(ranked) and gold.get(ranked[0][0],0)>0),
              precision=precision(ranked,gold,top_k),**m))
    summary=[]
    for method in ("RRF","Pair rerank"):
        for seg in ("all","identifier","semantic","mixed"):
            group=[r for r in rows if r["method"]==method and (seg=="all" or r["slice"]==seg)]
            summary.append(dict(method=method,slice=seg,n=len(group),**{
                k:sum(r[k] for r in group)/len(group) for k in
                ("candidates","candidate_recall","hit1","precision","recall","mrr","ndcg")}))
    return dict(branch_depth=branch_depth,candidate_k=candidate_k,top_k=top_k,summary=summary,detail=rows)

def stable_softmax(x):
    a=np.asarray(x,dtype=float)
    exp=np.exp(a-np.max(a,axis=-1,keepdims=True))
    return exp/exp.sum(axis=-1,keepdims=True)

def attention_demo(q_tokens,d_tokens):
    """Single hand-built scaled-dot-product attention head, not trained.
    Identity projection, no position embedding, no Transformer stack, no relevance head.
    Illustrates how joint query tokens attend over document tokens.
    """
    vocab={"[CLS]":[.1,.1,.1,.1],"[SEP]":[0.,0.,0.,0.],
      "java":[1.,0.,0.,0.],"compiler":[.9,.2,0.,0.],"runtime":[.7,.1,0.,0.],
      "spring":[0.,1.,0.,0.],"security":[0.,.9,.2,0.],
      "core":[0.,.8,.4,0.],"web":[0.,.8,0.,.4],
      "build":[.8,0.,.2,0.],"tests":[.6,0.,.3,.1]}
    words=["[CLS]"]+q_tokens+["[SEP]"]+d_tokens+["[SEP]"]
    X=np.array([vocab.get(t,[0.,0.,0.,0.]) for t in words])
    A=stable_softmax((X@X.T)/math.sqrt(X.shape[1]))
    return words,A,A@X

if __name__=="__main__":
    ix=Index();ranker=PairRanker().fit(ix)
    result=evaluate(ix,ranker)
    for row in result["summary"]:print(row)
    Path(__file__).with_name("benchmark-results.json").write_text(json.dumps(result,indent=2))
