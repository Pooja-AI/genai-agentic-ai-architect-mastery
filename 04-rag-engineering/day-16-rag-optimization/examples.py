"""Offline optimization experiments: real retrieval and exact-cache operations;
content-word counts and explicitly modeled latency/cost (not measured SLA)."""
from collections import OrderedDict, Counter
from dataclasses import dataclass, asdict
from math import sqrt, ceil
from statistics import mean
from random import Random
from pathlib import Path
import json, re
from day15_evaluation import (Scope, DOCS, BY_ID, CASES, FACTS, scoped_ids,
                              retrieve, percentile, token_cost, tfidf)

def content_words(text): return len(text.split())

@dataclass(frozen=True)
class CacheKey:
    principal: str
    scope: Scope
    policy_version: str
    index_version: str
    retriever_version: str
    query: str
    k: int
    mode: str

class RetrievalCache:
    """Exact request cache with bounded capacity and TTL.
    Trusted clock and identity are passed by server, never extracted from text.
    Stores IDs only, not generated answers. In-memory teaching example."""
    def __init__(self,capacity=128,ttl=60):
        if capacity<1 or ttl<=0: raise ValueError("positive capacity/TTL")
        self.capacity=capacity;self.ttl=ttl;self.entries=OrderedDict()
        self.hits=0;self.misses=0;self.backend_calls=0;self.last_time=None
    def invalidate(self):
        self.entries.clear()
    def get(self,key,now,backend=retrieve):
        if self.last_time is not None and now<self.last_time:raise ValueError("monotonic clock required")
        self.last_time=now
        if key.k<1 or not key.principal or not key.policy_version or not key.index_version or not key.retriever_version:
            raise ValueError("complete trusted cache namespace required")
        if key in self.entries:
            expiry,ids=self.entries[key]
            if now<expiry and len(set(ids))==len(ids) and set(ids)<=scoped_ids(key.scope):
                self.entries.move_to_end(key);self.hits+=1
                return list(ids),True
            del self.entries[key]
        self.misses+=1;self.backend_calls+=1
        ids=tuple(backend(key.query,scope=key.scope,k=key.k,mode=key.mode))
        if len(ids)>key.k or len(set(ids))!=len(ids) or not set(ids)<=scoped_ids(key.scope):
            raise PermissionError("invalid retrieval result")
        # Do not cache empty retrievals in this simple lab.
        if ids:
            self.entries[key]=(now+self.ttl,ids)
            if len(self.entries)>self.capacity:self.entries.popitem(last=False)
        return list(ids),False

def build_key(query,scope=Scope(),principal="engineer-demo",policy_version="p1",index_version="i15",
              retriever_version="retriever-v1",k=3,mode="candidate"):
    return CacheKey(principal,scope,policy_version,index_version,retriever_version,query,k,mode)

def claim_bundle(doc_id):
    """Exact extractive source spans with original offsets; no generated summary.
    Require all annotated facts in this doc to be present verbatim."""
    d=BY_ID[doc_id]; spans=[]
    for claim in d.claims:
        text=FACTS[claim];start=d.text.find(text)
        if start<0: raise ValueError("unverified annotation")
        spans.append(dict(claim=claim,doc_id=doc_id,start=start,end=start+len(text),
                          revision=d.revision,text=text))
    return spans

def pack_context(ids,scope=Scope(),budget=70,mode="full"):
    if budget<1 or mode not in ("full","compressed"):raise ValueError("valid mode and positive budget")
    if len(set(ids))!=len(ids) or not set(ids)<=scoped_ids(scope):raise PermissionError("unscoped/duplicate evidence")
    out=dict(ids=[],spans=[],claim_ids=[],text=[],words=0,skipped=[],invalid=[])
    for i in ids:
        try:spans=claim_bundle(i)
        except ValueError:
            out["invalid"].append(i);continue
        text=BY_ID[i].text if mode=="full" else " ".join(s["text"] for s in spans)
        charge=content_words(text)
        if out["words"]+charge>budget:
            out["skipped"].append(i);continue
        out["ids"].append(i);out["spans"].extend(spans)
        out["claim_ids"].extend(s["claim"] for s in spans);out["text"].append(text);out["words"]+=charge
    return out

def coverage(packed,gold):
    gold=set(gold)
    return len(gold&set(packed["claim_ids"]))/len(gold) if gold else None

def compression_benchmark(budget=70,k=3):
    rows=[]
    for case in CASES:
        if not case.answerable:continue
        rank=retrieve(case.query,k=k,mode="candidate")
        for mode in ("full","compressed"):
            p=pack_context(rank,budget=budget,mode=mode)
            c=coverage(p,case.gold_claims)
            rows.append(dict(id=case.id,slice=case.slice,mode=mode,rank=rank,ids=p["ids"],words=p["words"],
                             coverage=c,complete=c==1,skipped=p["skipped"]))
    summary=[]
    for mode in ("full","compressed"):
        for slice_ in ("all","single","compound"):
            selected=[r for r in rows if r["mode"]==mode and (slice_=="all" or r["slice"]==slice_)]
            summary.append(dict(mode=mode,slice=slice_,n=len(selected),**{m:mean(r[m] for r in selected) for m in ("words","coverage","complete")}))
    return dict(budget=budget,k=k,summary=summary,rows=rows)

def bow_cosine(a,b):
    x=Counter(re.findall(r"(?u)\w+",a.casefold()));y=Counter(re.findall(r"(?u)\w+",b.casefold()))
    den=sqrt(sum(v*v for v in x.values())*sum(v*v for v in y.values()))
    return sum(v*y[t] for t,v in x.items())/den if den else 0.

@dataclass(frozen=True)
class Signature:
    intent: str
    entity: str
    version: str
    polarity: str
    # In reality require verified canonical entity/intent/action and conditions.
    action: str

def semantic_candidate(new_query,old_query,new_key,old_key,new_signature,old_signature,threshold=.85):
    """Toy candidate suggestion only (bag-of-words, NOT embedding semantic cache).
    Never auto-executes, returns answers, or overrides a failed policy check."""
    if not 0<=threshold<=1:raise ValueError("threshold")
    if not new_signature or not old_signature or new_signature!=old_signature:return False
    if any(not v for v in asdict(new_signature).values()):return False
    # New and old keys must include their corresponding queries.
    if new_key.query!=new_query or old_key.query!=old_query:return False
    a=asdict(new_key);b=asdict(old_key);a.pop("query");b.pop("query")
    return a==b and bow_cosine(new_query,old_query)>=threshold

def model_latency(words,cache_hit,compressed,jitter_ms=0):
    """Hypothetical stage durations for identical 60-output-token requests."""
    if words<0 or jitter_ms<0:raise ValueError("nonnegative inputs")
    stages=dict(fixed=40,cache_lookup=3 if compressed else 0,retrieval=0 if cache_hit else 55,
                compression=5 if compressed else 0,prefill=20+.8*words,decode=60*8,jitter=jitter_ms)
    return dict(stages=stages,total_ms=sum(stages.values()))

def model_cost(words,cache_hit,compressed):
    # Illustrative word->token estimate, not actual tokenizer; model rates arbitrary.
    if words<0:raise ValueError("nonnegative inputs")
    estimated_input=100+ceil(1.4*words)
    return dict(estimated_input=estimated_input,output_tokens=60,
                dollars=token_cost(estimated_input,60,2,8)+(0 if cache_hit else .0004)+(.00002 if compressed else 0))

def workload(repeats=3,budget=70,k=3,ttl=60,capacity=128):
    """Actual retrieval/packing/cache counts, same replay order per mode.
    Modeled latency and cost only. No real model inference."""
    if repeats<1:raise ValueError("positive repeats")
    positive=[c for c in CASES if c.answerable]
    schedule=positive*repeats
    rng=Random(16);jitters=[rng.randint(0,20) for _ in schedule]
    details=[];summary=[]
    for mode in ("baseline","optimized"):
        cache=RetrievalCache(capacity,ttl);calls=0
        for time,case in enumerate(schedule):
            key=build_key(case.query,k=k)
            if mode=="optimized":
                rank,hit=cache.get(key,time)
            else:
                rank=retrieve(case.query,k=k,mode="candidate");hit=False;calls+=1
            compressed=mode=="optimized"
            p=pack_context(rank,budget=budget,mode="compressed" if compressed else "full")
            latent=model_latency(p["words"],hit,compressed,jitters[time]);cost=model_cost(p["words"],hit,compressed)
            details.append(dict(mode=mode,time=time,id=case.id,hit=hit,words=p["words"],coverage=coverage(p,case.gold_claims),
                                complete=coverage(p,case.gold_claims)==1,modeled_ms=latent["total_ms"],modeled_cost=cost["dollars"],
                                estimated_input=cost["estimated_input"],stages=latent["stages"]))
        rows=[r for r in details if r["mode"]==mode]
        summary.append(dict(mode=mode,n=len(rows),backend_calls=cache.backend_calls if mode=="optimized" else calls,
                            hit_rate=mean(r["hit"] for r in rows),mean_words=mean(r["words"] for r in rows),
                            coverage=mean(r["coverage"] for r in rows),complete_rate=mean(r["complete"] for r in rows),
                            modeled_p50_ms=percentile([r["modeled_ms"] for r in rows],50),
                            modeled_p95_ms=percentile([r["modeled_ms"] for r in rows],95),
                            modeled_mean_cost=mean(r["modeled_cost"] for r in rows),
                            estimated_input_mean=mean(r["estimated_input"] for r in rows)))
    return dict(repeats=repeats,budget=budget,k=k,ttl=ttl,capacity=capacity,summary=summary,details=details)

def expected_latency(hit_rate,miss_ms,hit_ms,overhead_ms=0):
    if not 0<=hit_rate<=1 or min(miss_ms,hit_ms,overhead_ms)<0:raise ValueError("invalid parameters")
    return overhead_ms+(1-hit_rate)*miss_ms+hit_rate*hit_ms

def little_law(arrival_per_sec,mean_seconds):
    if min(arrival_per_sec,mean_seconds)<0:raise ValueError("nonnegative values")
    return arrival_per_sec*mean_seconds

if __name__=="__main__":
    bench=compression_benchmark();replay=workload()
    print(json.dumps(bench["summary"],indent=2));print(json.dumps(replay["summary"],indent=2))
    Path(__file__).with_name("benchmark-results.json").write_text(json.dumps(dict(compression=bench,replay=replay),indent=2))
