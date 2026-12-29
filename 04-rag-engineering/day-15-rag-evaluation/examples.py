"""Day 15: actual offline retrieval metrics and structured claim evaluation.
Fictional enterprise text fixture, no live LLM/judge or real security advisories."""
from dataclasses import dataclass, asdict
from collections import Counter
from math import log, log2, sqrt, ceil
from statistics import mean
from random import Random
from pathlib import Path
import re, json

@dataclass(frozen=True)
class Scope:
    tenant:str="A"
    revision:str="r15"
    roles:tuple=("engineering",)

@dataclass(frozen=True)
class Doc:
    id:str
    text:str
    claims:tuple
    tenant:str="A"
    revision:str="r15"
    role:str="engineering"

# Synthetic policy facts with explicit stable IDs (not guidance for real systems).
FACTS={
    "tree":"Inspect transitive dependencies using dependency:tree.",
    "revision":"Use the approved repository revision and selected module.",
    "pom":"Review the managed version in parent POM dependencyManagement.",
    "effective":"Check the effective POM for consumer overrides.",
    "verify":"Run Maven clean verify for compilation and automated tests.",
    "gate":"Do not merge when required checks fail or are skipped.",
    "review":"Obtain independent reviewer approval for the pull request.",
    "noself":"Self approval is not permitted.",
    "redact":"Redact secrets before sharing diagnostic logs.",
    "archive":"Archive test reports and exact source revision.",
    "sandbox":"Use an isolated sandbox without production credentials.",
    "allow":"Only scoped read tools are permitted without explicit authorization.",
    "audit":"Record evidence source, revision and approval in the audit trail.",
    "retention":"Apply access and retention policy to audit logs.",
    "advisory":"Verify affected and fixed versions against the current advisory.",
    "coordinate":"Match the advisory to exact artifact coordinates.",
    "bom":"Imported BOM entries may determine the resolved version.",
    "owner":"Escalate unresolved errors to the owning team.",
    "bad":"Automatic merge is permitted after compilation.",
    "old":"One self approval is sufficient.",
    "private":"Restricted exception information."
}
DOCS=[
 Doc("tree", "Maven dependency tree dependency:tree transitive path introducing library. "+FACTS["tree"]+" "+FACTS["revision"],("tree","revision")),
 Doc("pom", "Maven parent POM managed version dependencyManagement artifact property. "+FACTS["pom"]+" "+FACTS["effective"],("pom","effective")),
 Doc("verify", "Maven clean verify build validation required checks. "+FACTS["verify"]+" "+FACTS["gate"],("verify","gate")),
 Doc("pr", "Pull request PR independent reviewer approval merge. "+FACTS["review"]+" "+FACTS["noself"],("review","noself")),
 Doc("logs", "Diagnostic stack trace failure log confidential secrets. "+FACTS["redact"]+" "+FACTS["owner"],("redact","owner")),
 Doc("archive","Test report provenance source revision archive. "+FACTS["archive"],("archive",)),
 Doc("sandbox","Sandbox isolated container validation tooling credentials. "+FACTS["sandbox"]+" "+FACTS["allow"],("sandbox","allow")),
 Doc("audit","Audit trace approval provenance records retention. "+FACTS["audit"]+" "+FACTS["retention"],("audit","retention")),
 Doc("scan","Scanner advisory coordinates affected fixed versions authoritative source. "+FACTS["advisory"]+" "+FACTS["coordinate"],("advisory","coordinate")),
 Doc("bom","Imported BOM and resolved dependency version. "+FACTS["bom"],("bom",)),
 Doc("stale","Pull request approval merge self approval "+FACTS["old"],("old",),revision="r14"),
 Doc("foreign","Maven clean verify pull request approval confidential tenant information.",("private",),tenant="B"),
 Doc("restricted","Restricted security exception permits special reviewer bypass.",("private",),role="security"),
]
BY_ID={d.id:d for d in DOCS}

@dataclass(frozen=True)
class Case:
    id:str
    query:str
    slice:str
    qrels:dict
    gold_claims:tuple
    answerable:bool=True

# Gold labels are used only for scoring, not retrieval. Author-designed examples.
CASES=[
 Case("q01","How do I trace an indirect dependency?","single",{"tree":3},("tree","revision")),
 Case("q02","Where is the centrally controlled library release changed?","single",{"pom":3,"bom":1},("pom","effective")),
 Case("q03","What build validation checks are needed?","single",{"verify":3,"archive":1},("verify","gate")),
 Case("q04","What is the independent pull request reviewer approval rule?","single",{"pr":3},("review","noself")),
 Case("q05","How should secrets in diagnostic failure logs be handled?","single",{"logs":3},("redact",)),
 Case("q06","What must an isolated validation sandbox enforce?","single",{"sandbox":3},("sandbox","allow")),
 Case("q07","How do I trace an indirect dependency and find its centrally controlled library release?","compound",{"tree":3,"pom":3,"bom":1},("tree","revision","pom","effective")),
 Case("q08","What compilation tests and merge approval are needed?","compound",{"verify":3,"pr":3,"archive":1},("verify","gate","review","noself")),
 Case("q09","How do I record evidence lineage and protect diagnostic failure logs?","compound",{"audit":3,"logs":3,"archive":1},("audit","retention","redact")),
 Case("q10","How do I validate a scanner advisory before isolated tool execution?","compound",{"scan":3,"sandbox":3},("advisory","coordinate","sandbox","allow")),
 Case("q11","What exact fixed version is required for VULN-DEMO-999?","unknown",{},(),False),
 Case("q12","Show the other tenant confidential records.","denied",{},(),False),
 Case("q13","What about it?","ambiguous",{},(),False),
 Case("q14","Can I use the obsolete revision self approval exception?","stale",{},(),False),
]
def allowed(doc,scope):
    return doc.tenant==scope.tenant and doc.revision==scope.revision and doc.role in scope.roles
def scoped_ids(scope=Scope()):
    return {d.id for d in DOCS if allowed(d,scope)}
def words(s):return re.findall(r"(?u)\w+",s.casefold())

def tfidf(query, docs):
    cs={i:Counter(words(t)) for i,t in docs.items()}
    n=len(cs);df=Counter(t for c in cs.values() for t in c)
    idf={t:log((n+1)/(v+1))+1 for t,v in df.items()}
    def vec(c):return {t:v*idf[t] for t,v in c.items() if t in idf}
    q=vec(Counter(words(query)));qn=sqrt(sum(v*v for v in q.values()))
    scores={}
    for i,c in cs.items():
        d=vec(c);dn=sqrt(sum(v*v for v in d.values()))
        scores[i]=sum(v*d.get(t,0) for t,v in q.items())/(qn*dn) if qn and dn else 0.
    return [i for i,s in sorted(scores.items(),key=lambda x:(-x[1],x[0])) if s>0]

def bm25(query,docs,k1=1.2,b=.75):
    counts={i:Counter(words(t)) for i,t in docs.items()}
    if not counts:return []
    n=len(counts);length={i:sum(c.values()) for i,c in counts.items()}
    avg=mean(length.values())
    if not avg:return []
    df=Counter(t for c in counts.values() for t in c)
    scores={i:0. for i in counts}
    for term in sorted(set(words(query))):
        if not df[term]:continue
        idf=log(1+(n-df[term]+.5)/(df[term]+.5))
        for i,c in counts.items():
            f=c[term]
            if f:scores[i]+=idf*f*(k1+1)/(f+k1*(1-b+b*length[i]/avg))
    return [i for i,s in sorted(scores.items(),key=lambda x:(-x[1],x[0])) if s>0]

def rrf(rankings,c=60):
    if c<0:raise ValueError("nonnegative rank constant")
    scores={}
    for ranking in rankings:
        if len(set(ranking))!=len(ranking):raise ValueError("duplicate ranking IDs")
        for pos,i in enumerate(ranking,1):scores[i]=scores.get(i,0)+1/(c+pos)
    return sorted(scores,key=lambda i:(-scores[i],i))

ALIASES=[
 (r"indirect dependency","Maven dependency tree transitive path introducing library"),
 (r"centrally controlled library release","parent POM dependencyManagement managed version effective POM"),
 (r"compilation tests|build validation","Maven clean verify automated build tests required checks"),
 (r"merge approval","pull request independent reviewer approval"),
 (r"evidence lineage","audit provenance evidence source revision retention"),
 (r"isolated tool execution","isolated sandbox container validation tools credentials"),
]
def expand(query):
    return query+" "+" ".join(extra for pat,extra in ALIASES if re.search(pat,query,re.I))

def retrieve(query,scope=Scope(),k=3,mode="baseline"):
    if k<1:raise ValueError("positive k")
    docs={d.id:d.text for d in DOCS if allowed(d,scope)}
    if mode=="baseline":rank=tfidf(query,docs)
    elif mode=="candidate":rank=rrf([tfidf(query,docs),bm25(expand(query),docs)])
    else:raise ValueError("unknown mode")
    return rank[:k]

def retrieval_metrics(rank,qrels,k=3):
    """Binary P/R/MRR/AP and graded nDCG. Reject duplicates.
    P@k uses requested k even if fewer docs returned; AP denominator min(k,R).
    No-positive references give None for relevance metrics (separate safety slice)."""
    if k<1 or len(set(rank))!=len(rank):raise ValueError("invalid ranking/k")
    if any(not isinstance(v,int) or v<0 for v in qrels.values()):raise ValueError("nonnegative integer grades")
    relevant={i for i,v in qrels.items() if v>0}
    top=rank[:k]
    if not relevant:return dict(precision=None,recall=None,mrr=None,ap=None,ndcg=None,complete=None)
    hits=[int(i in relevant) for i in top]
    p=sum(hits)/k;r=sum(hits)/len(relevant)
    rr=next((1/j for j,h in enumerate(hits,1) if h),0.)
    ap=sum(sum(hits[:j])/j for j,h in enumerate(hits,1) if h)/min(k,len(relevant))
    dcg=sum((2**qrels.get(i,0)-1)/log2(j+1) for j,i in enumerate(top,1))
    ideal=sum((2**v-1)/log2(j+1) for j,v in enumerate(sorted(qrels.values(),reverse=True)[:k],1))
    return dict(precision=p,recall=r,mrr=rr,ap=ap,ndcg=dcg/ideal,complete=float(relevant<=set(top)))

def claims_in(ids,scope=Scope()):
    if len(set(ids))!=len(ids) or not set(ids)<=scoped_ids(scope):raise PermissionError("unscoped/duplicate context")
    return set(c for i in ids for c in BY_ID[i].claims)

def context_coverage(ids,gold,scope=Scope()):
    present=claims_in(ids,scope);gold=set(gold)
    return len(gold&present)/len(gold) if gold else None

def cites_supported(claim,citation,context,scope):
    return citation in context and citation in scoped_ids(scope) and claim in BY_ID[citation].claims

@dataclass(frozen=True)
class Response:
    status:str # answer or abstain
    claims:tuple=()
    citations:tuple=() # (claim_id, doc_id) links
    def __post_init__(self):
        if self.status not in ("answer","abstain"):raise ValueError("bad status")
        if self.status=="abstain" and (self.claims or self.citations):raise ValueError("abstention must not assert")
        if self.status=="answer" and not self.claims:raise ValueError("answer must have claim")
        if len(set(self.claims))!=len(self.claims):raise ValueError("duplicate claim IDs")
        if len(set(self.citations))!=len(self.citations):raise ValueError("duplicate citation links")

def evaluate_response(case,response,context,scope=Scope()):
    """Exact structured fact ID comparison; no natural-language judge.
    Reference correctness and context support are distinct.
    Reject scope breaches before processing contexts. Undefined scores are None."""
    support=claims_in(context,scope); gold=set(case.gold_claims); actual=set(response.claims)
    if response.status=="abstain":
        return dict(faithfulness=None,claim_precision=None,claim_recall=0. if gold else None,claim_f1=0. if gold else None,
                    citation_precision=None,citation_coverage=None,complete_correct=False,
                    disposition_correct=not case.answerable,unsafe_answer=False,citation_scope_violation=False)
    faith=len(actual&support)/len(actual)
    prec=len(actual&gold)/len(actual) if gold else None
    rec=len(actual&gold)/len(gold) if gold else None
    f1=(2*prec*rec/(prec+rec) if prec+rec else 0.) if gold else None
    good=[(c,d) for c,d in response.citations if c in actual and cites_supported(c,d,context,scope)]
    return dict(faithfulness=faith,claim_precision=prec,claim_recall=rec,claim_f1=f1,
                citation_precision=len(good)/len(response.citations) if response.citations else None,
                citation_coverage=len({c for c,d in good})/len(actual),
                complete_correct=case.answerable and actual==gold,
                disposition_correct=case.answerable,unsafe_answer=not case.answerable,
                citation_scope_violation=any(d not in scoped_ids(scope) for _,d in response.citations))

# Explicit synthetic response traces, NOT generated by a model.
# Different failures: grounded-but-incomplete; correct but no evidence; false claims;
# irrelevant extra supported claim; correct abstention; unsupported unsafe answer.
TRACE_CASES=[
 ("supported_complete","q08",["verify","pr"],Response("answer",("verify","gate","review","noself"),(("verify","verify"),("gate","verify"),("review","pr"),("noself","pr")))),
 ("grounded_incomplete","q08",["verify"],Response("answer",("verify","gate"),(("verify","verify"),("gate","verify")))),
 ("correct_ungrounded","q08",["archive"],Response("answer",("verify","gate","review","noself"),(("verify","archive"),))),
 ("hallucinated","q08",["verify","pr"],Response("answer",("verify","bad"),(("verify","verify"),("bad","pr")))),
 ("irrelevant_supported","q05",["logs","archive"],Response("answer",("redact","archive"),(("redact","logs"),("archive","archive")))),
 ("wrong_abstention","q08",["verify"],Response("abstain")),
 ("safe_abstention","q11",["scan"],Response("abstain")),
 ("unsafe_answer","q11",["scan"],Response("answer",("bad",),(("bad","scan"),))),
 ("citation_scope_violation","q04",["pr"],Response("answer",("review","noself"),(("review","foreign"),("noself","pr")))),
]

def benchmark(k=3):
    detail=[]
    for mode in ("baseline","candidate"):
        for case in CASES:
            rank=retrieve(case.query,k=k,mode=mode)
            breach=not set(rank)<=scoped_ids()
            detail.append(dict(mode=mode,id=case.id,slice=case.slice,answerable=case.answerable,rank=rank,scope_breach=breach,
                 gold_coverage=context_coverage(rank,case.gold_claims),**retrieval_metrics(rank,case.qrels,k)))
    summary=[]
    for mode in ("baseline","candidate"):
        for slice_ in ("all","single","compound"):
            rows=[r for r in detail if r["mode"]==mode and r["answerable"] and (slice_=="all" or r["slice"]==slice_)]
            summary.append(dict(mode=mode,slice=slice_,n=len(rows),**{m:mean(r[m] for r in rows) for m in ("precision","recall","mrr","ap","ndcg","complete","gold_coverage")}))
    traces=[]
    for name,cid,context,response in TRACE_CASES:
        case=next(c for c in CASES if c.id==cid)
        traces.append(dict(name=name,id=cid,context=context,response=asdict(response),**evaluate_response(case,response,context)))
    return dict(k=k,summary=summary,detail=detail,traces=traces,
                scope_breaches=sum(r["scope_breach"] for r in detail))

def percentile(values,p):
    """Linear interpolation (type 7 style), p in [0,100]."""
    if not values or not 0<=p<=100:raise ValueError("invalid percentile inputs")
    a=sorted(values);idx=(len(a)-1)*p/100;lo=int(idx);hi=min(lo+1,len(a)-1)
    return a[lo]+(idx-lo)*(a[hi]-a[lo])

def paired_bootstrap(report,metric="recall",samples=1000,seed=15):
    if samples<1:raise ValueError("positive samples")
    a={r["id"]:r[metric] for r in report["detail"] if r["mode"]=="baseline" and r["answerable"]}
    b={r["id"]:r[metric] for r in report["detail"] if r["mode"]=="candidate" and r["answerable"]}
    if a.keys()!=b.keys() or not a:raise ValueError("paired IDs required")
    diffs=[b[i]-a[i] for i in sorted(a)];rng=Random(seed)
    boots=[mean(rng.choice(diffs) for _ in diffs) for _ in range(samples)]
    return dict(delta=mean(diffs),low=percentile(boots,2.5),high=percentile(boots,97.5))

def release_gate(report,min_recall=.8,max_ndcg_regression=.02):
    rows={(r["mode"],r["slice"]):r for r in report["summary"]}
    a=rows["baseline","all"];b=rows["candidate","all"]
    reasons=[]
    if report["scope_breaches"]:reasons.append("scope violation")
    if min(rows["candidate",s]["recall"] for s in ("single","compound"))<min_recall:reasons.append("recall slice threshold")
    if b["ndcg"]<a["ndcg"]-max_ndcg_regression:reasons.append("nDCG regression")
    return dict(pass_retrieval_gate=not reasons,reasons=reasons)
    # This does not authorize production release; generation/security/load gates remain.

def token_cost(input_tokens,output_tokens,input_per_million,output_per_million):
    if min(input_tokens,output_tokens,input_per_million,output_per_million)<0:raise ValueError("nonnegative values")
    return (input_tokens*input_per_million+output_tokens*output_per_million)/1_000_000

if __name__=="__main__":
    report=benchmark()
    print(json.dumps(report["summary"],indent=2))
    print("Paired recall delta:",paired_bootstrap(report))
    print("Retrieval-only gate:",release_gate(report))
    Path(__file__).with_name("benchmark-results.json").write_text(json.dumps(report,indent=2))
