# Mathematical intuition and sizing

All workload and price values are planning assumptions, not provider quotes or actual measurements.

## Retrieval
BM25 = sum IDF(t) * tf(t)*(k1+1)/(tf(t)+k1*(1-b+b*L/avgL)). IDF = ln(1+(N-df+0.5)/(df+0.5)). If N=10, df=2, tf=3, L=avgL, k1=1.2, IDF=ln(1+8.5/2.5)=1.482; contribution 1.482*6.6/4.2=2.329. Long documents are normalized. Compute IDF on accessible corpus in the toy implementation.
Cosine = dot(a,b)/(||a|| ||b||). For [1,1,0] and [1,0,1], cosine=0.5. Toy concept hashing yields normalized lexical vectors; collisions and hand-mapped synonyms are limitations.
RRF(d)=sum_r 1/(60+rank_r(d)); a doc ranked 1 and 3 scores 1/61+1/63=0.03227. Rank fusion is not a probability.
Grounding = returned claims supported by cited authorized records. Exact case success requires full expected facts or expected abstention. Source recall = retrieved gold sources / all gold sources, averaged across answerable cases. Missing answer on answerable case is failure even if safe. Grounded-answer rate excludes abstentions, so report coverage separately.

## Sizing
10,000 DAU * 8 queries = 80,000 requests/day. Average QPS = 80,000 / 86,400 = 0.926. Peak 30 QPS is an assumption, about 32.4x the daily average. Peak concurrency via Little's law L=lambda W: 30 requests/s * mean 1.2 s = 36 in-flight on average during a stable peak. Not a maximum, and not sufficient for replica count: measure worker saturation, burst behavior, downstream queues and quotas.
Monthly requests=80,000*30=2.4M. 25% authorized complete cache hit => 1.8M model calls (assuming exactly one on miss); peak uncached QPS=22.5 as expectation. Query decomposition can multiply search calls; LLM retry, judging and embedding inference add separate calls.
At 1,800 input + 300 output tokens per miss and hypothetical $1/$4 per million input/output tokens, cost/call=(1800*1+300*4)/1e6=$0.003. Monthly model-only cost=$5,400. No cache=$7,200; 50% hit=$3,600. Excludes embedding, reranker, retrieval infrastructure, storage, transfer, logging, eval, retries and operations.
Raw vector bytes=N*d*b. For 1M chunks*768*4 = 3.072 GB decimal per copy. Assumed 1.5x overhead and two total copies => 9.216 GB. Actual index graph, metadata, original text, sparse indexes, compression, segment overhead and replicas can differ materially.
Latency budget: authorization 50 ms, rewrite/embedding 150, parallel sparse/dense max 250, rerank 150, assemble 100, generation 1000, validation 100 -> illustrative critical path 1.8 s. Individual p95 values cannot simply be summed to infer total p95; measure end-to-end.
SLO 99.9% for 2.4M eligible requests gives 2,400 bad requests allowed. 0.5% bad fraction observed => 5x burn. Distinguish SLO period total from shorter alert-window error fraction.
