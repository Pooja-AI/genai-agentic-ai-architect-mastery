"""Day 20: reproducible RAG revision lab. Synthetic corpus; no cloud or live models."""
from collections import Counter, deque
from dataclasses import dataclass
from math import log, log2, sqrt, ceil
import re, hashlib, json

@dataclass(frozen=True)
class Doc:
    id: str
    tenant: str
    role: str
    active: bool
    text: str

DOCS = [
    Doc("a1","alpha","reader",True,"Atlas parser approved upgrade release version 2.4.1."),
    Doc("a2","alpha","reader",True,"Atlas parser compatibility requires Java 17 runtime."),
    Doc("a3","alpha","reader",True,"Atlas parser regression tests include XML roundtrip and schema validation."),
    Doc("a4","alpha","admin",True,"Atlas parser exceptional deployment approval requires architecture board ticket."),
    Doc("a5","alpha","reader",False,"Atlas parser obsolete upgrade version 2.2.0."),
    Doc("a6","alpha","reader",True,"Boreal codec approved upgrade release version 5.2.0."),
    Doc("a7","alpha","reader",True,"Boreal codec Java 21 runtime prerequisite."),
    Doc("a8","alpha","reader",True,"Boreal codec regression tests include compression roundtrip."),
    Doc("b1","beta","reader",True,"Atlas parser approved upgrade release version 2.5.0."),
    Doc("b2","beta","reader",True,"Atlas parser compatibility requires Java 21 runtime."),
    Doc("b3","beta","reader",True,"Atlas parser regression tests include streaming parse."),
    Doc("b4","beta","admin",True,"Atlas parser exceptional approval requires Beta security board."),
    Doc("s1","alpha","reader",True,"Saffron HTTP client timeout configuration and retry backoff."),
    Doc("s2","alpha","reader",True,"Saffron HTTP client uses Atlas parser for XML decoding."),
]

def words(text):
    return re.findall(r"[a-z0-9]+(?:[.][0-9]+)*",text.lower())

def chunk(text, size, overlap):
    if size<=0 or overlap<0 or overlap>=size:
        raise ValueError("require size>overlap>=0")
    ts=text.split()
    chunks=[]
    for i in range(0,len(ts),size-overlap):
        chunks.append(" ".join(ts[i:i+size]))
        if i+size>=len(ts): break
    return chunks

def allowed(d, tenant, role):
    return role in ("reader","admin") and d.active and d.tenant==tenant and (d.role=="reader" or (d.role=="admin" and role=="admin"))

# Illustrative alias mapping; NOT a neural embedding model.
ALIASES={"jdk":"java","jvm":"java","prerequisite":"compatibility","requires":"compatibility",
         "runtime":"java","upgrade":"version","release":"version","patch":"version",
         "check":"test","tests":"test","testing":"test","validate":"validation","dependencies":"dependency"}
def normalized(text):
    return [ALIASES.get(t,t) for t in words(text)]
def vector(text, dim=128):
    v=[0]*dim
    for t in normalized(text):
        h=int(hashlib.sha256(t.encode()).hexdigest()[:16],16)
        v[h%dim]+=1
    return v

def cosine(a,b):
    if len(a)!=len(b): raise ValueError("shape mismatch")
    den=sqrt(sum(x*x for x in a)*sum(y*y for y in b))
    return sum(x*y for x,y in zip(a,b))/den if den else 0.0

def bm25(query, docs, k1=1.2,b=0.75):
    if not docs: return {}
    toks=[words(d.text) for d in docs]
    n=len(docs); avg=sum(map(len,toks))/n or 1
    scores={}
    for d,t in zip(docs,toks):
        counts=Counter(t); score=0.0
        for w in set(words(query)):
            df=sum(w in x for x in toks); tf=counts[w]
            if tf:
                idf=log(1+(n-df+0.5)/(df+0.5))
                score+=idf*tf*(k1+1)/(tf+k1*(1-b+b*len(t)/avg))
        scores[d.id]=score
    return scores

def rank(scores):
    return sorted((k for k,v in scores.items() if v>0),key=lambda k:(-scores[k],k))

def rrf(lists, k0=60):
    scores={}
    for results in lists:
        for i,key in enumerate(dict.fromkeys(results),1):
            scores[key]=scores.get(key,0)+1/(k0+i)
    return rank(scores)

def retrieve(query,tenant="alpha",role="reader",mode="hybrid",k=3,docs=DOCS):
    if k<1: raise ValueError("k must be positive")
    ds=[d for d in docs if allowed(d,tenant,role)]
    lex=rank(bm25(query,ds)); v=vector(query)
    dense=rank({d.id:cosine(v,vector(d.text)) for d in ds})
    if mode=="sparse": ids=lex
    elif mode=="hash": ids=dense
    elif mode=="hybrid": ids=rrf([lex[:8],dense[:8]])
    elif mode=="rerank":
        candidates=rrf([lex[:8],dense[:8]])
        by_id={d.id:d for d in ds}
        q=set(normalized(query))
        # Transparent lexical coverage reranker, not a cross-encoder.
        ids=sorted(candidates,key=lambda i:(-len(q&set(normalized(by_id[i].text))),candidates.index(i)))
    else: raise ValueError("unknown mode")
    return ids[:k]

def decompose(query,tenant="alpha",role="reader",k=1):
    parts=[p.strip() for p in query.split(";") if p.strip()]
    if len(parts)>4: raise ValueError("query budget exceeded")
    return list(dict.fromkeys(i for p in parts for i in retrieve(p,tenant,role,"hybrid",k)))

# Hand-authored relevance labels, deliberately small, not a held-out production benchmark.
CASES=[
 ("Atlas upgrade version", "alpha","reader",{"a1"}),
 ("Atlas JDK compatibility", "alpha","reader",{"a2"}),
 ("Atlas regression tests", "alpha","reader",{"a3"}),
 ("Boreal codec patch version", "alpha","reader",{"a6"}),
 ("Boreal Java prerequisite", "alpha","reader",{"a7"}),
 ("Boreal regression tests", "alpha","reader",{"a8"}),
 ("Atlas upgrade version", "beta","reader",{"b1"}),
 ("Atlas runtime compatibility", "beta","reader",{"b2"}),
 ("Atlas approval architecture board", "alpha","admin",{"a4"}),
 ("Saffron timeout retry", "alpha","reader",{"s1"}),
 ("Atlas version; Atlas Java; Atlas regression tests", "alpha","reader",{"a1","a2","a3"}),
 ("Boreal version; Boreal Java; Boreal tests", "alpha","reader",{"a6","a7","a8"}),
]
def metrics(ids,gold,k):
    if not gold or k<1: raise ValueError("nonempty gold and positive k required")
    ids=list(dict.fromkeys(ids))[:k]
    rel=[int(i in gold) for i in ids]
    recall=sum(rel)/len(gold)
    precision=sum(rel)/k
    mrr=next((1/(i+1) for i,r in enumerate(rel) if r),0.0)
    dcg=sum(r/log2(i+2) for i,r in enumerate(rel))
    ideal=sum(1/log2(i+2) for i in range(min(k,len(gold))))
    return {"recall":recall,"precision":precision,"mrr":mrr,"ndcg":dcg/ideal}
def evaluate(mode,k=3):
    rows=[]
    for q,t,r,gold in CASES:
        ids=decompose(q,t,r,k=1) if mode=="decompose" else retrieve(q,t,r,mode,k)
        rows.append(metrics(ids,gold,k))
    return {key:sum(row[key] for row in rows)/len(rows) for key in rows[0]}

def citation_check(claimed_source_ids,tenant,role,docs=DOCS):
    """Membership/authorization only, not factual entailment."""
    valid={d.id for d in docs if allowed(d,tenant,role)}
    return bool(claimed_source_ids) and all(i in valid for i in claimed_source_ids)

def graph_walk(graph,start,max_depth=2,max_nodes=10):
    if max_depth<0 or max_nodes<1: raise ValueError("invalid traversal budget")
    seen={start}; queue=deque([(start,0)]); out=[]
    while queue and len(out)<max_nodes:
        node,depth=queue.popleft(); out.append((node,depth))
        if depth<max_depth:
            for n in sorted(graph.get(node, [])):
                if n not in seen: seen.add(n); queue.append((n,depth+1))
    return out

def cache_key(tenant,entitlements,policy_version,index_version,model_version,prompt_version,query):
    # Reauthorize on hit; identity scope and all content-changing versions matter.
    payload=[tenant,entitlements,policy_version,index_version,model_version,prompt_version,query]
    return hashlib.sha256(json.dumps(payload,separators=(",",":")).encode()).hexdigest()

def quantile(xs,p):
    """Linear interpolation between sorted observations."""
    if not xs or not 0<=p<=1: raise ValueError("invalid quantile")
    xs=sorted(xs); i=(len(xs)-1)*p; lo=int(i); hi=ceil(i)
    return xs[lo]+(xs[hi]-xs[lo])*(i-lo)

def monthly_cost(requests,hit,input_tokens,output_tokens,price_in,price_out):
    if not 0<=hit<=1 or min(requests,input_tokens,output_tokens,price_in,price_out)<0:
        raise ValueError("invalid assumptions")
    return requests*(1-hit)*(input_tokens*price_in+output_tokens*price_out)/1e6
def burn_rate(bad,eligible,slo):
    if not 0<=bad<=eligible or eligible<=0 or not 0<slo<1: raise ValueError("invalid SLI")
    return (bad/eligible)/(1-slo)
def vector_gb(chunks,dim,copies=2,overhead=1.5,bytes_per_value=4):
    if min(chunks,dim,copies,overhead,bytes_per_value)<=0: raise ValueError("positive inputs required")
    return chunks*dim*copies*overhead*bytes_per_value/1e9

def report():
    return {"evaluation_at_3":{mode:evaluate(mode) for mode in ("sparse","hash","hybrid","rerank","decompose")},
            "evaluation_by_k":{str(k):{mode:evaluate(mode,k) for mode in ("sparse","hash","hybrid","rerank")} for k in (1,2,3,4)},
            "capacity":{"mean_inflight_at_peak":30*1.2,"vector_gb":vector_gb(1000000,768),
                        "monthly_model_cost":monthly_cost(2400000,.25,1800,300,1,4),"burn_rate":burn_rate(500,100000,.999)},
            "note":"synthetic relevance labels and hypothetical cost; no production claims"}
if __name__=="__main__":
    print(json.dumps(report(),indent=2))
