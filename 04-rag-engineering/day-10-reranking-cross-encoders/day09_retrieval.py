"""Offline educational hybrid retrieval: real BM25 + toy concept-vector cosine.
Synthetic corpus, trusted static scopes, not a production encoder/search engine.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
import json, math, re
from pathlib import Path
import numpy as np

def tokens(s):
    return re.findall(r"(?u)\w+", s.casefold())

@dataclass(frozen=True)
class Doc:
    id: str
    text: str
    artifact: str = ""
    tenant: str = "A"
    role: str = "engineering"
    revision: str = "r1"

@dataclass(frozen=True)
class Scope:
    tenant: str = "A"
    roles: tuple = ("engineering",)
    revision: str = "r1"

DOCS = [
    Doc("tree","Maven dependency tree traces transitive library paths."),
    Doc("pom","Parent POM dependencyManagement centrally specifies managed versions."),
    Doc("verify","Execute Maven clean verify to run automated build tests."),
    Doc("pr","Pull request requires reviewer approval before merge."),
    Doc("rollback","Restore a previous release by reverting the deployment."),
    Doc("advisory","Security scanner identifies vulnerable libraries from advisories."),
    Doc("log","Preserve diagnostic stack trace and build failure log."),
    Doc("jdk","Select Java runtime and compiler toolchain."),
    Doc("core","Review spring-security-core metadata and artifact coordinates.","org.springframework.security:spring-security-core"),
    Doc("web","Review spring-security-web metadata and artifact coordinates.","org.springframework.security:spring-security-web"),
    Doc("config","Review spring-security-config metadata and artifact coordinates.","org.springframework.security:spring-security-config"),
    Doc("jackson","Review jackson-databind metadata and artifact coordinates.","com.fasterxml.jackson.core:jackson-databind"),
    Doc("lock","Resolve version conflicts in the effective POM and inspect dependency mediation."),
    Doc("sandbox","Isolated sandbox runs build and checks without production credentials."),
    Doc("audit","Audit records evidence provenance, source commit and human approval."),
    Doc("secret","Maven dependency tree privileged details.",role="security"),
    Doc("foreign","Maven dependency tree other tenant.",tenant="B"),
    Doc("stale","Spring security core old artifact instructions.","org.springframework.security:spring-security-core",revision="old"),
]
# Handwritten, transparent semantic features; not learned embeddings or an oracle.
# No ingredient from a proprietary embedding service; maps synonyms to concepts.
CONCEPTS = [
    "dependency transitive indirect library path ancestry lineage origin upstream traces",
    "parent centrally central managed dependencymanagement shared pin version versions bom",
    "verify validation validate validate automated tests checks test compile compilation execute build",
    "pull request reviewer approval authorize permission endorsement signoff approve merge",
    "rollback restore revert reverting previous undo reverse recovery deployment release",
    "scanner identifies vulnerable advisories vulnerability exposure weakness cve detect",
    "diagnostic diagnostics trace log failure exception troubleshoot errors debugging",
    "java runtime compiler toolchain jdk environment",
    "spring security metadata artifact coordinates jackson databind package component library",
    "conflicts conflict mediation resolve effective competing resolution precedence",
    "isolated sandbox credentials containment isolation segregated execution secrets",
    "audit records evidence provenance commit traceability lineage accountability",
]
WORD_FEATURES = defaultdict(list)
for i,group in enumerate(CONCEPTS):
    for t in set(group.split()): WORD_FEATURES[t].append(i)

def encode(text):
    x=np.zeros(len(CONCEPTS), dtype=float)
    for t in set(tokens(text)):
        for i in WORD_FEATURES.get(t,[]): x[i]+=1
    n=np.linalg.norm(x)
    return x/n if n else x

def allowed(d,scope):
    return d.tenant == scope.tenant and d.role in scope.roles and d.revision == scope.revision

class Index:
    def __init__(self,docs=DOCS):
        self.docs={d.id:d for d in docs}
        if len(self.docs)!=len(docs): raise ValueError("duplicate doc IDs")
        self.tf={d.id:Counter(tokens(d.text)) for d in docs}
        self.length={i:sum(c.values()) for i,c in self.tf.items()}
        self.postings=defaultdict(set)
        for i,tf in self.tf.items():
            for term in tf: self.postings[term].add(i)
        self.vectors={d.id:encode(d.text) for d in docs}
    def eligible(self,scope):
        return {i for i,d in self.docs.items() if allowed(d,scope)}
    def bm25(self,q,scope=Scope(),depth=5,k1=1.2,b=.75):
        if depth<0 or not 0<=b<=1 or k1<0: raise ValueError("bad search config")
        ids=self.eligible(scope)
        if not ids or not depth: return []
        N=len(ids); avg=sum(self.length[i] for i in ids)/N
        if avg==0: return []
        scores=defaultdict(float)
        for t in set(tokens(q)):
            found=ids & self.postings.get(t,set())
            df=len(found)
            if not df: continue
            idf=math.log1p((N-df+.5)/(df+.5))
            for i in found:
                f=self.tf[i][t]
                scores[i]+=idf*f*(k1+1)/(f+k1*(1-b+b*self.length[i]/avg))
        return order(scores)[:depth]
    def dense(self,q,scope=Scope(),depth=5):
        if depth<0: raise ValueError("negative depth")
        v=encode(q)
        scores={i:float(v@self.vectors[i]) for i in self.eligible(scope)}
        return order({i:s for i,s in scores.items() if s>1e-12})[:depth]
    def exact(self,artifact,scope=Scope()):
        return sorted(i for i in self.eligible(scope) if self.docs[i].artifact==artifact and artifact)

def order(scores):
    return sorted(scores.items(),key=lambda row:(-row[1],row[0]))

def _weights(n,weights):
    if n<1: raise ValueError("need at least one branch")
    weights=[1.]*n if weights is None else [float(x) for x in weights]
    if len(weights)!=n or any(x<0 or not math.isfinite(x) for x in weights) or not any(weights):
        raise ValueError("invalid weights")
    return weights

def _validate_lists(lists,eligible):
    for rows in lists:
        ids=[i for i,_ in rows]
        if len(ids)!=len(set(ids)): raise ValueError("duplicate within branch")
        if eligible is not None and not set(ids)<=eligible: raise PermissionError("unscoped candidates")
        if any(not math.isfinite(float(s)) for _,s in rows): raise ValueError("nonfinite score")
        if any(rows[j][1]<rows[j+1][1] for j in range(len(rows)-1)):
            raise ValueError("branch must be ordered by descending score")

def rrf(lists,rank_constant=60,weights=None,top_k=5,eligible=None):
    """One-based ranks; absent branch contributes zero. Ties broken by ID.
    Caller supplies ranked, deduped and authorized lists. Reject suspect lists.
    """
    if not math.isfinite(rank_constant) or rank_constant<0 or top_k<0:
        raise ValueError("bad rank constant/top_k")
    w=_weights(len(lists),weights); _validate_lists(lists,eligible)
    scores=defaultdict(float)
    for weight,rows in zip(w,lists):
        if weight==0: continue
        for rank,(i,_) in enumerate(rows,1):
            scores[i]+=weight/(rank_constant+rank)
    return order(scores)[:top_k]

def explain_rrf(lists,doc_id,rank_constant=60,weights=None):
    w=_weights(len(lists),weights)
    _validate_lists(lists,None)
    if not math.isfinite(rank_constant) or rank_constant<0: raise ValueError("bad k")
    return [{"branch":b,"rank":r,"weight":w[b],"contribution":w[b]/(rank_constant+r)}
            for b,rows in enumerate(lists) for r,(i,_) in enumerate(rows,1) if i==doc_id]

def weighted_minmax(lists,weights=None,top_k=5,eligible=None):
    """Educational policy: normalize each returned list separately;
    missing item=0; all ties/singleton=1; weights normalized to sum one.
    This is NOT byte-equivalent to a vendor's normalization processor.
    """
    if top_k<0: raise ValueError("negative top_k")
    w=_weights(len(lists),weights); _validate_lists(lists,eligible)
    w=[x/sum(w) for x in w]; scores=defaultdict(float)
    for weight,rows in zip(w,lists):
        if not rows or weight==0: continue
        hi=max(s for _,s in rows); lo=min(s for _,s in rows)
        for i,s in rows: scores[i]+=weight*((s-lo)/(hi-lo) if hi>lo else 1.)
    return order(scores)[:top_k]

def retrieve(index,q,scope=Scope(),depth=5,top_k=5,rank_constant=60,weights=None):
    a=index.bm25(q,scope,depth); b=index.dense(q,scope,depth)
    return rrf([a,b],rank_constant,weights,top_k,index.eligible(scope))

def routed(index,q,scope=Scope(),depth=5,top_k=5):
    """Optional deterministic exact route for explicit coordinates only."""
    if re.fullmatch(r"[\w.-]+:[\w.-]+",q.strip()):
        return [(i,1.) for i in index.exact(q.strip(),scope)][:top_k]
    return retrieve(index,q,scope,depth,top_k)

# Fixed illustrative query set; authored with toy concepts, not independent test.
# Relevance grades: 2=primary, 1=helpful secondary.
QUERIES = [
 ("spring-security-core",{"core":2},"identifier"),
 ("spring-security-web",{"web":2},"identifier"),
 ("org.springframework.security:spring-security-config",{"config":2},"identifier"),
 ("com.fasterxml.jackson.core:jackson-databind",{"jackson":2},"identifier"),
 ("undo deployment",{"rollback":2},"semantic"),
 ("indirect upstream ancestry",{"tree":2},"semantic"),
 ("endorsement before integration",{"pr":2},"semantic"),
 ("traceability accountability",{"audit":2},"semantic"),
 ("containment segregated execution",{"sandbox":2},"semantic"),
 ("central dependency version conflict",{"pom":2,"lock":1},"mixed"),
 ("Maven build tests and isolated checks",{"verify":2,"sandbox":1},"mixed"),
 ("security vulnerability detect library",{"advisory":2},"mixed"),
 ("Maven dependency tree",{"tree":2,"lock":1},"mixed"),
 ("compiler Java build tests",{"jdk":2,"verify":1},"mixed"),
 ("failure troubleshooting exception",{"log":2},"mixed"),
]
def metrics(ranked,gold,k):
    if k<=0 or not gold: raise ValueError("need positive k and gold")
    ids=[i for i,_ in ranked[:k]]
    if len(ids)!=len(set(ids)): raise ValueError("duplicate results")
    good={i for i,v in gold.items() if v>0}
    hit=[r for r,i in enumerate(ids,1) if i in good]
    recall=len(hit)/len(good) if good else 0.
    dcg=sum((2**gold.get(i,0)-1)/math.log2(r+1) for r,i in enumerate(ids,1))
    ideal=sum((2**v-1)/math.log2(r+1) for r,v in enumerate(sorted(gold.values(),reverse=True)[:k],1))
    return {"recall":recall,"mrr":1/hit[0] if hit else 0.,"ndcg":dcg/ideal if ideal else 0.}

def benchmark(index,depth=5,rank_constant=60):
    methods=["BM25","Toy dense","RRF","Weighted min-max","Exact-routed RRF"]
    detail=[]
    for q,gold,kind in QUERIES:
        a=index.bm25(q,depth=depth);b=index.dense(q,depth=depth)
        ranked=[a,b,rrf([a,b],rank_constant,top_k=depth,eligible=index.eligible(Scope())),
                weighted_minmax([a,b],weights=[.5,.5],top_k=depth,eligible=index.eligible(Scope())),
                routed(index,q,depth=depth,top_k=depth)]
        for m,ranking in zip(methods,ranked):
            detail.append(dict(query=q,slice=kind,method=m,results=[i for i,s in ranking],
                               recall1=metrics(ranking,gold,1)["recall"],
                               recall3=metrics(ranking,gold,3)["recall"],
                               mrr3=metrics(ranking,gold,3)["mrr"],
                               ndcg3=metrics(ranking,gold,3)["ndcg"]))
    summary=[]
    for m in methods:
        for seg in ("all","identifier","semantic","mixed"):
            rows=[r for r in detail if r["method"]==m and (seg=="all" or r["slice"]==seg)]
            summary.append(dict(method=m,slice=seg,n=len(rows),**{s:sum(row[s] for row in rows)/len(rows)
                       for s in ("recall1","recall3","mrr3","ndcg3")}))
    return {"depth":depth,"rank_constant":rank_constant,"summary":summary,"detail":detail}

if __name__=="__main__":
    ix=Index()
    result=benchmark(ix)
    for row in result["summary"]:
        print(row)
    Path(__file__).with_name("benchmark-results.json").write_text(json.dumps(result,indent=2))
