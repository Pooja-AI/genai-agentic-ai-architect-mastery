"""Deterministic CPU-only calculations for Day 18. No LLM/GPU inference."""
from dataclasses import dataclass
from collections import deque
from math import ceil
from statistics import mean

GIB = 1024**3

def latency_metrics(sent, times):
    """One timestamp per generated token; last token is end; no protocol tail."""
    if not times or times[0] < sent or any(a > b for a,b in zip(times,times[1:])):
        raise ValueError("Require nonempty ordered token times after send")
    gaps = [b-a for a,b in zip(times,times[1:])]
    return dict(ttft=times[0]-sent, itl=gaps,
                tpot=mean(gaps) if gaps else None, e2e=times[-1]-sent)

def percentile(values, p):
    """Nearest rank; for this teaching lab, p in (0,100]."""
    if not values or not 0 < p <= 100:
        raise ValueError("nonempty values and percentile in (0, 100]")
    return sorted(values)[ceil(len(values)*p/100)-1]

def throughput_metrics(records, duration, ttft_slo, tpot_slo):
    """records: (success, generated_count, TTFT, TPOT or None).
    Assume interval contains all attempts and recorded output tokens.
    Single-token requests have no TPOT requirement; failed output tokens not counted.
    """
    if not records or duration <= 0:
        raise ValueError("need attempts and positive duration")
    ok = [r for r in records if r[0]]
    good = [r for r in ok if r[2] <= ttft_slo and
            (r[1] == 1 or (r[3] is not None and r[3] <= tpot_slo))]
    return dict(requests_per_s=len(ok)/duration, output_tokens_per_s=sum(r[1] for r in ok)/duration,
                goodput=len(good)/duration, attainment=len(good)/len(records),
                failure_rate=(len(records)-len(ok))/len(records))

def kv_bytes_per_token(layers, kv_heads, head_dim, bytes_per_element):
    if min(layers,kv_heads,head_dim,bytes_per_element) <= 0:
        raise ValueError("positive dimensions required")
    return 2*layers*kv_heads*head_dim*bytes_per_element

def capacity(gpu_gib, parameters, weight_bytes, reserve_gib, bytes_per_token,
             block_size, context_tokens):
    """Idealized single-device budget; no sharing, metadata or runtime sizing."""
    if min(gpu_gib, parameters, weight_bytes, bytes_per_token, block_size, context_tokens) <= 0 or reserve_gib < 0:
        raise ValueError("invalid capacity inputs")
    available = max(0, int(gpu_gib*GIB-parameters*weight_bytes-reserve_gib*GIB))
    blocks = available // (bytes_per_token*block_size)
    return dict(weight_gib=parameters*weight_bytes/GIB, available_gib=available/GIB,
                raw_tokens=available//bytes_per_token, blocks=blocks,
                block_tokens=blocks*block_size, ideal_requests=blocks//ceil(context_tokens/block_size))

def block_utilization(lengths, block_size):
    if block_size <= 0 or any(n < 0 for n in lengths):
        raise ValueError("invalid block lengths")
    blocks=[ceil(n/block_size) for n in lengths]
    slots=sum(blocks)*block_size
    used=sum(lengths)
    return dict(blocks=blocks, slots=slots, used=used, waste=slots-used,
                occupancy=used/slots if slots else 0.)

class BlockPool:
    """Toy on-demand physical blocks with reference counts.
    No actual K/V tensors, eviction or production synchronization."""
    def __init__(self, nblocks, block_size=16):
        if nblocks <= 0 or block_size <= 0:
            raise ValueError("positive pool capacity")
        self.free = deque(range(nblocks))
        self.ref = {}
        self.tables = {}
        self.block_size = block_size
    def allocate(self, request, tokens, share_from=None, prefix_tokens=0):
        if request in self.tables or tokens < 0 or prefix_tokens < 0 or prefix_tokens > tokens:
            raise ValueError("invalid allocation")
        if prefix_tokens % self.block_size:
            raise ValueError("share full blocks only")
        shared = []
        if prefix_tokens:
            if share_from not in self.tables:
                raise ValueError("prefix owner missing")
            table, original_tokens = self.tables[share_from]
            if prefix_tokens > original_tokens:
                raise ValueError("prefix beyond owner length")
            # Caller asserts same prefix / scope; actual caches must validate identity.
            shared = table[:prefix_tokens//self.block_size]
        count = ceil(tokens/self.block_size)-len(shared)
        if count > len(self.free):
            raise MemoryError("block budget exhausted")
        for b in shared:
            self.ref[b] += 1
        new = [self.free.popleft() for _ in range(count)]
        for b in new:
            self.ref[b] = 1
        self.tables[request] = (shared+new, tokens)
        return list(shared+new)
    def lookup(self, request, token_idx):
        table, tokens = self.tables[request]
        if not 0 <= token_idx < tokens:
            raise IndexError("token not allocated")
        logical, offset = divmod(token_idx, self.block_size)
        return table[logical], offset
    def release(self, request):
        table,_ = self.tables.pop(request)
        for b in table:
            self.ref[b]-=1
            if self.ref[b]==0:
                del self.ref[b]
                self.free.append(b)

def reusable_prefix_tokens(a, b, block_size=16):
    """Longest identical full-block prefix; assumes resident compatible blocks."""
    if block_size <= 0:
        raise ValueError("positive block size")
    n=0
    for x,y in zip(a,b):
        if x != y:
            break
        n+=1
    return n//block_size*block_size

@dataclass(frozen=True)
class Request:
    name: str
    arrival: int
    output_tokens: int

def simulate_batch(requests, slots=2, continuous=True):
    """Decode-only equal-duration steps; arrivals are ready for decode.
    No prefill, hardware, token budget, memory pressure, EOS variability or IO.
    Static does not refill until previous cohort is empty.
    """
    if slots <= 0 or any(r.arrival<0 or r.output_tokens<1 for r in requests):
        raise ValueError("invalid workload")
    if len({r.name for r in requests}) != len(requests):
        raise ValueError("unique request names required")
    arrivals=deque(sorted(requests,key=lambda r:r.arrival))
    waiting=deque()
    active=[None]*slots
    remaining={r.name:r.output_tokens for r in requests}
    timeline=[]
    first, end={},{}
    t=0
    while arrivals or waiting or any(active):
        while arrivals and arrivals[0].arrival<=t:
            waiting.append(arrivals.popleft())
        if continuous or not any(active):
            for i in range(slots):
                if active[i] is None and waiting:
                    active[i]=waiting.popleft()
        timeline.append([r.name if r else "-" for r in active])
        for i,r in enumerate(active):
            if r:
                first.setdefault(r.name,t+1)
                remaining[r.name]-=1
                if remaining[r.name]==0:
                    end[r.name]=t+1
                    active[i]=None
        t+=1
    used=sum(r.output_tokens for r in requests)
    return dict(timeline=timeline, steps=t, useful=used,
                occupancy=used/(slots*t) if t else 0.,
                first=first,end=end,
                wait_to_first={r.name:first[r.name]-r.arrival for r in requests})

def demo():
    print("Latency:", latency_metrics(0,[.8,.85,.91,.96,1.0]))
    rec=[(True,50,.5,.025)]*15+[(True,50,2,.025)]*3+[(False,0,None,None)]*2
    print("Goodput:",throughput_metrics(rec,10,1,.05))
    kv=kv_bytes_per_token(32,8,128,2)
    print("Bytes/token:",kv, "4K GiB:",4096*kv/GIB)
    print("Capacity:",capacity(24,8_000_000_000,2,3,kv,16,4096))
    print("Fragmentation:",block_utilization([17,31,50],16))
    pool=BlockPool(20)
    print("A",pool.allocate("A",148))
    print("B",pool.allocate("B",148,share_from="A",prefix_tokens=128))
    print("Physical blocks used",len(pool.ref))
    pool.release("A")
    assert len(pool.ref)==10
    pool.release("B")
    assert len(pool.free)==20
    print("Prefix hit tokens:",reusable_prefix_tokens(list(range(70))+[99], list(range(70))+[100]))
    workload=[Request("A",0,2),Request("B",0,5),Request("C",2,2)]
    for c in (False,True):
        r=simulate_batch(workload,continuous=c)
        print("Continuous" if c else "Static",r)
if __name__=="__main__":
    demo()
