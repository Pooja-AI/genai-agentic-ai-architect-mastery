"""Offline hierarchical RAG: root/section/leaf index, BM25, authorized
small-to-large retrieval, extractive qualifier-preserving compression.
Synthetic source records. Word counts are budget proxies, not LLM tokens.
"""
from dataclasses import dataclass
from collections import Counter,defaultdict
import math,re,json
from pathlib import Path

def terms(text):return re.findall(r"(?u)\w+",text.casefold())
def words(text):return len(text.split())
@dataclass(frozen=True)
class Scope:
    tenant:str="A"
    repo:str="platform"
    revision:str="r1"
    roles:tuple=("engineering",)
@dataclass(frozen=True)
class Root:
    id:str
    title:str
    tenant:str="A"
    repo:str="platform"
    revision:str="r1"
    role:str="engineering"
@dataclass(frozen=True)
class Parent:
    id:str
    root:str
    title:str
    role:str="engineering"
@dataclass(frozen=True)
class Span:
    id:str
    parent:str
    order:int
    text:str
    start:int
    end:int
    role:str="engineering"
    requires:tuple=()

ROOTS=[
 Root("dependencies","Maven dependency governance"),
 Root("build","Build validation and troubleshooting"),
 Root("security","Security and release workflow"),
 Root("operations","Secure execution and audit"),
 Root("foreign","Other tenant dependency governance",tenant="B"),
 Root("stale","Old dependency governance",revision="r0"),
]
# Each tuple: root, section, title, list of (id,text,role,required linked spans)
# Linked qualifiers are authored metadata; no use of gold labels during retrieval.
SECTIONS=[
 ("dependencies","tree","Dependency discovery",[
  ("tree_cmd","Run mvn dependency:tree to inspect Maven transitive dependency paths and locate the introducing library.","engineering",("tree_scope",)),
  ("tree_scope","Use the approved repository revision and selected module. A report from another branch is not valid evidence.","engineering",()),
  ("tree_extra","Keep the complete output with artifact coordinates and packaging in the review record for reproducibility.","engineering",()),
  ("tree_private","Privileged exception notes are visible only to the security review group.","security",()),
 ]),
 ("dependencies","pom","Managed dependency versions",[
  ("pom_change","Change the parent POM dependencyManagement version property for the affected Maven artifact.","engineering",("pom_caveat",)),
  ("pom_caveat","A consumer module may override the managed value. Inspect the effective model before proposing any patch.","engineering",()),
  ("pom_extra","Coordinate changes with maintainers and document the rationale in the approved change ticket.","engineering",()),
  ("pom_bom","Imported BOM entries may also determine the selected library release in the resolved model.","engineering",()),
 ]),
 ("build","verify","Build validation",[
  ("verify_cmd","Run Maven clean verify to execute the compilation and automated build tests before publishing.","engineering",("verify_gate",)),
  ("verify_gate","Do not merge if any required check failed or was skipped. Obtain the required evidence and review.","engineering",()),
  ("verify_extra","Archive reports and record the exact Java runtime and source commit used for the execution.","engineering",()),
  ("verify_env","The isolated test runner has its own temporary workspace and must not share production credentials.","engineering",()),
 ]),
 ("build","diagnostic","Diagnostics",[
  ("log_main","Inspect the diagnostic stack trace and Maven build failure log to identify the first relevant exception.","engineering",("log_redact",)),
  ("log_redact","Redact secrets and personal data before sharing logs; access to raw traces is limited to authorized reviewers.","engineering",()),
  ("log_extra","Capture a reproducible scenario including command and environment, and link the approved source revision.","engineering",()),
  ("log_other","Escalate unresolved errors to the owning team with an approved redacted summary.","engineering",()),
 ]),
 ("security","pr","Review approval",[
  ("pr_rule","A pull request must receive reviewer approval before merge of a proposed dependency remediation.","engineering",("pr_gate",)),
  ("pr_gate","Reviewers must be independent; no self approval. Required policy checks must pass before final acceptance.","engineering",()),
  ("pr_extra","Attach test evidence and the rationale to the proposed change record for audit.","engineering",()),
  ("pr_private","Security-only policy exception details are never included in engineering context.","security",()),
 ]),
 ("security","advisory","Advisory validation",[
  ("scan_main","Use the scanner advisory identifier and artifact coordinates to identify a potentially vulnerable library.","engineering",("scan_gate",)),
  ("scan_gate","Confirm affected and fixed versions against the authoritative current advisory; do not infer them from similar names.","engineering",()),
  ("scan_extra","Record source, timestamp and confidence of the verified remediation recommendation.","engineering",()),
  ("scan_other","False positive reports require documented triage and platform owner review.","engineering",()),
 ]),
 ("operations","sandbox","Sandbox execution",[
  ("sandbox_main","Use an isolated sandbox container to execute validation tools without production credentials.","engineering",("sandbox_gate",)),
  ("sandbox_gate","Only approved commands and scoped read access are permitted; changes require explicit authorization.","engineering",()),
  ("sandbox_extra","The temporary workspace is cleaned after completion and bounded resource quotas apply.","engineering",()),
  ("sandbox_other","Track job status and timeout outcomes in the workflow trace.","engineering",()),
 ]),
 ("operations","audit","Provenance and audit",[
  ("audit_main","Audit records evidence provenance, source commit, retrieved chunk IDs and human approval.","engineering",("audit_gate",)),
  ("audit_gate","Restrict audit access and apply retention policy. Redact credentials and personal information.","engineering",()),
  ("audit_extra","Trace the operation identifier across planning, retrieval, ranking, validation and final review.","engineering",()),
  ("audit_other","Use approved audit storage and record outcomes without unnecessary sensitive text.","engineering",()),
 ]),
 ("foreign","foreign_tree","Foreign dependency section",[
  ("foreign_secret","Run mvn dependency:tree Maven transitive dependency paths private tenant data.","engineering",()),
 ]),
 ("stale","stale_verify","Stale build validation",[
  ("stale_cmd","Run Maven clean verify old build validation policy from an obsolete revision.","engineering",()),
 ]),
 ("security","mixed","Mixed-access policy",[
  ("mixed_anchor","Emergency override policy references a confidential required qualifier.","engineering",("mixed_secret",)),
  ("mixed_secret","Restricted approval condition for emergency override.","security",()),
  ("mixed_public","General escalation contact process for policy questions.","engineering",()),
 ]),
]

def fixture():
    parents=[];spans=[];raw={}
    for root,pid,title,entries in SECTIONS:
        parents.append(Parent(pid,root,title))
        offset=0;parts=[]
        for j,(sid,txt,role,required) in enumerate(entries):
            spans.append(Span(sid,pid,j,txt,offset,offset+len(txt),role,required))
            parts.append(txt);offset+=len(txt)+2
        raw[pid]="\n\n".join(parts)
    return ROOTS,parents,spans,raw

class Store:
    def __init__(self,roots=None,parents=None,spans=None,raw=None):
        if roots is None:roots,parents,spans,raw=fixture()
        self.roots={r.id:r for r in roots};self.parents={p.id:p for p in parents};self.spans={s.id:s for s in spans};self.raw=raw
        if len(self.roots)!=len(roots) or len(self.parents)!=len(parents) or len(self.spans)!=len(spans):raise ValueError("duplicate IDs")
        self.children=defaultdict(list);self.sections=defaultdict(list)
        for p in parents:
            if p.root not in self.roots or p.id not in raw:raise ValueError("parent linkage invalid")
            self.sections[p.root].append(p.id)
        for s in spans:
            if s.parent not in self.parents or raw[s.parent][s.start:s.end]!=s.text:raise ValueError("invalid source offset")
            if s.start<0 or s.end<s.start:raise ValueError("invalid span offset")
            self.children[s.parent].append(s.id)
            for r in s.requires:
                if r not in self.spans or self.spans[r].parent!=s.parent:raise ValueError("qualifier link invalid")
        for p,ids in self.children.items():
            ids.sort(key=lambda i:self.spans[i].order)
            if len({self.spans[i].order for i in ids})!=len(ids):raise ValueError("duplicate order")
            if any(self.spans[a].end>self.spans[b].start for a,b in zip(ids,ids[1:])):raise ValueError("overlapping offsets")
        # Detect dependency cycles by DFS, using all IDs before any retrieval.
        visiting=set();done=set()
        def walk(i):
            if i in visiting:raise ValueError("qualifier cycle")
            if i in done:return
            visiting.add(i)
            for j in self.spans[i].requires:walk(j)
            visiting.remove(i);done.add(i)
        for i in self.spans:walk(i)
    def root_ok(self,r,scope):return r.tenant==scope.tenant and r.repo==scope.repo and r.revision==scope.revision and r.role in scope.roles
    def allowed(self,scope):
        out={i for i,s in self.spans.items() if s.role in scope.roles and self.parents[s.parent].role in scope.roles and self.root_ok(self.roots[self.parents[s.parent].root],scope)}
        # A visible anchor with an inaccessible mandatory qualifier is unusable.
        while True:
            keep={i for i in out if set(self.spans[i].requires)<=out}
            if keep==out:return keep
            out=keep
    def parent_ids(self,pid,scope):
        eligible=self.allowed(scope)
        return [i for i in self.children[pid] if i in eligible]
    def require_bundle(self,i,scope):
        allowed=self.allowed(scope)
        if i not in allowed:raise PermissionError("inaccessible span")
        out=set()
        def visit(j):
            if j in out:return
            if j not in allowed:raise PermissionError("inaccessible qualifier")
            out.add(j)
            for r in self.spans[j].requires:visit(r)
        visit(i)
        return sorted(out,key=lambda j:self.spans[j].order)
    def citation(self,i,scope):
        if i not in self.allowed(scope):raise PermissionError("inaccessible citation")
        s=self.spans[i];p=self.parents[s.parent];r=self.roots[p.root]
        return dict(span_id=i,parent=p.id,root=r.id,repo=r.repo,revision=r.revision,source=f"repo://{r.tenant}/{r.repo}/{r.revision}/{r.id}/{p.id}",start=s.start,end=s.end)
    def documents(self,scope,level="leaf",root_filter=None):
        allowed=self.allowed(scope)
        if level=="leaf":
            return {i:self.spans[i].text for i in sorted(allowed) if root_filter is None or self.parents[self.spans[i].parent].root==root_filter}
        if level=="parent":
            return {p:" ".join(self.spans[i].text for i in self.children[p] if i in allowed) for p in sorted(self.parents) if (root_filter is None or self.parents[p].root==root_filter) and any(i in allowed for i in self.children[p])}
        if level=="root":
            return {r:" ".join(self.spans[i].text for p in self.sections[r] for i in self.children[p] if i in allowed) for r in sorted(self.roots) if any(i in allowed for p in self.sections[r] for i in self.children[p])}
        raise ValueError("invalid hierarchy level")

def bm25(q,docs,k=3,k1=1.2,b=.75):
    if k<1 or k1<0 or not 0<=b<=1:raise ValueError("bad retrieval budget/params")
    if not docs:return []
    tf={i:Counter(terms(t)) for i,t in docs.items()};length={i:sum(c.values()) for i,c in tf.items()}
    avg=sum(length.values())/len(length)
    if not avg:return []
    postings=defaultdict(list)
    for i,c in tf.items():
        for t in c:postings[t].append(i)
    score=defaultdict(float);N=len(tf)
    for t in sorted(set(terms(q))):
        found=postings.get(t,[]);df=len(found)
        if not df:continue
        idf=math.log1p((N-df+.5)/(df+.5))
        for i in found:
            f=tf[i][t];score[i]+=idf*f*(k1+1)/(f+k1*(1-b+b*length[i]/avg))
    return sorted(score.items(),key=lambda r:(-r[1],r[0]))[:k]

def pack(store,groups,scope,budget):
    """Atomic groups; no truncating qualifier. Word budget excludes metadata."""
    if budget<1:raise ValueError("positive budget")
    allowed=store.allowed(scope);seen=set();ids=[];used=0;skipped=0
    for group in groups:
        if not set(group)<=allowed:raise PermissionError("unscoped context group")
        new=list(dict.fromkeys(i for i in group if i not in seen))
        charge=sum(words(store.spans[i].text) for i in new)
        if used+charge>budget:
            skipped+=1;continue
        ids.extend(new);seen.update(new);used+=charge
    return dict(ids=ids,words=used,skipped_groups=skipped,citations=[store.citation(i,scope) for i in ids])

def retrieve(store,q,scope=Scope(),mode="child",k=3,budget=90):
    if mode not in {"child","parent","small_to_large","compressed","topdown"}:raise ValueError("unknown mode")
    if k<1 or budget<1:raise ValueError("positive budget")
    leaf=store.documents(scope,"leaf")
    parent=store.documents(scope,"parent")
    groups=[];trace=[]
    if mode=="parent":
        hit=bm25(q,parent,k);trace.append({"level":"parent","ids":[x for x,s in hit]})
        groups=[store.parent_ids(p,scope) for p,s in hit]
    else:
        if mode=="topdown":
            root_hit=bm25(q,store.documents(scope,"root"),1)
            trace.append({"level":"root","ids":[r for r,s in root_hit]})
            root=root_hit[0][0] if root_hit else "__none__"
            leaf=store.documents(scope,"leaf",root_filter=root)
        hit=bm25(q,leaf,k);trace.append({"level":"leaf","ids":[i for i,s in hit]})
        if mode=="child":
            # Fair raw-child baseline; may omit accessible linked qualifier.
            groups=[[i] for i,s in hit]
        elif mode=="small_to_large":
            pids=list(dict.fromkeys(store.spans[i].parent for i,s in hit))
            groups=[store.parent_ids(p,scope) for p in pids]
        else:
            # Extractive compression: choose retrieved spans + required qualifiers.
            # Topdown uses root routing then same compression.
            groups=[store.require_bundle(i,scope) for i,s in hit]
    out=pack(store,groups,scope,budget);out["trace"]=trace
    # Flag any selected anchor whose qualifier is not present. Child-only is
    # an experimental baseline; production must not pass incomplete bundles.
    out["incomplete_anchors"]=[i for i in out["ids"] if not set(store.spans[i].requires)<=set(out["ids"])]
    return out

def render_context(store,result,scope=Scope()):
    """Production-style guard for demo: only verified complete bundles.
    Return quoted evidence records, not generated answers.
    """
    ids=result["ids"]
    if len(ids)!=len(set(ids)) or not set(ids)<=store.allowed(scope):
        raise PermissionError("unscoped or duplicate context")
    if any(not set(store.spans[i].requires)<=set(ids) for i in ids):
        raise ValueError("mandatory qualifier missing")
    return [{"citation":store.citation(i,scope),"text":store.spans[i].text} for i in ids]

GOLD=[
 ("Maven dependency tree transitive path",{"tree_cmd","tree_scope"},"qualifier"),
 ("parent POM dependencyManagement version property",{"pom_change","pom_caveat"},"qualifier"),
 ("Maven clean verify automated tests",{"verify_cmd","verify_gate"},"qualifier"),
 ("diagnostic stack trace build failure exception",{"log_main","log_redact"},"qualifier"),
 ("pull request reviewer approval before merge",{"pr_rule","pr_gate"},"qualifier"),
 ("scanner advisory identifier artifact coordinates",{"scan_main","scan_gate"},"qualifier"),
 ("isolated sandbox container validation tools",{"sandbox_main","sandbox_gate"},"qualifier"),
 ("audit evidence provenance source commit",{"audit_main","audit_gate"},"qualifier"),
 ("Maven dependency tree and parent managed version",{"tree_cmd","tree_scope","pom_change","pom_caveat"},"multi_parent"),
 ("Maven clean verify and pull request reviewer approval",{"verify_cmd","verify_gate","pr_rule","pr_gate"},"multi_root"),
 ("redact secrets and personal data before sharing logs",{"log_redact"},"single"),
 ("imported BOM entries selected library release",{"pom_bom"},"single"),
]
MODES=["child","parent","small_to_large","compressed","topdown"]
def evaluate(store,budget=90,k=3):
    detail=[]
    for mode in MODES:
        for q,gold,kind in GOLD:
            out=retrieve(store,q,mode=mode,k=k,budget=budget)
            ids=set(out["ids"]);rel=ids&gold
            detail.append(dict(mode=mode,query=q,slice=kind,ids=out["ids"],words=out["words"],skipped_groups=out["skipped_groups"],
                incomplete=len(out["incomplete_anchors"]),recall=len(rel)/len(gold),complete=float(gold<=ids),
                precision=len(rel)/len(ids) if ids else 0.,density=sum(words(store.spans[i].text) for i in rel)/out["words"] if out["words"] else 0.))
    summary=[]
    for mode in MODES:
        for kind in ("all","qualifier","multi_parent","multi_root","single"):
            g=[r for r in detail if r["mode"]==mode and (kind=="all" or r["slice"]==kind)]
            summary.append(dict(mode=mode,slice=kind,n=len(g),**{m:sum(x[m] for x in g)/len(g) for m in ("words","skipped_groups","incomplete","recall","complete","precision","density")}))
    return dict(budget=budget,k=k,summary=summary,detail=detail)
if __name__=="__main__":
    store=Store();r=evaluate(store)
    print("Spans total",len(store.spans),"authorized usable",len(store.allowed(Scope())))
    for x in r["summary"]:
        if x["slice"]=="all":print(x)
    Path(__file__).with_name("benchmark-results.json").write_text(json.dumps(r,indent=2))
