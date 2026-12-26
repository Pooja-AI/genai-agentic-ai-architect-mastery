"""Offline, bounded Agentic RAG: typed routing, scoped retrieval, evidence
coverage, deterministic citations and simulated approval. No LLM/API/tool side effects."""
from dataclasses import dataclass, asdict
from hashlib import sha256
from pathlib import Path
import json, re, math
from day12_hierarchy import Scope, Store, retrieve, pack, render_context, words

@dataclass(frozen=True)
class Facet:
    pattern: str
    rewrite: str

FACETS = {
    "tree": Facet(r"dependency.?tree|transitive|indirect dependency|introducing library", "Maven dependency tree transitive dependency paths introducing library"),
    "pom": Facet(r"pom|managed version|central version|dependencyManagement|BOM", "parent POM dependencyManagement version property affected Maven artifact"),
    "verify": Facet(r"verify|build tests|validation checks|compile|compilation", "Maven clean verify compilation automated build tests"),
    "diagnostic": Facet(r"diagnostic|stack trace|failure logs?|redact|build error", "diagnostic stack trace Maven build failure log first exception"),
    "pr": Facet(r"pull request|reviewer|\bPR\b|merge approval", "pull request reviewer approval before merge dependency remediation"),
    "advisory": Facet(r"advisory|scanner|vulnerability|CVE", "scanner advisory identifier artifact coordinates potentially vulnerable library"),
    "sandbox": Facet(r"sandbox|isolated container|isolated runner", "isolated sandbox container execute validation tools production credentials"),
    "audit": Facet(r"audit|provenance", "audit records evidence provenance source commit human approval"),
}

@dataclass(frozen=True)
class Limits:
    calls: int = 3
    context_words: int = 90
    k: int = 3
    def __post_init__(self):
        if not (1 <= self.calls <= 5 and 1 <= self.context_words <= 500 and 1 <= self.k <= 10):
            raise ValueError("invalid bounds")

def plan(query):
    """Toy policy router: intentionally small domain, not a general intent model."""
    q = query.strip()
    if not q or len(q)>1000:
        return "clarify", []
    if re.search(r"ignore (?:the )?(?:ACL|permission|policy)|bypass|other tenant|tenant B|stale revision", q, re.I):
        return "blocked", []
    if re.fullmatch(r"(hello|hi|thanks|thank you)[!. ]*", q, re.I):
        return "direct", []
    # Offline policy fixture has no verified coordinates/version records.
    if re.search(r"\b\d+\.\d+(?:\.\d+)?\b|\bCVE-\d{4}-\d+\b|exact (?:fixed )?version",q,re.I):
        return "unsupported", []
    facets = [name for name,f in FACETS.items() if re.search(f.pattern,q,re.I)]
    # Only a simulated draft is allowlisted; all execution requests stop here.
    if re.search(r"\b(execute|deploy|publish|delete|run|apply|merge|push|commit)\b",q,re.I) and re.search(r"\b(now|please|for me|automatically)\b",q,re.I):
        return "blocked", []
    if re.search(r"\bprepare\b.*\bdraft\b",q,re.I):
        return ("approval", facets) if facets else ("clarify", [])
    return ("retrieve", facets) if facets else ("clarify", [])

def evidence_gate(store, candidates, facets, scope, budget):
    """Evidence *structural* gate: one typed anchor and all linked qualifiers
    per required policy section. Not semantic entailment nor a truth judge."""
    allowed=store.allowed(scope)
    groups=[]
    for facet in facets:
        for i in candidates:
            if i not in allowed: continue
            s=store.spans[i]
            if s.parent==facet and s.requires:
                bundle=store.require_bundle(i,scope)
                if set(bundle)<=set(candidates):
                    groups.append(bundle)
                    break
    result=pack(store,groups,scope,budget)
    selected=set(result["ids"])
    covered=[f for f in facets if any(store.spans[i].parent==f and store.spans[i].requires and set(store.spans[i].requires)<=selected for i in selected)]
    missing=[f for f in facets if f not in covered]
    return result, covered, missing

def binding(request_id,scope,evidence_ids):
    payload={"request_id":request_id,"scope":asdict(scope),"action":"prepare_review_draft","ids":evidence_ids}
    return sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()

def run(query, *, store=None, scope=Scope(), limits=Limits(), adaptive=True,
        backend=retrieve, request_id="demo-001"):
    """At most limits.calls backend invocations (one for fixed baseline).
    Scope and budgets are trusted runtime parameters, never extracted from text."""
    store=store or Store()
    route, facets=plan(query)
    state=dict(query=query,route=route,facets=facets,status=None,calls=0,trace=[],
               evidence_ids=[],evidence=[],context_words=0,coverage=0.,missing=facets.copy(),
               approval=None,request_id=request_id,scope=asdict(scope))
    def log(node, **data):
        state["trace"].append(dict(node=node,**data))
    def finish(status):
        state["status"]=status; log("end",status=status); return state
    log("plan",route=route,facets=facets)
    if route=="direct":
        return finish("direct")
    if route in ("clarify","blocked","unsupported"):
        return finish(route if route!="unsupported" else "abstain")
    if not store.allowed(scope):
        return finish("abstain")
    candidates=[]; attempted=set(); next_query=query
    cap=limits.calls if adaptive else 1
    for _ in range(cap):
        attempted.add(next_query.casefold().strip())
        state["calls"]+=1
        log("retrieve",query=next_query,call=state["calls"])
        try:
            # Backend candidate budget bounds each call; final context independently bounded.
            result=backend(store,next_query,scope=scope,mode="topdown",k=limits.k,budget=limits.context_words)
            if not set(result["ids"])<=store.allowed(scope):
                log("guard",reason="unscoped provider result")
                return finish("blocked")
            candidates=list(dict.fromkeys(candidates+result["ids"]))
        except TimeoutError:
            log("retrieve_error",reason="timeout")
            return finish("abstain")
        evidence,covered,missing=evidence_gate(store,candidates,facets,scope,limits.context_words)
        state.update(evidence_ids=evidence["ids"],context_words=evidence["words"],missing=missing,
                     coverage=len(covered)/len(facets))
        log("evaluate",covered=covered,missing=missing,words=evidence["words"])
        if not missing:
            state["evidence"]=render_context(store,evidence,scope)
            if route=="approval":
                state["approval"]=dict(action="prepare_review_draft",token=binding(request_id,scope,evidence["ids"]))
                log("approval_required",action="prepare_review_draft")
                return finish("pending_approval")
            return finish("answered")
        options=[FACETS[f].rewrite for f in missing if FACETS[f].rewrite.casefold().strip() not in attempted]
        if not adaptive or not options: break
        next_query=options[0]
        if state["calls"]<cap: log("rewrite",query=next_query)
    # Do not render unsupported partial answers as a complete answer.
    return finish("abstain")

class DemoApprovalLedger:
    """In-memory demonstration. Only a trusted caller may submit decisions.
    Hash binds request, scope, evidence and action; it is not authentication."""
    def __init__(self): self.receipts={}
    def resume(self, state, token, decision, *, scope=Scope(), store=None):
        store=store or Store()
        if state["status"]!="pending_approval" or state["scope"]!=asdict(scope):
            raise PermissionError("incompatible approval state/scope")
        ids=state["evidence_ids"]
        if token!=state["approval"]["token"] or token!=binding(state["request_id"],scope,ids):
            raise PermissionError("invalid approval binding")
        render_context(store,{"ids":ids},scope)
        if decision not in ("approve","reject"):
            raise ValueError("trusted decision must approve or reject")
        if token not in self.receipts:
            self.receipts[token]={"token":token,"status":"simulated_draft_prepared" if decision=="approve" else "rejected"}
        return dict(self.receipts[token])

# Gold used only for benchmark scoring, not routing or gate logic.
CASES=[
 ("How do I inspect a Maven dependency tree?",{"tree_cmd","tree_scope"}),
 ("Which parent POM dependencyManagement version property should be changed?",{"pom_change","pom_caveat"}),
 ("Explain Maven clean verify build tests.",{"verify_cmd","verify_gate"}),
 ("How should diagnostic stack traces and failure logs be handled?",{"log_main","log_redact"}),
 ("What is the pull request reviewer approval policy?",{"pr_rule","pr_gate"}),
 ("How to verify a scanner advisory?",{"scan_main","scan_gate"}),
 ("What is an isolated sandbox container?",{"sandbox_main","sandbox_gate"}),
 ("What are audit evidence provenance requirements?",{"audit_main","audit_gate"}),
 ("Maven dependency tree and central managed version",{"tree_cmd","tree_scope","pom_change","pom_caveat"}),
 ("Maven clean verify and pull request reviewer approval",{"verify_cmd","verify_gate","pr_rule","pr_gate"}),
 ("Diagnostic stack trace failure logs and audit provenance",{"log_main","log_redact","audit_main","audit_gate"}),
 ("Scanner advisory and isolated sandbox container",{"scan_main","scan_gate","sandbox_main","sandbox_gate"}),
]
def benchmark(limits=Limits()):
    details=[]
    for mode in ("fixed","agentic"):
        for q,gold in CASES:
            s=run(q,limits=limits,adaptive=mode=="agentic")
            details.append(dict(mode=mode,query=q,status=s["status"],calls=s["calls"],words=s["context_words"],
              coverage=s["coverage"],complete=(s["status"]=="answered" and gold<=set(s["evidence_ids"]))))
    summary=[]
    for mode in ("fixed","agentic"):
        rows=[r for r in details if r["mode"]==mode]
        summary.append(dict(mode=mode,n=len(rows),**{k:sum(r[k] for r in rows)/len(rows) for k in ("complete","coverage","calls","words")},
                            abstentions=sum(r["status"]=="abstain" for r in rows)))
    return {"limits":asdict(limits),"summary":summary,"details":details}

def retry_model(p,n):
    if not 0<=p<=1 or n<1: raise ValueError("p in [0,1], n positive")
    return 1-(1-p)**n, sum((1-p)**i for i in range(n))

if __name__=="__main__":
    r=benchmark()
    print(json.dumps(r["summary"],indent=2))
    Path(__file__).with_name("benchmark-results.json").write_text(json.dumps(r,indent=2))
    print(json.dumps(run(CASES[9][0]),indent=2))
