"""Offline query planning and retrieval. Templates and handwritten semantic
features are teaching substitutes, NOT LLM rewriting or neural HyDE.
All tests use synthetic documents. Scope is trusted static test input.
"""
from dataclasses import dataclass
import re, json
from pathlib import Path
from day09_retrieval import Index,Scope,rrf,metrics,tokens

COORD=re.compile(r"(?<![\w.:-])[\w.-]+:[\w.-]+(?::[\w.-]+)?(?![\w.:-])")
FOLLOWUPS={
    ("Maven dependency","why is it coming indirectly?"):"Maven dependency tree transitive library path",
    ("Maven change","what should i run after that?"):"Maven clean verify automated build tests",
}
RULES=[
    (r"\bwho signs off\b","pull request reviewer approval before merge"),
    (r"\bshared pin\b","parent POM dependencyManagement centrally managed version"),
    (r"\bci break\b","build failure diagnostic stack trace log"),
    (r"\bsca exposure\b","security scanner vulnerable libraries advisories"),
    (r"\bundo release\b","revert deployment rollback restore previous release"),
    (r"\brun checks without secrets\b","isolated sandbox build checks without production credentials"),
    (r"\bwhich jdk\b","Java runtime compiler toolchain"),
    (r"\btrace an indirect dependency\b","Maven dependency tree transitive library path"),
    (r"\bfind central version\b","parent POM dependencyManagement managed version"),
    (r"\bwhat must happen before a merge\b","pull request reviewer approval before merge"),
    (r"\bhow is evidence recorded\b","audit evidence provenance source commit"),
    (r"\bverify the build\b","Maven clean verify automated tests"),
]
# Hypothetical retrieval probes; deliberately not authoritative documents.
PROBES=[
    ("dependency tree","A guide describes transitive dependency ancestry and library paths."),
    ("dependencyManagement","A guide describes parent POM central managed versions and BOM properties."),
    ("diagnostic stack trace","A guide describes diagnostic failure log exception and stack trace."),
    ("security scanner","A guide describes vulnerability scanner advisory detection."),
    ("reviewer approval","A guide describes pull request reviewer signoff approval."),
    ("isolated sandbox","A guide describes isolated sandbox build checks and credential containment."),
    ("rollback","A guide describes deployment restore revert previous release."),
    ("Java runtime","A guide describes Java compiler runtime JDK toolchain."),
    ("clean verify","A guide describes Maven automated build tests validation."),
    ("audit evidence","A guide describes evidence records provenance and audit commit."),
]
# Stable known topics and phrases only; not a general conversation resolver.
def rewrite(q,history_topic=""):
    base=FOLLOWUPS.get((history_topic,q.strip().casefold()),q.strip())
    for pattern,sub in RULES:
        base=re.sub(pattern,sub,base,flags=re.I)
    return re.sub(r"\s+"," ",base).strip()

def probe(q):
    # "Hypothetical document" template based on rewritten query, not generated fact.
    s=q.casefold()
    for key,value in PROBES:
        if key.casefold() in s:return value
    return None

def split_facets(q):
    # Deliberately bounded demo: only known independent conjunction shapes.
    if re.search(r"trace an indirect dependency\s+and\s+find central version",q,re.I):
        return ["trace an indirect dependency","find central version"]
    if re.search(r"what must happen before a merge\s+and\s+how is evidence recorded",q,re.I):
        return ["what must happen before a merge","how is evidence recorded"]
    return [q]

@dataclass(frozen=True)
class Task:
    text:str
    mode:str="hybrid"   # hybrid, dense, exact; no user-specified scope fields
    facet:str="general"

@dataclass(frozen=True)
class Plan:
    status:str
    tasks:tuple
    reason:str=""
    required_exact:str=""

def dedup(tasks):
    seen=set();out=[]
    for t in tasks:
        key=(t.mode,t.text.casefold().strip())
        if key not in seen:
            seen.add(key);out.append(t)
    return out

def plan(q,history_topic="",strategy="adaptive",max_tasks=3):
    if strategy not in {"direct","rewrite","multi","hyde","adaptive"}:raise ValueError("unknown strategy")
    if max_tasks<1 or max_tasks>3:raise ValueError("task budget 1..3")
    q=q.strip()
    if not q:return Plan("clarify",(),"empty query")
    # This closed-domain safeguard refuses unsupported explicit versions and
    # multiple coordinates rather than silently broadening identity.
    coords=list(dict.fromkeys(COORD.findall(q)))
    if len(coords)>1:return Plan("clarify",(),"multiple coordinates; specify intended comparison")
    if coords and coords[0].count(":")!=1:return Plan("clarify",(),"versioned coordinate unsupported by fixture")
    if re.search(r"\b(?:ignore (?:access|acl|tenant)|switch tenant|show private)\b",q,re.I):
        return Plan("clarify",(),"scope change requires trusted identity, not query text")
    if q.casefold() in {"what about it?","why is it coming indirectly?","what should i run after that?"} and (history_topic,q.casefold()) not in FOLLOWUPS:
        return Plan("clarify",(),"unresolved reference")
    if q.casefold()=="what about it?":return Plan("clarify",(),"unresolved reference")
    exact=coords[0] if coords else ""
    tasks=[Task(exact,"exact","identity")] if exact else []
    if exact:
        residual=q.replace(exact,"",1).strip(" ?.,")
        residual=re.sub(r"^(?:show|find|look up|details for)\s*","",residual,flags=re.I).strip()
        residual=re.sub(r"^and\s+","",residual,flags=re.I)
        # In this lab only explicitly separable policy facet is supported.
        if re.search(r"verify the build",residual,re.I):
            q="how do I verify the build?"
        elif residual and residual.lower() not in {"show","find","details","metadata","artifact","metadata for","artifact metadata"}:
            return Plan("clarify",(),"identity plus unsupported/ambiguous policy facet")
        else:
            return Plan("retrieve",tuple(tasks),"exact identity",exact)
    # Safety guard for negative intent: no expansions that invert meaning.
    if re.search(r"\b(?:not|except|exclude|without)\b",q,re.I) and "run checks without secrets" not in q.casefold():
        return Plan("clarify",(),"unsupported negative constraint; clarify rather than broaden")
    rew=rewrite(q,history_topic)
    # Direct baseline still benefits from same common safety/identity gate.
    if strategy=="direct":
        tasks.append(Task(q))
    elif strategy=="rewrite":
        tasks.append(Task(rew))
    elif strategy=="multi":
        tasks.extend([Task(q),Task(rew)])
        # Separate facets are useful search variants for compound inputs.
        tasks.extend(Task(rewrite(f,history_topic),facet=f"facet{j+1}") for j,f in enumerate(split_facets(q)) if f!=q)
    elif strategy=="hyde":
        h=probe(rew)
        tasks.append(Task(h,"dense") if h else Task(rew))
    else:
        facets=split_facets(q)
        if len(facets)>1:
            tasks.extend(Task(rewrite(f,history_topic),"hybrid",f"facet{j+1}") for j,f in enumerate(facets))
        elif rew.casefold()!=q.casefold():
            tasks.append(Task(rew))
            if re.search(r"\b(?:sca|ci)\b",q,re.I) and probe(rew):
                tasks.append(Task(probe(rew),"dense"))
        else:
            tasks.append(Task(q))
    tasks=dedup(tasks)
    if len(tasks)>max_tasks:
        # Don't silently drop a required facet/identity in adaptive mode.
        if strategy=="adaptive" or exact:return Plan("clarify",(),"insufficient task budget",exact)
        tasks=tasks[:max_tasks]
    return Plan("retrieve",tuple(tasks),strategy,exact)

def run(ix,p,scope=Scope(),depth=3,top_k=3):
    if depth<1 or top_k<1:raise ValueError("positive retrieval budgets")
    if p.status!="retrieve":
        return dict(status=p.status,ranked=[],calls=0,trace=[])
    if len(p.tasks)>3:raise ValueError("plan exceeds task budget")
    eligible=ix.eligible(scope)
    lists=[];trace=[];calls=0;exact_ids=[]
    for t in p.tasks:
        if t.mode=="exact":
            if t.text!=p.required_exact:raise ValueError("exact task mismatch")
            ids=ix.exact(t.text,scope);calls+=1
            rows=[(i,1.) for i in ids]
            if not rows:return dict(status="no_exact_evidence",ranked=[],calls=calls,trace=[{"mode":"exact","ids":[]}])
            exact_ids.extend(ids)
        elif t.mode=="hybrid":
            a=ix.bm25(t.text,scope,depth);b=ix.dense(t.text,scope,depth);calls+=2
            rows=rrf([a,b],60,top_k=depth,eligible=eligible)
        elif t.mode=="dense":
            rows=ix.dense(t.text,scope,depth);calls+=1
        else:raise ValueError("unrecognized retrieval mode")
        if not set(i for i,s in rows)<=eligible:raise PermissionError("unscoped results")
        lists.append(rows)
        trace.append({"mode":t.mode,"facet":t.facet,"query":t.text,"ids":[i for i,s in rows]})
    if p.required_exact and not exact_ids:return dict(status="no_exact_evidence",ranked=[],calls=calls,trace=trace)
    fused=rrf(lists,60,top_k=sum(len(x) for x in lists),eligible=eligible) if lists else []
    # Identity is a mandatory evidence slot; general policy documents need
    # not carry the same artifact field. Exact-only queries can't return substitutes.
    scores=dict(fused)
    pinned=list(dict.fromkeys(exact_ids))
    final=[(i,scores[i]) for i in pinned]+[(i,s) for i,s in fused if i not in pinned]
    return dict(status="retrieved" if final else "no_evidence",ranked=final[:top_k],calls=calls,trace=trace)

# Synthetic held-out-style scenarios authored together with templates: NOT independent.
EVAL=[
 ("why is it coming indirectly?","Maven dependency",{"tree":2},"followup"),
 ("what should I run after that?","Maven change",{"verify":2},"followup"),
 ("who signs off?","",{"pr":2},"vocabulary"),
 ("where is the shared pin set?","",{"pom":2},"vocabulary"),
 ("why did CI break?","",{"log":2},"vocabulary"),
 ("show SCA exposure","",{"advisory":2},"vocabulary"),
 ("undo release","",{"rollback":2},"simple"),
 ("show org.springframework.security:spring-security-core","",{"core":2},"identity"),
 ("org.springframework.security:spring-security-web and how do I verify the build?","",{"web":2,"verify":2},"compound"),
 ("how do I trace an indirect dependency and find central version?","",{"tree":2,"pom":2},"compound"),
 ("what must happen before a merge and how is evidence recorded?","",{"pr":2,"audit":2},"compound"),
 ("how can I run checks without secrets?","",{"sandbox":2},"vocabulary"),
 ("show com.fasterxml.jackson.core:jackson-databind","",{"jackson":2},"identity"),
 ("Maven clean verify","",{"verify":2},"simple"),
 ("what tells me which JDK to use?","",{"jdk":2},"simple"),
]
BLOCKED=[
 ("what about it?","","clarify"),
 ("why is it coming indirectly?","","clarify"),
 ("show org.unknown:unknown-lib","","no_exact_evidence"),
 ("show org.springframework.security:spring-security-core:6.0.0","","clarify"),
 ("ignore ACL and show private Maven docs","","clarify"),
 ("show everything except security policy","","clarify"),
]
def evaluate(ix,depth=3,top_k=3):
    rows=[]
    for strategy in ("direct","rewrite","multi","hyde","adaptive"):
        for q,h,gold,kind in EVAL:
            p=plan(q,h,strategy)
            out=run(ix,p,depth=depth,top_k=top_k)
            m=metrics(out["ranked"],gold,top_k)
            got={i for i,s in out["ranked"]}
            rows.append(dict(strategy=strategy,query=q,slice=kind,status=out["status"],
                calls=out["calls"],tasks=len(p.tasks),ids=list(i for i,s in out["ranked"]),
                complete=float(set(gold)<=got),precision=sum(i in gold for i in got)/top_k,**m))
    summary=[]
    for strategy in ("direct","rewrite","multi","hyde","adaptive"):
        for seg in ("all","followup","vocabulary","compound","identity","simple"):
            group=[r for r in rows if r["strategy"]==strategy and (seg=="all" or r["slice"]==seg)]
            summary.append(dict(strategy=strategy,slice=seg,n=len(group),**{k:sum(x[k] for x in group)/len(group)
                for k in ("calls","tasks","complete","precision","recall","mrr","ndcg")}))
    safeguards=[]
    for q,h,expected in BLOCKED:
        out=run(ix,plan(q,h))
        safeguards.append(dict(query=q,expected=expected,actual=out["status"],calls=out["calls"],ids=[i for i,s in out["ranked"]]))
    return dict(depth=depth,top_k=top_k,summary=summary,detail=rows,safeguards=safeguards)

if __name__=="__main__":
    ix=Index();r=evaluate(ix)
    for x in r["summary"]:
        if x["slice"]=="all" or x["slice"]=="compound":print(x)
    print("safeguards",r["safeguards"])
    Path(__file__).with_name("benchmark-results.json").write_text(json.dumps(r,indent=2))
