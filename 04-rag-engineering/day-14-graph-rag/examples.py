"""Graph RAG lab: fictional Maven dependency/advisory graph.
No real CVEs, package version recommendations, LLM or external connection."""
from dataclasses import dataclass, asdict
from collections import defaultdict, Counter, deque
from math import log, sqrt
from pathlib import Path
import re, json

@dataclass(frozen=True)
class Scope:
    tenant: str = "A"
    repo: str = "platform"
    revision: str = "r14"
    roles: tuple = ("engineering",)

@dataclass(frozen=True)
class Node:
    id: str
    kind: str
    name: str
    tenant: str = "A"
    repo: str = "platform"
    revision: str = "r14"
    role: str = "engineering"

@dataclass(frozen=True)
class Edge:
    id: str
    src: str
    rel: str
    dst: str
    source: str
    text: str
    tenant: str = "A"
    repo: str = "platform"
    revision: str = "r14"
    role: str = "engineering"

NODES = [
    Node("portal","service","Portal service"),
    Node("payments","service","Payments service"),
    Node("reports","service","Reports service"),
    Node("search","service","Search service"),
    Node("jobs","service","Jobs service"),
    Node("web","module","portal-web module"),
    Node("pay","module","payments-core module"),
    Node("report","module","reports-core module"),
    Node("query","module","search-api module"),
    Node("batch","module","jobs-batch module"),
    Node("http","artifact","demo:http-client:1.0"),
    Node("json","artifact","demo:json-parser:1.0"),
    Node("shared","artifact","demo:shared-codec:1.0"),
    Node("crypto","artifact","demo:crypto-utils:2.0"),
    Node("old","artifact","demo:shared-codec:0.9",revision="r13"),
    Node("other","artifact","demo:foreign-lib:1.0",tenant="B"),
    Node("secret","artifact","demo:restricted-lib:1.0",role="security"),
    Node("a1","advisory","VULN-DEMO-001"),
    Node("a2","advisory","VULN-DEMO-002"),
    Node("a3","advisory","VULN-DEMO-003"),
]
NODE_NAMES={n.id:n.name for n in NODES}
def edge(i,s,r,t,source,**meta):
    verbs={"HAS_MODULE":"contains","DEPENDS_ON":"depends on","AFFECTED_BY":"is affected by"}
    return Edge(i,s,r,t,source,f"{NODE_NAMES[s]} {verbs[r]} {NODE_NAMES[t]}.",**meta)

EDGES=[
    edge("e01","portal","HAS_MODULE","web","repo://A/platform/r14/portal/pom.xml#modules"),
    edge("e02","payments","HAS_MODULE","pay","repo://A/platform/r14/payments/pom.xml#modules"),
    edge("e03","reports","HAS_MODULE","report","repo://A/platform/r14/reports/pom.xml#modules"),
    edge("e04","search","HAS_MODULE","query","repo://A/platform/r14/search/pom.xml#modules"),
    edge("e05","jobs","HAS_MODULE","batch","repo://A/platform/r14/jobs/pom.xml#modules"),
    edge("e06","web","DEPENDS_ON","http","repo://A/platform/r14/portal/tree.txt#12"),
    edge("e07","web","DEPENDS_ON","json","repo://A/platform/r14/portal/tree.txt#16"),
    edge("e08","pay","DEPENDS_ON","crypto","repo://A/platform/r14/payments/tree.txt#8"),
    edge("e09","pay","DEPENDS_ON","http","repo://A/platform/r14/payments/tree.txt#11"),
    edge("e10","report","DEPENDS_ON","json","repo://A/platform/r14/reports/tree.txt#6"),
    edge("e11","query","DEPENDS_ON","http","repo://A/platform/r14/search/tree.txt#7"),
    edge("e12","batch","DEPENDS_ON","crypto","repo://A/platform/r14/jobs/tree.txt#4"),
    edge("e13","http","DEPENDS_ON","shared","repo://A/platform/r14/resolved/http/tree.txt#3"),
    edge("e14","json","DEPENDS_ON","shared","repo://A/platform/r14/resolved/json/tree.txt#5"),
    edge("e15","shared","AFFECTED_BY","a1","fixture://A/r14/advisories/001"),
    edge("e16","crypto","AFFECTED_BY","a2","fixture://A/r14/advisories/002"),
    edge("e17","json","AFFECTED_BY","a3","fixture://A/r14/advisories/003"),
    edge("e18","shared","DEPENDS_ON","http","fixture://A/r14/cycle"),
    edge("e19","web","DEPENDS_ON","old","repo://A/platform/r13/portal/tree.txt#4",revision="r13"),
    edge("e20","pay","DEPENDS_ON","other","repo://B/platform/r14/private",tenant="B"),
    edge("e21","batch","DEPENDS_ON","secret","repo://A/platform/r14/private",role="security"),
    edge("e22","secret","AFFECTED_BY","a3","fixture://A/r14/restricted",role="security"),
    edge("e23","web","DEPENDS_ON","crypto","repo://A/platform/r14/restricted",role="security"),
]
# An edge may be authorized but its endpoint is not: pre-filter both.
EDGES.append(edge("e24","query","DEPENDS_ON","secret","fixture://A/r14/mixed"))

TRANSITIONS={("service","HAS_MODULE","module"),("module","DEPENDS_ON","artifact"),
             ("artifact","DEPENDS_ON","artifact"),("artifact","AFFECTED_BY","advisory")}
ALLOWED_RELS={"HAS_MODULE","DEPENDS_ON","AFFECTED_BY"}

def scoped(item,scope):
    return (item.tenant,item.repo,item.revision)==(scope.tenant,scope.repo,scope.revision) and item.role in scope.roles

class Graph:
    def __init__(self,nodes=NODES,edges=EDGES):
        self.nodes={n.id:n for n in nodes}; self.edges={e.id:e for e in edges}
        if len(self.nodes)!=len(nodes) or len(self.edges)!=len(edges): raise ValueError("duplicate IDs")
        for e in edges:
            if e.src not in self.nodes or e.dst not in self.nodes: raise ValueError("dangling endpoint")
            if (self.nodes[e.src].kind,e.rel,self.nodes[e.dst].kind) not in TRANSITIONS:
                raise ValueError("invalid edge schema")
            if not e.source or not e.text: raise ValueError("missing evidence")

    def allowed(self,scope):
        nodes={i for i,n in self.nodes.items() if scoped(n,scope)}
        edges={i:e for i,e in self.edges.items() if scoped(e,scope) and e.src in nodes and e.dst in nodes}
        return nodes,edges

    def resolve(self,name,kind,scope):
        allowed,_=self.allowed(scope)
        ids=[i for i in sorted(allowed) if self.nodes[i].kind==kind and self.nodes[i].name.casefold()==name.strip().casefold()]
        if len(ids)!=1: return None
        return ids[0]

@dataclass(frozen=True)
class Limits:
    hops: int = 4
    expanded: int = 100
    paths: int = 5
    words: int = 90
    def __post_init__(self):
        if not (1<=self.hops<=8 and 1<=self.expanded<=10000 and 1<=self.paths<=50 and 1<=self.words<=1000):
            raise ValueError("invalid limits")

def traverse(graph, start, target, scope=Scope(), limits=Limits()):
    """Bounded BFS over node-simple directed paths. Count scanned edge
    candidates, not just successful extensions. Scoped adjacency built first."""
    nodes,edges=graph.allowed(scope)
    if start not in nodes or target not in nodes: return [],0,False
    adj=defaultdict(list)
    for i in sorted(edges):
        e=edges[i]
        if e.rel in ALLOWED_RELS: adj[e.src].append(e)
    q=deque([(start,(start,),())]); found=[]; expanded=0; truncated=False
    while q:
        cur,visited,path=q.popleft()
        if cur==target:
            if len(found)>=limits.paths: truncated=True; break
            found.append(path); continue
        if len(path)>=limits.hops:
            # This isn't an exhaustive graph search beyond the supplied radius.
            if adj[cur]: truncated=True
            continue
        for e in adj[cur]:
            if expanded>=limits.expanded: return found,expanded,True
            expanded+=1
            if e.dst not in visited: q.append((e.dst,visited+(e.dst,),path+(e.id,)))
    return found,expanded,truncated

def validate_path(graph,path,start,target,scope=Scope(),hops=4):
    _,allowed=graph.allowed(scope)
    if not path or len(path)>hops or not set(path)<=set(allowed): return False
    seen={start}; cur=start
    for i in path:
        e=allowed[i]
        if e.src!=cur or e.dst in seen or e.rel not in ALLOWED_RELS: return False
        cur=e.dst; seen.add(cur)
    return cur==target

def pack_paths(graph,paths,start,target,scope=Scope(),limits=Limits()):
    selected=[]; ids=[]; seen=set(); used=0
    for path in paths:
        if not validate_path(graph,path,start,target,scope,limits.hops): raise PermissionError("invalid or inaccessible path")
        new=[i for i in path if i not in seen]
        cost=sum(len(graph.edges[i].text.split()) for i in new)
        if used+cost>limits.words: continue
        selected.append(tuple(path)); ids+=new; seen.update(new); used+=cost
    return selected,ids,used

def tokens(text): return re.findall(r"(?u)\w+",text.casefold())

def tfidf_rank(query, docs):
    """Actual sparse TF-IDF cosine, no semantic/dense model."""
    counts={i:Counter(tokens(t)) for i,t in docs.items()}
    n=len(counts); df=Counter(t for c in counts.values() for t in c)
    idf={t:log((n+1)/(d+1))+1 for t,d in df.items()}
    def vec(c): return {t:v*idf[t] for t,v in c.items() if t in idf}
    q=vec(Counter(tokens(query))); qn=sqrt(sum(v*v for v in q.values()))
    out=[]
    for i,c in counts.items():
        v=vec(c); vn=sqrt(sum(x*x for x in v.values()))
        score=sum(w*v.get(t,0) for t,w in q.items())/(qn*vn) if qn and vn else 0.0
        if score>0: out.append((i,score))
    return sorted(out,key=lambda x:(-x[1],x[0]))

def answer(service, advisory, *, graph=None, scope=Scope(), limits=Limits(), mode="graph", k=4):
    """Known entity pair. Return cited path evidence, never generated prose."""
    graph=graph or Graph()
    if mode not in ("graph","sparse"): raise ValueError("unsupported mode")
    if k<1: raise ValueError("k must be positive")
    start=graph.resolve(service,"service",scope); target=graph.resolve(advisory,"advisory",scope)
    out={"status":"clarify","paths":[],"ids":[],"words":0,"expanded":0,"truncated":False,"evidence":[]}
    if start is None or target is None: return out
    if mode=="graph":
        paths,expanded,truncated=traverse(graph,start,target,scope,limits)
        chosen,ids,used=pack_paths(graph,paths,start,target,scope,limits)
        out.update(paths=chosen,ids=ids,words=used,expanded=expanded,truncated=truncated)
    else:
        _,allowed=graph.allowed(scope)
        ranked=tfidf_rank(f"Which dependency path connects {service} to {advisory}?",
                          {i:e.text for i,e in allowed.items()})
        ids=[]; used=0
        for i,_ in ranked[:k]:
            charge=len(allowed[i].text.split())
            if used+charge<=limits.words: ids.append(i);used+=charge
        # Identical path-validation principle. Baseline may only use returned
        # snippets, not borrow missing edges from the full graph.
        sub=Graph(list(graph.nodes.values()),[allowed[i] for i in ids])
        paths,expanded,truncated=traverse(sub,start,target,scope,limits)
        chosen,_,_=pack_paths(sub,paths,start,target,scope,limits)
        out.update(paths=chosen,ids=ids,words=used,expanded=expanded,truncated=truncated)
    if not out["paths"]:
        out["status"]="abstain";return out
    # Return citations only for edges in valid selected paths.
    out["status"]="path_found"
    all_ids=list(dict.fromkeys(i for path in out["paths"] for i in path))
    _,allowed=graph.allowed(scope)
    out["evidence"]=[{"edge_id":i,"source":allowed[i].source,"text":allowed[i].text} for i in all_ids]
    return out

# Independent scoring labels not used by retrieval, but authored from the same fixture.
# Any complete listed path is successful; no claim of exhaustive impact.
CASES=[
 ("Portal service","VULN-DEMO-001",[("e01","e06","e13","e15"),("e01","e07","e14","e15")]),
 ("Portal service","VULN-DEMO-003",[("e01","e07","e17")]),
 ("Payments service","VULN-DEMO-001",[("e02","e09","e13","e15")]),
 ("Payments service","VULN-DEMO-002",[("e02","e08","e16")]),
 ("Reports service","VULN-DEMO-001",[("e03","e10","e14","e15")]),
 ("Reports service","VULN-DEMO-003",[("e03","e10","e17")]),
 ("Search service","VULN-DEMO-001",[("e04","e11","e13","e15")]),
 ("Jobs service","VULN-DEMO-002",[("e05","e12","e16")]),
]

def benchmark(limits=Limits(),k=4):
    rows=[]
    for mode in ("sparse","graph"):
        for svc,a,gold in CASES:
            s=answer(svc,a,limits=limits,mode=mode,k=k)
            complete=any(p in gold for p in s["paths"])
            rows.append(dict(mode=mode,service=svc,advisory=a,complete=complete,status=s["status"],words=s["words"],edges=len(s["ids"]),expanded=s["expanded"]))
    summary=[]
    for mode in ("sparse","graph"):
        r=[x for x in rows if x["mode"]==mode]
        summary.append({"mode":mode,"n":len(r),"complete":sum(x["complete"] for x in r)/len(r),
                         "abstentions":sum(x["status"]=="abstain" for x in r),
                         "mean_words":sum(x["words"] for x in r)/len(r),
                         "mean_edges":sum(x["edges"] for x in r)/len(r)})
    return {"limits":asdict(limits),"baseline_k":k,"summary":summary,"cases":rows}

def tree_bound(branching,hops):
    if branching<0 or hops<0: raise ValueError("nonnegative inputs")
    return sum(branching**i for i in range(hops+1))

def personalized_pagerank(graph, seed, scope=Scope(), alpha=.85, steps=50):
    """Fixed-iteration personalized PageRank with dangling mass returned to seed.
    Node score is a ranking signal, not a claim of dependency impact."""
    if not 0<=alpha<1 or steps<1: raise ValueError("invalid parameters")
    nodes,edges=graph.allowed(scope)
    if seed not in nodes: raise PermissionError("unscoped seed")
    adj=defaultdict(set)
    for e in edges.values(): adj[e.src].add(e.dst)
    rank={n:float(n==seed) for n in sorted(nodes)}
    for _ in range(steps):
        new={n:0. for n in rank};new[seed]=1-alpha
        for n,p in rank.items():
            if adj[n]:
                for v in sorted(adj[n]): new[v]+=alpha*p/len(adj[n])
            else: new[seed]+=alpha*p
        rank=new
    return dict(sorted(rank.items(),key=lambda item:(-item[1],item[0])))

def impact_scan(advisory,*,graph=None,scope=Scope(),limits=Limits()):
    """Small fixture: enumerate authorized service seeds, trace each to advisory.
    Production should use a bounded reverse traversal for efficiency; do not
    interpret no path as unaffected or this list as complete."""
    graph=graph or Graph()
    nodes,_=graph.allowed(scope)
    return {graph.nodes[i].name:answer(graph.nodes[i].name,advisory,graph=graph,scope=scope,limits=limits)
            for i in sorted(nodes) if graph.nodes[i].kind=="service"}

if __name__=="__main__":
    r=benchmark()
    print(json.dumps(r["summary"],indent=2))
    print(json.dumps(answer("Portal service","VULN-DEMO-001"),indent=2))
    Path(__file__).with_name("benchmark-results.json").write_text(json.dumps(r,indent=2))
