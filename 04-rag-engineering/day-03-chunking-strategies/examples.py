"""Offline Day 03 lab. Budgets count whitespace words, NOT model tokens."""
from dataclasses import dataclass, asdict
from hashlib import sha256
from math import ceil
import json
import re
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

CONFIG = "day03-v1"
@dataclass(frozen=True)
class Record:
    record_id: str
    source_id: str
    source_revision: str
    tenant: str
    roles: tuple
    locator: str
    section: str
    kind: str
    text: str

@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    record_id: str
    source_id: str
    source_revision: str
    tenant: str
    roles: tuple
    locator: str
    section: str
    strategy: str
    start: int
    end: int
    text: str
    words: int
    parent_id: str | None = None

def digest(*parts):
    return sha256(json.dumps(parts, ensure_ascii=False, sort_keys=True).encode()).hexdigest()

def spans(text):
    return list(re.finditer(r"\S+", text))

def count(text):
    return len(spans(text))

def validate(size, overlap=0):
    if not (isinstance(size, int) and isinstance(overlap, int) and size > 0 and 0 <= overlap < size):
        raise ValueError("Require integer size > 0 and 0 <= overlap < size")

def predicted_count(n, size, overlap):
    validate(size, overlap)
    if n < 0: raise ValueError("n must be nonnegative")
    return 0 if n == 0 else 1 if n <= size else 1 + ceil((n-size)/(size-overlap))

def emit(r, start, end, strategy, parent_id=None):
    # Character offsets measure the exact slice in the canonical parsed record.
    text = r.text[start:end]
    return Chunk(digest(CONFIG, r.record_id, r.source_id, r.source_revision, r.tenant,
                        r.roles, strategy, start, end, parent_id),
                 r.record_id, r.source_id, r.source_revision, r.tenant, r.roles,
                 r.locator, r.section, strategy, start, end, text, count(text), parent_id)

def from_words(r, w, i, j, strategy, parent_id=None):
    return emit(r, w[i].start(), w[j-1].end(), strategy, parent_id)

def fixed(r, size=32, overlap=0):
    validate(size, overlap)
    w = spans(r.text)
    out, i = [], 0
    while i < len(w):
        j = min(i+size, len(w))
        out.append(from_words(r, w, i, j, f"fixed:{size}:{overlap}"))
        if j == len(w): break
        i = j-overlap
    return out

def boundaries(r, w):
    """Word-index boundaries. Sentence detection is an intentionally simple heuristic."""
    paragraphs, sentences = set(), set()
    for j in range(1,len(w)+1):
        gap = r.text[w[j-1].end():w[j].start()] if j < len(w) else ""
        if "\n\n" in gap or re.search(r"\n\s*\n", gap): paragraphs.add(j)
        if re.search(r'[.!?]["\')?]*$', w[j-1].group()) or j in paragraphs:
            sentences.add(j)
    paragraphs.add(len(w)); sentences.add(len(w))
    return paragraphs, sentences

def recursive(r, size=32, overlap=4):
    """Boundary-prioritized lab algorithm, not LangChain's exact implementation."""
    validate(size, overlap)
    w = spans(r.text)
    para, sent = boundaries(r,w)
    out, i = [], 0
    while i < len(w):
        limit = min(i+size,len(w))
        # Prefer paragraph then sentence, but don't sacrifice more than half the budget.
        floor = i + max(overlap+1, size//2, 1)
        j = limit
        if limit < len(w):
            for candidates in (para, sent):
                eligible = [b for b in candidates if floor <= b <= limit]
                if eligible:
                    j=max(eligible); break
        out.append(from_words(r,w,i,j,f"recursive:{size}:{overlap}"))
        if j == len(w): break
        i=j-overlap
    return out

def semantic_proxy(r, size=40, threshold=0.75):
    """Sentence similarity using lexical TF-IDF, NOT learned semantic embeddings."""
    validate(size)
    if not 0 <= threshold <= 1: raise ValueError("threshold in [0,1]")
    w = spans(r.text)
    if not w: return []
    _, ends = boundaries(r,w)
    parts=[]; i=0
    for j in sorted(ends):
        # Split oversize sentences at hard word limit.
        while j-i>size:
            parts.append((i,i+size)); i+=size
        if j>i: parts.append((i,j))
        i=j
    snippets=[r.text[w[a].start():w[b-1].end()] for a,b in parts]
    try:
        vectors=TfidfVectorizer(token_pattern=r"(?u)\b\w+\b").fit_transform(snippets)
        distances=[1-float(cosine_similarity(vectors[k-1],vectors[k])[0,0])
                   for k in range(1,len(parts))]
    except ValueError:  # all punctuation
        distances=[1.0]*(len(parts)-1)
    out=[]; a,b=parts[0]
    for i,(c,d) in enumerate(parts[1:]):
        if distances[i] >= threshold or d-a>size:
            out.append(from_words(r,w,a,b,f"semantic-lexical:{size}:{threshold}"))
            a=c
        b=d
    out.append(from_words(r,w,a,b,f"semantic-lexical:{size}:{threshold}"))
    return out

def hierarchical(r, parent_size=64, child_size=20, child_overlap=5):
    validate(parent_size); validate(child_size,child_overlap)
    if child_size>parent_size: raise ValueError("child budget cannot exceed parent")
    parent_list=recursive(r,parent_size,0)
    parents={p.chunk_id:p for p in parent_list}
    w=spans(r.text)
    children=[]
    for p in parent_list:
        wp=[m for m in w if p.start <= m.start() and m.end() <= p.end]
        i=0
        while i < len(wp):
            j=min(i+child_size,len(wp))
            children.append(from_words(r,wp,i,j,f"child:{parent_size}:{child_size}:{child_overlap}",p.chunk_id))
            if j==len(wp): break
            i=j-child_overlap
    return parents,children

def allowed(c, tenant, roles):
    # Demo policy: same tenant AND role intersection. No empty-role public access.
    return c.tenant==tenant and bool(set(c.roles)&set(roles))

def retrieve(chunks, query, tenant="A", roles=("engineering",), k=3):
    eligible=[c for c in chunks if allowed(c,tenant,roles)]
    if not eligible or k<=0: return []
    try:
        v=TfidfVectorizer(token_pattern=r"(?u)\b\w+\b")
        X=v.fit_transform([c.text for c in eligible])
    except ValueError: return []
    scores=cosine_similarity(v.transform([query]),X)[0]
    ranked=sorted(zip(eligible,scores),key=lambda pair:(-pair[1],pair[0].chunk_id))
    return [(c,float(s)) for c,s in ranked if s>0][:k]

def expand(hits, parents, tenant, roles, budget):
    """Dedup parents, reauthorize, check lineage and budget before including."""
    out=[]; seen=set(); used=0
    for child,_ in hits:
        p=parents.get(child.parent_id)
        if not p or p.chunk_id in seen: continue
        if not allowed(child,tenant,roles) or not allowed(p,tenant,roles): continue
        if (p.source_id,p.source_revision,p.record_id,p.tenant,p.roles)!=(child.source_id,child.source_revision,child.record_id,child.tenant,child.roles): continue
        if not(p.start <= child.start < child.end <= p.end): continue
        if used+p.words>budget: continue
        out.append(p); seen.add(p.chunk_id); used+=p.words
    return out

def records_fixture():
    docs=[
      ("build-guide","engineering","A", "Build validation",
       "The remediation agent updates dependencies on an approved branch. It records the original artifact coordinates and the requested safe version.\n\n"
       "Before opening a pull request, run mvn clean verify with Java 21. If the build fails, preserve the logs and do not publish the branch. "
       "The validation report must include the test result and commit hash.\n\n"
       "For dependency discovery, inspect the effective POM and the Maven dependency tree. Parent managed versions may be declared outside the child module."),
      ("dependency-guide","engineering","A","Dependency discovery",
       "A direct dependency is declared by the application. A transitive dependency arrives through another library. "
       "Use mvn dependency:tree to identify the path to a transitive dependency.\n\n"
       "Update dependencyManagement when a centrally managed version needs changing. Validate compatibility across all modules. "
       "Do not blindly exclude a transitive dependency; check runtime use first."),
      ("release-guide","engineering","A","Release",
       "Pull requests need reviewer approval before merging. Attach the vulnerability summary and the validation report. "
       "Release notes should record the dependency version and the reason for the change. "
       "Use staged rollouts for changes with uncertain compatibility."),
      ("restricted-runbook","security","A","Restricted",
       "Restricted exception approval is required for security overrides. Only security administrators can view exception records."),
      ("other-tenant","engineering","B","Build validation",
       "The other tenant uses an unrelated build workflow. Opening a pull request requires a private approval record.")
    ]
    return [Record(i,digest(tenant,i),digest(t),tenant,(role,),f"record:{i}",section,"text",t)
            for i,role,tenant,section,t in docs]

def read_day02(path):
    with open(path,encoding="utf-8") as f:
        return [Record(x["record_id"],x["source_id"],x["source_revision"],x["tenant"],tuple(x["roles"]),
                       x["locator"],x["section"],x["kind"],x["text"]) for x in map(json.loads,f) if x["text"].strip()]

GOLD=[
 ("What command validates the build with Java 21?", "build-guide", "run mvn clean verify with Java 21"),
 ("What if a build fails?", "build-guide", "preserve the logs and do not publish the branch"),
 ("How do I identify the path to a transitive dependency?", "dependency-guide", "Use mvn dependency:tree to identify the path to a transitive dependency."),
 ("Where change centrally managed version?", "dependency-guide","Update dependencyManagement when a centrally managed version needs changing."),
 ("What approval is required before merging?", "release-guide","Pull requests need reviewer approval before merging.")
]

def gold_hit(chunks, records, record_id, phrase):
    r=next(r for r in records if r.record_id==record_id)
    a=r.text.index(phrase); b=a+len(phrase)
    # Strict containment of the same gold character span in one returned chunk.
    return any(c.record_id==record_id and c.start<=a and b<=c.end for c in chunks)

def evaluate(records,k=3,parent_budget=120):
    strategies={
        "fixed-20":[c for r in records for c in fixed(r,20,0)],
        "overlap-20-5":[c for r in records for c in fixed(r,20,5)],
        "recursive-32-4":[c for r in records for c in recursive(r,32,4)],
        "semantic-proxy-40":[c for r in records for c in semantic_proxy(r,40,.75)]}
    parents={}; children=[]
    for r in records:
        p,c=hierarchical(r,64,20,5); parents.update(p); children.extend(c)
    strategies["parent-child"]=children
    report=[]
    for name,chunks in strategies.items():
        hits, context_words=0,0
        for q,rid,phrase in GOLD:
            scored=retrieve(chunks,q,k=k)
            result=expand(scored,parents,"A",("engineering",),parent_budget) if name=="parent-child" else [c for c,_ in scored]
            hits+=gold_hit(result,records,rid,phrase)
            context_words+=sum(c.words for c in result)
        report.append(dict(strategy=name,index_chunks=len(chunks),indexed_words=sum(c.words for c in chunks),
                           span_hit_at_k=hits/len(GOLD),mean_context_words=context_words/len(GOLD)))
    return report

if __name__=="__main__":
    records=records_fixture()
    print("Fixed window counts: ",predicted_count(2000,512,64))
    for row in evaluate(records): print(row)
    file=Path(__file__).with_name("day02-parsed-records.jsonl")
    if file.exists():
        day02=read_day02(file)
        out=[c for r in day02 for c in recursive(r,32,4)]
        print(f"Day 02 handoff: {len(day02)} records -> {len(out)} chunks")
        with open(Path(__file__).with_name("sample-chunks.jsonl"),"w",encoding="utf-8") as f:
            for c in out: f.write(json.dumps(asdict(c))+"\n")
