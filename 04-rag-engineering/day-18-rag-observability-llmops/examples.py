"""Day 18: deterministic synthetic RAG telemetry, safe traces, SLIs and alerts.
No actual LLM, network, OpenTelemetry exporter, production load or provider prices."""
from dataclasses import dataclass, asdict
from collections import Counter, defaultdict
from hashlib import sha256
from statistics import mean
from math import isfinite
from random import Random
from pathlib import Path
import json,re

PHASES=("baseline","regression","rollback")
STAGES={"request","authorize","route","cache","retrieve","lexical","vector","rerank","pack","generate","validate"}
STATUSES={"ok","answered","abstain","blocked","timeout","error"}
ROUTES={"simple","compound"}
ID32=re.compile(r"[0-9a-f]{32}")
ID16=re.compile(r"[0-9a-f]{16}")

def hexid(value,size):return sha256(value.encode()).hexdigest()[:size]

@dataclass(frozen=True)
class Span:
    trace_id:str
    span_id:str
    parent_id:str|None
    name:str
    start_ms:float
    end_ms:float
    status:str="ok"
    def __post_init__(self):
        if not ID32.fullmatch(self.trace_id) or not ID16.fullmatch(self.span_id):raise ValueError("invalid ID")
        if self.parent_id is not None and not ID16.fullmatch(self.parent_id):raise ValueError("invalid parent")
        if self.name not in STAGES or self.status not in STATUSES:raise ValueError("span enum")
        if not all(isfinite(v) for v in (self.start_ms,self.end_ms)) or not 0<=self.start_ms<=self.end_ms:raise ValueError("span time")
    @property
    def duration(self):return self.end_ms-self.start_ms

def validate_trace(spans):
    if not spans:raise ValueError("empty trace")
    by={s.span_id:s for s in spans}
    if len(by)!=len(spans) or len({s.trace_id for s in spans})!=1:raise ValueError("duplicate or mixed IDs")
    roots=[s for s in spans if s.parent_id is None]
    if len(roots)!=1 or roots[0].name!="request":raise ValueError("one request root")
    root=roots[0]
    for s in spans:
        seen=set();p=s
        while p.parent_id is not None:
            if p.span_id in seen:raise ValueError("cycle")
            seen.add(p.span_id)
            parent=by.get(p.parent_id)
            if not parent or not parent.start_ms<=p.start_ms<=p.end_ms<=parent.end_ms:raise ValueError("parent/interval")
            p=parent
        if p.span_id!=root.span_id:raise ValueError("unrelated root")
    return root

@dataclass(frozen=True)
class Event:
    # All attributes are bounded enums, numeric or opaque synthetic ID.
    trace_id:str
    phase:str
    seq:int
    route:str
    outcome:str
    authorized:bool
    answerable:bool
    cache_hit:bool
    retrieval_calls:int
    latency_ms:float
    model_ttft_ms:float|None
    input_tokens:int
    output_tokens:int
    modeled_cost:float
    sampled_eval:bool
    gold_facts:int
    recovered_facts:int|None
    asserted_claims:int|None
    supported_claims:int|None
    policy_violation:bool
    def __post_init__(self):
        if not ID32.fullmatch(self.trace_id) or self.phase not in PHASES or self.route not in ROUTES or self.outcome not in STATUSES-{"ok"}:
            raise ValueError("event schema")
        if type(self.seq)!=int or self.seq<0:raise ValueError("sequence")
        if not all(type(x)==bool for x in (self.authorized,self.answerable,self.cache_hit,self.sampled_eval,self.policy_violation)):raise ValueError("flags")
        if self.authorized==(self.outcome=="blocked"):raise ValueError("auth outcome mismatch") # lab's blocked = correct denied
        if self.cache_hit and (not self.authorized or self.retrieval_calls):raise ValueError("cache inconsistency")
        if self.policy_violation and self.outcome!="answered":raise ValueError("simulated exposure requires asserted answer")
        counts=(self.retrieval_calls,self.input_tokens,self.output_tokens,self.gold_facts)
        optional=(self.recovered_facts,self.asserted_claims,self.supported_claims)
        if any(type(x)!=int or x<0 for x in counts) or any(x is not None and (type(x)!=int or x<0) for x in optional):raise ValueError("counts")
        if not all(isfinite(x) and x>=0 for x in (self.latency_ms,self.modeled_cost)):raise ValueError("nonnegative finite")
        if self.model_ttft_ms is not None and (not isfinite(self.model_ttft_ms) or self.model_ttft_ms<0 or self.model_ttft_ms>self.latency_ms):raise ValueError("TTFT")
        if self.sampled_eval:
            if any(x is None for x in optional) or not self.authorized:raise ValueError("evaluation data")
            if self.recovered_facts>self.gold_facts or self.supported_claims>self.asserted_claims:raise ValueError("evaluation bounds")
            if self.outcome!="answered" and any(optional):raise ValueError("nonanswer facts")
        elif any(x is not None for x in optional):raise ValueError("unsampled quality must be unknown")

def simulate(i,phase):
    """Virtual durations and synthetic labels. Same workload type/seed each phase.
    Not a real simulator of model inference, network, telemetry SDK or load."""
    if phase not in PHASES or i<0:raise ValueError("phase/index")
    rng=Random(1800+i)
    incident=phase=="regression"
    route="compound" if i%3==0 else "simple"
    authorized=i%12!=0
    answerable=i%10!=1
    hit=authorized and i%(7 if incident else 3)==1
    trace=hexid(f"{phase}:{i}",32);root=hexid(trace+":request",16)
    spans=[];t=0.
    def sid(stage):return hexid(trace+":"+stage,16)
    def add(stage,start,end,parent=root,status="ok"):
        spans.append(Span(trace,sid(stage),parent,stage,float(start),float(end),status))
    def serial(stage,duration,status="ok"):
        nonlocal t
        add(stage,t,t+duration,status=status);t+=duration
    serial("authorize",8+rng.randint(0,5))
    inp=out=0;calls=0;ttft=None;outcome="blocked" if not authorized else "answered"
    if authorized:
        serial("route",8+rng.randint(0,5));serial("cache",3)
        if not hit:
            start=t
            lex=25+rng.randint(0,15)
            vec=55+rng.randint(0,25)+(250 if incident else 0)+(35 if route=="compound" else 0)
            duration=max(lex,vec)
            add("retrieve",start,start+duration)
            add("lexical",start,start+lex,sid("retrieve"))
            add("vector",start,start+vec,sid("retrieve"))
            calls=2;t+=duration
            serial("rerank",25+(30 if route=="compound" else 0))
        serial("pack",8)
        # Auth allows request, but no evidence is a safe abstention.
        if not answerable and not (incident and i%20==11):
            outcome="abstain";serial("validate",10)
        else:
            inp=450+(250 if route=="compound" else 0)+(250 if incident else 0)+rng.randint(0,100)
            out=50+(30 if route=="compound" else 0)+rng.randint(0,20)
            prefill=30+.09*inp
            decode=out*4
            planned=prefill+decode
            # Model timeout is a synthetic deadline outcome. No TTFT because lab
            # treats this as no delivered generation output; charge partial usage.
            if t+planned+15>800:
                elapsed=min(planned,max(0,800-t))
                serial("generate",elapsed,"timeout");out=0;outcome="timeout"
            else:
                ttft=prefill;serial("generate",planned);serial("validate",15)
        if not incident and i%113==112 and outcome=="answered":
            # Scripted non-transient validation error after model computation.
            outcome="error"
    # Deliberate scenario flag, not actual disclosure.
    violation=incident and i==77 and outcome=="answered"
    sample=authorized and Random(91+i).random()<.30
    gold=(4 if route=="compound" else 2) if answerable else 0
    recovered=asserted=supported=None
    if sample:
        if outcome=="answered":
            recovered=gold
            if incident and route=="compound":recovered=max(0,gold-2)
            elif i%7==0:recovered=max(0,gold-1)
            asserted=max(1,recovered)+(1 if incident and i%2==0 else 0)
            supported=recovered
        else:recovered=asserted=supported=0
    # Hypothetical model rates: $2/1M input, $8/1M output,
    # $.0002 per backend call. No external costs/prices.
    cost=(inp*2+out*8)/1_000_000+calls*.0002
    spans.append(Span(trace,root,None,"request",0.,float(t),outcome))
    validate_trace(spans)
    return Event(trace,phase,i,route,outcome,authorized,answerable,hit,calls,t,ttft,inp,out,cost,
                 sample,gold,recovered,asserted,supported,violation),spans

def percentile(xs,p):
    """Linear interpolation of ordered samples (type 7). None if no samples."""
    if not 0<=p<=100:raise ValueError("percentile")
    if not xs:return None
    a=sorted(xs);i=(len(a)-1)*p/100;j=int(i)
    return a[j]+(i-j)*(a[min(j+1,len(a)-1)]-a[j])

def ratio(a,b):return a/b if b else None
def avg(xs):return mean(xs) if xs else None

def slo_good(e,threshold=750):
    # Denied excluded by lab definition, separately counted. Safe abstention
    # is a completed service response; quality evaluated separately.
    return e.authorized and e.outcome in ("answered","abstain") and e.latency_ms<=threshold

def metrics(events,threshold=750):
    eligible=[e for e in events if e.authorized];answered=[e for e in eligible if e.outcome=="answered"]
    evaluated=[e for e in eligible if e.sampled_eval]
    positive=[e for e in evaluated if e.answerable]
    claim_samples=[e for e in evaluated if e.outcome=="answered" and e.asserted_claims]
    durations=[e.latency_ms for e in eligible]
    costs=sum(e.modeled_cost for e in eligible)
    good=sum(slo_good(e,threshold) for e in eligible)
    return dict(n=len(events),eligible=len(eligible),denied=len(events)-len(eligible),answered=len(answered),
                outcome_counts=dict(Counter(e.outcome for e in events)),
                slo_good=good,slo_bad=len(eligible)-good,slo_rate=ratio(good,len(eligible)),
                p50_ms=percentile(durations,50),p95_ms=percentile(durations,95),p99_ms=percentile(durations,99),
                model_ttft_p95=percentile([e.model_ttft_ms for e in eligible if e.model_ttft_ms is not None],95),
                technical_error_rate=ratio(sum(e.outcome in ("timeout","error") for e in eligible),len(eligible)),
                cache_hit_rate=ratio(sum(e.cache_hit for e in eligible),len(eligible)),
                retrieval_calls=sum(e.retrieval_calls for e in eligible),
                total_input_tokens=sum(e.input_tokens for e in eligible),total_output_tokens=sum(e.output_tokens for e in eligible),
                mean_cost=ratio(costs,len(eligible)),cost_per_answer=ratio(costs,len(answered)),
                eval_n=len(evaluated),eval_answerable_n=len(positive),faithfulness_n=len(claim_samples),
                fact_coverage=avg([e.recovered_facts/e.gold_facts for e in positive]),
                faithfulness=avg([e.supported_claims/e.asserted_claims for e in claim_samples]),
                answerable_answer_rate=ratio(sum(e.outcome=="answered" for e in eligible if e.answerable),sum(e.answerable for e in eligible)),
                unknown_answer_rate=ratio(sum(e.outcome=="answered" for e in eligible if not e.answerable),sum(not e.answerable for e in eligible)),
                policy_violations=sum(e.policy_violation for e in events))

def burn_rate(events,target=.99,threshold=750):
    if not 0<target<1:raise ValueError("target between 0 and 1")
    eligible=[e for e in events if e.authorized]
    bad=ratio(sum(not slo_good(e,threshold) for e in eligible),len(eligible))
    return bad/(1-target) if bad is not None else None

def alerts(events,target=.99,threshold=750):
    """Request-count toy windows (last 20 / last 100 eligible), not time windows.
    In production use event-time windows + minimum traffic + suppression.
    Separate availability/quality/security conditions, no alert from raw prompt."""
    eligible=[e for e in events if e.authorized]
    short=eligible[-20:];long=eligible[-100:]
    result=[]
    if len(short)==20 and len(long)==100:
        if burn_rate(short,target,threshold)>=5 and burn_rate(long,target,threshold)>=3:
            result.append("slo_burn_high")
    m=metrics(events,threshold)
    if m["eval_answerable_n"]>=10 and m["fact_coverage"]<.80:result.append("fact_coverage_low")
    elif m["eval_answerable_n"]<10:result.append("quality_sample_insufficient")
    if m["faithfulness_n"]>=10 and m["faithfulness"]<.85:result.append("faithfulness_low")
    if m["policy_violations"]:result.append("security_violation")
    if m["unknown_answer_rate"] is not None and m["unknown_answer_rate"]>.05:result.append("unsafe_unknown_answers")
    return result

def keep_trace(event,head_rate=.10,slow_ms=750):
    """Toy hybrid selection, not an OTel SDK implementation.
    Always keep errors/slow/policy signals; sample normal using hash.
    Biased trace sample MUST NOT be used for population SLO metrics."""
    if not 0<=head_rate<=1:raise ValueError("sampling rate")
    bucket=int(event.trace_id[:8],16)/2**32
    return bucket<head_rate or event.outcome in ("error","timeout") or event.latency_ms>slow_ms or event.policy_violation

def replay(n=120):
    if n<1:raise ValueError("replay count")
    events=[];allspans=[];summary=[]
    for phase in PHASES:
        phase_events=[]
        for i in range(n):
            e,spans=simulate(i,phase);phase_events.append(e)
            if keep_trace(e):allspans.extend(spans)
        events.extend(phase_events)
        m=metrics(phase_events)
        m.update(phase=phase,alert_names=alerts(phase_events),sampled_traces=sum(keep_trace(e) for e in phase_events))
        summary.append(m)
    return events,allspans,summary

def stage_metrics(events):
    # Regenerate complete virtual spans for stage stats. Real systems emit
    # stage histograms independently of sampled trace retention.
    groups=defaultdict(list)
    for e in events:
        _,spans=simulate(e.seq,e.phase)
        for s in spans:
            if s.name!="request":groups[(e.phase,s.name)].append(s.duration)
    return [dict(phase=p,stage=s,n=len(v),p95_ms=percentile(v,95),mean_ms=mean(v)) for (p,s),v in sorted(groups.items())]

def serialize_event(event):
    # Only dataclass fields, no raw content. Validation enforced in __post_init__.
    return json.dumps(asdict(event),sort_keys=True,allow_nan=False)

if __name__=="__main__":
    events,spans,summary=replay()
    print(json.dumps(summary,indent=2))
    output=Path(__file__).parent
    (output/"benchmark-results.json").write_text(json.dumps(dict(summary=summary,stages=stage_metrics(events)),indent=2))
    (output/"synthetic-events.jsonl").write_text("\n".join(serialize_event(e) for e in events)+"\n")
    (output/"sampled-spans.jsonl").write_text("\n".join(json.dumps(asdict(s),sort_keys=True) for s in spans)+"\n")
