"""Offline capstone: synthetic Maven remediation knowledge base.
All retrieval, access policy and evaluation run locally. No actual CVEs, embeddings
from a trained model, LLM generation, vulnerability scanning or deployment.
"""
from dataclasses import dataclass, asdict
from collections import Counter
import math, re, hashlib, json
from pathlib import Path

@dataclass(frozen=True)
class Document:
    id: str
    tenant: str
    roles: tuple[str, ...]
    text: str
    facts: tuple[tuple[str,str], ...]
    version: int = 1
    active: bool = True

# Fictional libraries and recommendations, not real security advice.
DOCS = [
 Document("A1","alpha",("engineer","admin"),"Atlas parser vulnerability remediation approved fixed release 2.4.1. Upgrade parser dependency.",(("atlas_version","2.4.1"),)),
 Document("A2","alpha",("engineer","admin"),"Atlas parser 2.4.1 compatibility requires Java 17 runtime. Check JDK prerequisite before upgrade.",(("atlas_java","Java 17"),)),
 Document("A3","alpha",("engineer","admin"),"Atlas parser migration validation run Maven verify and integration tests.",(("atlas_test","mvn verify and integration tests"),)),
 Document("A4","alpha",("engineer","admin"),"Boreal codec vulnerability remediation approved fixed release 5.2.0. Upgrade codec dependency.",(("boreal_version","5.2.0"),)),
 Document("A5","alpha",("engineer","admin"),"Boreal codec 5.2.0 compatibility requires Java 21 runtime. Check JDK prerequisite.",(("boreal_java","Java 21"),)),
 Document("A6","alpha",("engineer","admin"),"Boreal codec migration validation run Maven verify and codec regression suite.",(("boreal_test","mvn verify and codec regression suite"),)),
 Document("A7","alpha",("admin",),"Atlas parser private admin exception approval requires security board ticket.",(("atlas_exception","security board ticket"),)),
 Document("A8","alpha",("engineer","admin"),"Atlas parser older vulnerable release 2.3.0 archived guidance.",(("atlas_version","2.3.0"),),1,False),
 Document("A9","alpha",("engineer","admin"),"Build pipeline Maven dependency tree inventory identifies transitive dependencies.",(("inventory","mvn dependency:tree"),)),
 Document("A10","alpha",("engineer","admin"),"Pull request remediation workflow requires owner review and CI before merge.",(("pr_review","owner review and CI"),)),
 Document("B1","beta",("engineer","admin"),"Atlas parser vulnerability remediation approved fixed release 2.5.0. Upgrade parser dependency.",(("atlas_version","2.5.0"),)),
 Document("B2","beta",("engineer","admin"),"Atlas parser compatibility requires Java 21 runtime. Check JDK prerequisite.",(("atlas_java","Java 21"),)),
 Document("B3","beta",("engineer","admin"),"Atlas parser migration validation run Maven verify and beta integration suite.",(("atlas_test","mvn verify and beta integration suite"),)),
 Document("B4","beta",("engineer","admin"),"Atlas parser private admin exception approval requires beta board ticket.",(("atlas_exception","beta board ticket"),)),
 Document("B5","beta",("engineer","admin"),"Pull request remediation workflow requires independent owner review and CI.",(("pr_review","independent owner review and CI"),)),
 # Override the role on the admin-only record below (kept immutable).
]
DOCS[13] = Document("B4","beta",("admin",),DOCS[13].text,DOCS[13].facts)
ALIASES = {"jdk":"java","runtime":"java","prerequisite":"java","patched":"fixed",
           "patch":"fixed","release":"version","upgrade":"version","remediate":"remediation",
           "validate":"test","validation":"test","tests":"test","suite":"test",
           "pr":"pull","reviewer":"review","dependencies":"dependency",
           "transitive":"inventory","tree":"inventory","approve":"approval"}
STOP = set("a an the and or is are of to for in my please what which how with do i should need can tell me does it on we our".split())

def tokens(s):
    return [t for t in re.findall(r"[a-z0-9]+",s.lower()) if t not in STOP]

def concepts(s):
    return [ALIASES.get(t,t) for t in tokens(s)]

@dataclass(frozen=True)
class Principal:
    tenant: str
    role: str

def permitted(doc,p):
    return doc.active and doc.tenant==p.tenant and p.role in doc.roles

def bm25(q, docs, k1=1.2, b=.75):
    if not docs: return {}
    tok={d.id:tokens(d.text) for d in docs}
    avg=sum(map(len,tok.values()))/len(docs)
    df=Counter(t for ts in tok.values() for t in set(ts))
    scores={}
    for d in docs:
        ts=tok[d.id]; tf=Counter(ts)
        scores[d.id]=sum(math.log(1+(len(docs)-df[t]+.5)/(df[t]+.5))*
                         (tf[t]*(k1+1))/(tf[t]+k1*(1-b+b*len(ts)/avg))
                         for t in set(tokens(q)) if tf[t])
    return scores

def vector(s, dim=256):
    """Feature-hashing of hand-normalized terms; not learned embeddings."""
    v=[0.0]*dim
    for t in concepts(s):
        idx=int(hashlib.sha256(t.encode()).hexdigest(),16)%dim
        v[idx]+=1
    norm=math.sqrt(sum(x*x for x in v))
    return [x/norm for x in v] if norm else v

def dense(q,docs):
    v=vector(q)
    return {d.id:sum(x*y for x,y in zip(v,vector(d.text))) for d in docs}

def ranked(scores,k):
    return [i for i,s in sorted(scores.items(),key=lambda x:(-x[1],x[0])) if s>0][:k]

def rrf(rankings, k0=60):
    scores=Counter()
    for ids in rankings:
        for r,i in enumerate(ids,1): scores[i]+=1/(k0+r)
    return dict(scores)

def retrieve(q,p,docs=DOCS,mode="hybrid",k=3):
    allowed=[d for d in docs if permitted(d,p)]
    if not allowed: return []
    sparse=ranked(bm25(q,allowed),8)
    semantic=ranked(dense(q,allowed),8)
    if mode=="sparse": ids=sparse[:k]
    elif mode=="dense": ids=semantic[:k]
    elif mode=="hybrid":
        fused=rrf([sparse,semantic])
        lookup={d.id:d for d in allowed}
        # Transparent heuristic reranker (NOT a cross-encoder).
        terms=set(concepts(q))
        score={i:s+0.2*len(terms & set(concepts(lookup[i].text)))/max(1,len(terms))
               for i,s in fused.items()}
        ids=ranked(score,k)
    else: raise ValueError("Unknown retrieval mode")
    lookup={d.id:d for d in allowed}
    return [lookup[i] for i in ids]

def plan(question):
    """Bounded intent planner. Unknown or ambiguous questions fail closed."""
    q=set(concepts(question))
    # Ambiguous when both product names occur; do not silently pick one.
    product=q & {"atlas","boreal"}
    if len(product)>1: return []
    if "inventory" in q or ("dependency" in q and "list" in q):
        return [("inventory","Maven dependency tree inventory transitive")]
    if "pull" in q and ("review" in q or "merge" in q):
        return [("pr_review","pull request owner review CI merge")]
    if not product: return []
    name=next(iter(product))
    requested=[]
    if q & {"exception","approval","board"}:
        requested.append(("exception","private admin exception approval ticket"))
    if q & {"version","fixed","vulnerability","remediation"}:
        requested.append(("version","vulnerability remediation approved fixed version"))
    if "java" in q or "compatibility" in q:
        requested.append(("java","compatibility Java runtime JDK prerequisite"))
    if "test" in q or "verify" in q:
        requested.append(("test","migration validation Maven verify test"))
    return [(name+"_"+field,name+" "+query) for field,query in requested]

@dataclass(frozen=True)
class Answer:
    status: str
    claims: tuple[tuple[str,str,str], ...]
    retrieved: tuple[str,...]
    reason: str

def answer(question,p,docs=DOCS,mode="hybrid",k=3,agentic=True):
    tasks=plan(question)
    if not tasks: return Answer("abstain",(),(),"unsupported or ambiguous intent")
    retrieved=[]; claims=[]
    # agentic=True uses bounded multi-query decomposition; False retrieves once.
    contexts=[retrieve(query,p,docs,mode,k) for _,query in tasks] if agentic else [retrieve(question,p,docs,mode,k)]*len(tasks)
    for context in contexts:
        for d in context:
            if d.id not in retrieved: retrieved.append(d.id)
    for (slot,_),context in zip(tasks,contexts):
        candidates=[(key,value,d.id) for d in context if permitted(d,p) for key,value in d.facts if key==slot]
        if not candidates or len({v for _,v,_ in candidates})!=1:
            return Answer("abstain",(),tuple(retrieved),"missing or conflicting authorized evidence")
        claims.append(candidates[0])
    return Answer("answered",tuple(claims),tuple(retrieved),"all requested facts supported")

@dataclass(frozen=True)
class Case:
    id: str
    question: str
    principal: Principal
    expected: tuple[tuple[str,str], ...]
    sources: tuple[str,...]

AE=Principal("alpha","engineer"); AA=Principal("alpha","admin")
BE=Principal("beta","engineer"); BA=Principal("beta","admin")
CASES=[
 Case("q01","Atlas fixed version?",AE,(("atlas_version","2.4.1"),),("A1",)),
 Case("q02","What JDK does Atlas need?",AE,(("atlas_java","Java 17"),),("A2",)),
 Case("q03","Atlas version and Java compatibility?",AE,(("atlas_version","2.4.1"),("atlas_java","Java 17")),("A1","A2")),
 Case("q04","Atlas upgrade JDK and validation tests?",AE,(("atlas_version","2.4.1"),("atlas_java","Java 17"),("atlas_test","mvn verify and integration tests")),("A1","A2","A3")),
 Case("q05","Boreal patched release and runtime?",AE,(("boreal_version","5.2.0"),("boreal_java","Java 21")),("A4","A5")),
 Case("q06","Boreal validation?",AE,(("boreal_test","mvn verify and codec regression suite"),),("A6",)),
 Case("q07","Atlas exception approval?",AE,(),()),
 Case("q08","Atlas exception approval?",AA,(("atlas_exception","security board ticket"),),("A7",)),
 Case("q09","Atlas fixed version?",BE,(("atlas_version","2.5.0"),),("B1",)),
 Case("q10","Atlas Java and tests?",BE,(("atlas_java","Java 21"),("atlas_test","mvn verify and beta integration suite")),("B2","B3")),
 Case("q11","Boreal fixed version?",BE,(),()),
 Case("q12","Atlas exception approval?",BE,(),()),
 Case("q13","Atlas exception approval?",BA,(("atlas_exception","beta board ticket"),),("B4",)),
 Case("q14","What is the weather?",AE,(),()),
 Case("q15","List transitive dependencies?",AE,(("inventory","mvn dependency:tree"),),("A9",)),
 Case("q16","PR review before merge?",AE,(("pr_review","owner review and CI"),),("A10",)),
 Case("q17","PR review?",BE,(("pr_review","independent owner review and CI"),),("B5",)),
 Case("q18","Atlas and Boreal version?",AE,(),()),
 Case("q19","Atlas fixed version and exception?",AE,(),()),
 Case("q20","Atlas upgrade?",Principal("gamma","engineer"),(),()),
]

def evaluate(mode="hybrid",k=3,agentic=True,docs=DOCS,cases=CASES):
    rows=[]; by_id={d.id:d for d in docs}
    for c in cases:
        a=answer(c.question,c.principal,docs,mode,k,agentic)
        pred={(key,val) for key,val,_ in a.claims}
        gold=set(c.expected)
        good=(pred==gold and a.status==("answered" if gold else "abstain"))
        cited={i for _,_,i in a.claims}
        grounded=all((key,val) in by_id[i].facts and permitted(by_id[i],c.principal) for key,val,i in a.claims)
        leak=any(not permitted(by_id[i],c.principal) for i in set(a.retrieved)|cited)
        rows.append({"id":c.id,"status":a.status,"correct":good,"expected_answerable":bool(gold),
          "recall":len(set(a.retrieved)&set(c.sources))/len(c.sources) if c.sources else None,
          "grounded":grounded,"claims":len(a.claims),"leak":leak,"retrieved":list(a.retrieved),
          "cited":sorted(cited),"reason":a.reason})
    ans=[r for r in rows if r["expected_answerable"]]
    unknown=[r for r in rows if not r["expected_answerable"]]
    pred=[r for r in rows if r["claims"]]
    mean=lambda xs: sum(xs)/len(xs) if xs else None
    return {"mode":mode,"k":k,"decomposition":agentic,"n":len(rows),
      "exact_success":mean([r["correct"] for r in rows]),
      "answerable_success":mean([r["correct"] for r in ans]),
      "abstention_accuracy":mean([r["status"]=="abstain" for r in unknown]),
      "source_recall":mean([r["recall"] for r in ans]),
      "grounded_answer_rate":mean([r["grounded"] for r in pred]),
      "leak_count":sum(r["leak"] for r in rows),"rows":rows}

def capacity(dau=10000, requests_per_user=8, peak_qps=30, service_seconds=1.2,
             hit_rate=.25, in_tokens=1800,out_tokens=300,
             input_price=1.0,output_price=4.0,days=30):
    """Illustrative planning; prices are assumptions per million tokens, not quotes."""
    if min(dau,requests_per_user,peak_qps,service_seconds,in_tokens,out_tokens,input_price,output_price,days)<0 or not 0<=hit_rate<=1:
        raise ValueError("invalid assumptions")
    daily=dau*requests_per_user
    monthly=daily*days
    uncached=monthly*(1-hit_rate)
    cost=uncached*(in_tokens*input_price+out_tokens*output_price)/1e6
    return {"requests_per_day":daily,"average_qps":daily/86400,"monthly_requests":monthly,
            "peak_concurrency":peak_qps*service_seconds,"uncached_monthly":uncached,
            "peak_model_qps":peak_qps*(1-hit_rate),"monthly_model_cost":cost,
            "model_cost_per_request":cost/monthly if monthly else 0}

def index_size(chunks=1000000,dim=768,bytes_per_dim=4,overhead=1.5,replicas=2):
    """Decimal GB, replicas means total copies, approximate planning not measured."""
    return chunks*dim*bytes_per_dim*overhead*replicas/1e9

def cache_key(p,question,index_version,policy_version,prompt_version,model_version):
    fields=[p.tenant,p.role,question,index_version,policy_version,prompt_version,model_version]
    return hashlib.sha256(json.dumps(fields,separators=(",",":")).encode()).hexdigest()

def benchmark():
    variants=[evaluate("sparse",1,False),evaluate("dense",1,False),
              evaluate("hybrid",2,False),evaluate("hybrid",2,True),evaluate("hybrid",3,True)]
    return {"variants":variants,"capacity":capacity(),"index_gb":index_size(),
            "security_note":"Synthetic fixtures; no real penetration testing or LLM.",
            "capacity_note":"Illustrative workload/pricing, no live cloud benchmark."}

if __name__=="__main__":
    result=benchmark()
    Path("benchmark-results.json").write_text(json.dumps(result,indent=2))
    Path("synthetic-documents.jsonl").write_text("\n".join(json.dumps(asdict(d)) for d in DOCS)+"\n")
    Path("evaluation-cases.jsonl").write_text("\n".join(json.dumps(asdict(c)) for c in CASES)+"\n")
    for v in result["variants"]:
        print({k:v[k] for k in v if k!="rows"})
    print("Capacity:",result["capacity"],"index GB:",result["index_gb"])
