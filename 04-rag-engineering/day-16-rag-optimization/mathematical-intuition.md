# Mathematical intuition — worked optimization examples

## 1. Context reduction and compression
Savings = (original - compressed)/original.
Lab 61.5 -> 43.9 content words, savings=17.6/61.5=28.6179%.
Compression ratio original/compressed=1.4009. Both have .95 average reference
fact coverage. This is a word proxy, not tokenizer compression.
With real 32,000-token context, 2,000 instructions + 4,000 history + 1,000
tools/query + 3,000 reserved output + 2,000 margin = 20,000 evidence tokens max.

## 2. Cache hit rate and expected latency
h=hits/requests. 20/30=.6667. Expected service delay:
$$E[T]=T_{lookup} + hT_{hit}+(1-h)T_{miss}$$
Illustrative h=.7, T_hit=10ms, T_miss=100ms, lookup 3ms:
3+7+30=40ms. A no-cache baseline at 100ms has 60% lower mean delay in this
illustration. Average is not p95: if 4% misses and all misses slower, p95
may be hit; if 10% misses, p95 likely miss. Need full distribution.
Break-even with same backend miss work and negligible hit work: cache benefit
when h*T_saved > lookup/invalidation overhead. Measure actual overhead.

## 3. Cost per request
C = (estimated input tokens * rate_input + output tokens * rate_output) /
1e6 + retrieval + cache + rerank + embedding + infra + other costs.
Hypothetical 4000 input, 500 output, rates $2/$8 per million:
.008+.004=.012. Compress to 2500 input: .005+.004=.009, 25% cheaper model-only.
If compression costs .0015, net .0105, 12.5% lower; include evaluation and
infrastructure. For cache prefix discounts apply actual provider rates only
to eligible reused tokens, not all input/output. No live prices here.

## 4. End-to-end time and Amdahl's law
Serial T=queue + auth + retrieval + prepare + prefill + decode + validate.
If fraction f of original latency is improved by factor s:
$$speedup=1/((1-f)+f/s)$$
If retrieval is 20% and accelerated infinitely, max speedup=1/.8=1.25.
If speedup=4, total speedup=1/(.8+.2/4)=1.1765.
Two independent calls 90ms and 110ms: serial=200ms, parallel ~110ms
plus join/overhead. This doesn't imply stage p95 sums or real latency guarantee.

## 5. Little's Law / throughput
In stable steady state, mean concurrent requests L=arrival_or_completion_rate
lambda * mean residence time W (same system boundary).
50 requests/sec, mean .4s -> L=20 concurrent on average. If mean becomes .3s,
L=15 at same throughput. Peak concurrency / tail / autoscaling need real
distribution, not just mean or replacing mean by p95. Queue grows if sustained
arrival rate exceeds service capacity.

## 6. ANN vs search relevance
Exact nearest neighbor baseline vector IDs G_K; ANN IDs A_K.
ANN recall@K=|G_K intersect A_K|/K (if both use K valid results and tie policy).
Example K=10 overlap 9 => .9 ANN recall. User relevance Recall@K uses annotated
relevant documents, not exact vector nearest neighbors; these can differ.
An exact nearest neighbor can be irrelevant to the user.

## 7. Rerank compute
If K1=50, rerank N=20 and final K2=4, a model scoring each pair sees 20 pairs
rather than 50 (60% fewer pair evaluations). Batch overhead means wall-time
not necessarily 60% lower. Candidate recall must remain adequate.
If query needs two mandatory evidence categories, one retrieved category
=> coverage=.5 regardless of excellent MRR.

## 8. Pareto frontier
A: quality .9, latency 800ms, cost .01. B: .9, 700ms, .009 dominates A.
C: .95, 900ms, .012 may coexist with B (quality/latency-cost trade-off).
Hard safety constraints precede trade-offs. Select on independent workload,
not solely model cost; use real p95 and success-rate confidence intervals.

## 9. Actual vs modeled replay calculation
Dataset: 10 positive cases x3. Cache 10 misses +20 hits, 66.67% actual call
reduction. Mean word savings 28.62%. Model-assumption p95 delta =
664.22-652.62=11.60ms (1.75% modeled improvement), p50 delta 57.7ms.
Mean modeled cost saving (.001253-.000957133)/.001253≈23.61%.
Do not represent these as real production savings or financial forecasts.
