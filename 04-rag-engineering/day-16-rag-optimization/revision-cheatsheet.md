# 70-point optimization revision cheat sheet

| # | Question / concept | Revision answer |
|---:|---|---|
| 1 | What is RAG optimization? | Improving retrieval/generation efficiency subject to evidence quality, safety, latency and cost constraints. |
| 2 | Which metrics establish a baseline? | Recall/nDCG, required fact coverage, groundedness, citations, scope, p95/p99, throughput, errors and cost per success. |
| 3 | What is a Pareto frontier? | Candidates that are not dominated across all objectives by another candidate. |
| 4 | What is retrieval latency? | Time spent locating evidence, including index/network and often search-stage overhead as defined. |
| 5 | What is TTFT? | Time from request to first output token; separate from full response completion. |
| 6 | Why distinguish prefill and decode? | Prefill processes prompt context; decode generates output autoregressively, with different bottlenecks. |
| 7 | What is ANN search? | Approximate nearest-neighbor search that trades perfect neighbor recovery for efficiency. |
| 8 | What is HNSW? | A hierarchical proximity-graph ANN index used for efficient vector search. |
| 9 | What does efSearch control? | Typically the breadth of query-time HNSW exploration; larger may raise recall and latency. |
| 10 | What does HNSW M represent? | Typical graph connectivity parameter; affects memory and recall/build tradeoffs. |
| 11 | What is IVF? | An inverted-file vector index that searches selected partitions. |
| 12 | What is nprobe? | Number of IVF partitions explored in common implementations. |
| 13 | What is vector quantization? | Lower-precision/compressed representations reducing storage/compute at possible quality cost. |
| 14 | How measure ANN recall? | Compare approximate top K against exact scoped nearest-neighbor IDs. |
| 15 | Is ANN recall the same as relevant document recall? | No; exact vector neighbors are not necessarily relevant ground-truth documents. |
| 16 | Why prefilter retrieval? | Enforce trusted scope and avoid spending search on inaccessible context; recheck results too. |
| 17 | Why isn't postfilter alone enough? | Unauthorized candidates may be processed/leaked and filtering can starve valid results. |
| 18 | What is retrieve-then-rerank? | Retrieve a broad candidate set, rerank a bounded subset and pack best complete evidence. |
| 19 | What is a cross-encoder reranker? | Model jointly scoring query and document, often more expensive per candidate than vector similarity. |
| 20 | Can reranking recover missing candidates? | No; improve candidate recall first. |
| 21 | What is RRF? | Reciprocal rank fusion combines ranked lists without treating raw scores as probabilities. |
| 22 | What is adaptive K? | Selecting retrieval depth by route/complexity under hard budgets. |
| 23 | What is context compression? | Reduce prompt noise/length while retaining necessary evidence and source references. |
| 24 | Extractive vs abstractive compression? | Extractive selects exact source spans; abstractive generates summaries with potential omissions/errors. |
| 25 | Why pack qualifiers atomically? | Prevent losing conditions like no self-approval when removing text. |
| 26 | How calculate evidence token budget? | Subtract system/user/history/tool overhead, output reserve and margin from model context window. |
| 27 | What is an embedding cache? | Reuse embeddings keyed by input, model/version and scope as needed. |
| 28 | What is an exact retrieval cache? | Reuse evidence IDs for the same trusted scoped request and retrieval configuration. |
| 29 | What is semantic caching? | Propose reuse for semantically similar requests, subject to strict equivalence and authorization. |
| 30 | Why is semantic similarity unsafe alone? | Small changes to negation, IDs or versions can completely change answer requirements. |
| 31 | What is response caching? | Reuse previously generated response for an equivalent authorized request/evidence/configuration. |
| 32 | What is prompt prefix caching? | Reuse computation for a shared compatible prompt prefix; it does not return a cached answer. |
| 33 | What is a KV cache? | Stored attention keys/values reused in model serving; distinct from application response caches. |
| 34 | What goes into an exact cache key? | Principal or verified ACL scope, tenant/revision/roles, policy/index/model config, exact query and K. |
| 35 | What is TTL? | Maximum entry age before expiry under the cache policy. |
| 36 | What is LRU? | Least recently used eviction policy when capacity is exceeded. |
| 37 | Why is TTL alone insufficient? | Permissions/source changes may require immediate invalidation and revalidation. |
| 38 | What is a cache stampede? | Many concurrent misses for the same key after expiry, overloading backend. |
| 39 | How reduce stampedes? | Scoped single-flight coalescing, expiry jitter, rate limits and backpressure. |
| 40 | What is cache hit rate? | Number of successful hits divided by eligible cache requests. |
| 41 | Does a high cache hit rate guarantee low p95? | No; misses can dominate the tail and generation still costs time. |
| 42 | What is p95 latency? | 95th percentile of actual end-to-end request latency under defined convention. |
| 43 | How calculate model token cost? | Input and output token counts times respective per-token prices, add other costs. |
| 44 | Why evaluate cost per successful answer? | Cheap but wrong or unsupported answers do not meet the business goal. |
| 45 | What is Little's Law? | Steady-state mean concurrency L=lambda*mean residence time W for the same boundary. |
| 46 | What is Amdahl's law? | Overall speedup is limited by the fraction not optimized. |
| 47 | When parallelize retrieval? | Independent queries/tools with sufficient concurrency and deadline allowance. |
| 48 | What is model routing? | Choose an appropriate model per task/risk based on measured quality and performance. |
| 49 | What are optimization release gates? | Held-out quality floor and scope/freshness checks plus measured load, latency, cost and error limits. |
| 50 | How explain optimization as architect? | Profile, identify bottleneck, test controlled changes, compare Pareto tradeoffs, canary and monitor/rollback. |
| 51 | Candidate retrieval | Search K1 broadly enough to find necessary evidence. |
| 52 | Rerank cap | Bound pair scoring; tune only after candidate recall. |
| 53 | Final context K | Fit necessary bundles under real token budget, not merely fixed doc count. |
| 54 | Context metadata | Count citations and prompt schema overhead in actual tokenizer. |
| 55 | Compression break-even | Saved inference time/cost must exceed compressor overhead while preserving quality. |
| 56 | Exact spans | Original offsets make evidence auditable. |
| 57 | Source version | Bind cache and evidence to approved snapshot. |
| 58 | Cache invalidation | Purge or change namespace on source, policy, access or config updates. |
| 59 | Cache hit guard | Recheck scope, validity and expected data shape. |
| 60 | Semantic signature | Validated intent, identity, version, polarity and action; similarity isn't authorization. |
| 61 | Negative caching | Avoid caching transient errors or unauthorized responses as definitive. |
| 62 | Cold vs warm | Measure cache/index/model initialization separately. |
| 63 | Batching | Amortize overhead and improve throughput but may increase queue latency. |
| 64 | Backpressure | Bound concurrency/queue; reject or degrade safely. |
| 65 | Deadline propagation | Pass remaining absolute budget to tools; cancel work on expiry. |
| 66 | Parallel critical path | Independent branches roughly max time plus join, not sum. |
| 67 | Quality slice | Evaluate simple, compound, stale, unknown, ambiguous and denied cases. |
| 68 | A/B replay | Matched workload, source snapshot and metrics across versions. |
| 69 | Observability | Trace cache, tokens, retrieval, TTFT, p95/p99, errors and costs. |
| 70 | Day 17 preview | Production RAG architecture and security controls. |
