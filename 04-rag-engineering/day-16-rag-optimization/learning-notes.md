# Day 16 — RAG Optimization from fundamentals to architect level

## 1. Optimize quality, latency and cost together
Optimization is not simply lowering K, switching to a small model or caching
everything. First measure an end-to-end baseline with Day 15 evaluation:
retrieval recall/nDCG, required evidence coverage, groundedness, citation
support, safe abstention, source freshness, access checks, error rate, TTFT,
p50/p95/p99 latency, throughput and cost per successful answer. Define
constraints first: never trade scope, provenance or critical qualifier coverage
for speed. Compare candidates on same queries, revisions and load conditions.
A Pareto frontier is the set of alternatives no other option beats on all
objectives. Pick a point based on actual business SLO and risk.

## 2. Where time is spent
| Stage | Typical contributors | Optimization possibilities |
|---|---|---|
| Ingress | auth, network, queue | connection reuse, colocate components |
| Query processing | classification, rewrite, embedding | bounded adaptive routing, exact cache |
| Search | index, filters, network | ANN tuning, metadata, lexical/dense hybrid |
| Reranking | model inference per candidate | retrieve broad, rerank small, batch |
| Context preparation | dedup, expansion, citations | atomic bundles, compress noise |
| Generation prefill | input length, batching, model | smaller effective context, prefix reuse |
| Decode | output length, sequential token generation | concise output, appropriate model |
| Verification | judge, sources, tools | deterministic checks first, bounded work |
Measure each stage AND full request; stages can overlap, queueing can dominate.
TTFT is time from request to first response token; streaming improves perceived
responsiveness but may not reduce total time. Do not stream consequential
unsupported claims before required validation.

## 3. Retrieval optimization: from exact search to ANN
Exact nearest-neighbor search scans all vectors (roughly O(Nd) similarity
work for N vectors of dimension d). ANN trades perfect nearest-neighbor
recall for speed, memory and build cost. HNSW uses navigable proximity
graphs with multiple levels. Typical tuning knobs are M (connectivity),
efConstruction (build search effort), efSearch (query exploration breadth);
names/semantics vary by backend. Higher effort often improves ANN recall
but costs latency/memory. Rebuild and benchmarking may be required. IVF
partitions vectors; nprobe determines partitions searched. Product
quantization compresses vectors but introduces approximation. Quantization
and lower dimensions can hurt exact or rare entities. Benchmark ANN Recall@K
against exact search separately from user-level relevant Recall@K. Metadata
filtering restricts authorized tenant/revision/roles; prefilter where possible,
then recheck results. Postfilter alone can return too few valid hits; it is
not a safe access-control boundary. Use index partitions/ACL as appropriate.

## 4. Retrieval depth, hybrid and reranking
Top K1 candidates from lexical/dense retrieval, RRF or a calibrated fusion;
rerank top N with a cross-encoder or supported reranker, then select K2
under context token budget. Cross-encoder can model query/document interaction
but costs more per pair. Start broad enough for recall; rerank only likely
candidates. Measure per-intent and per-slice performance. Adaptive K for
complex questions can be useful but hard-cap calls, K and time; unknown or
ambiguous questions clarify/abstain. Reranking cannot recover an item absent
from candidate set. Diversity/MMR can avoid duplicate chunks, but preserve
all necessary qualifiers. Query rewrite must preserve negation, identifier and
version. Day 15's candidate TF-IDF + BM25 RRF is reused for both modes in lab.

## 5. Context budget and compression
Available evidence budget = context window minus system + developer/user
instructions + tool schemas + conversation + output reserve + safety margin.
Use actual tokenizer, not character/word approximation. Select complete
source bundles, deduplicate repeated passages and preserve citations. Extractive
compression selects exact text spans; abstractive compression summarizes but
can introduce or remove facts. Prompt compression research such as LLMLingua
explores reducing tokens while preserving meaning; validate task-specific
performance and overhead. No algorithm guarantees preserved meaning.
In this lab the known source spans correspond to authored policy facts; remove
only retrieval header text, keep all visible annotated claims and qualifiers
together per document, pack atomically under words budget. This is not an LLM
compressor; it cannot guarantee true semantic completeness on arbitrary text.
Cross-document qualifiers require explicit bundle linkage (Day 12).

## 6. Cache layers — different purposes
| Layer | Key | Saved work |
|---|---|---|
| Embedding cache | model/version + normalized text + scope | embedding inference |
| Exact retrieval cache | exact query, identity, scope, index/retriever/policy versions, K | retrieval/reranking |
| Semantic retrieval cache | similarity candidate + validated intent, entities, scope, version | possible repeated retrieval |
| Response cache | full request, evidence and generation config, policy scope | model inference |
| Prompt prefix/KV cache | shared compatible prompt prefix, model/backend state | repeated prefill work |
Cache hit isn't correctness. Prompt caching reuses prefix computation, not a
stored final answer; decoding still occurs. Provider support, pricing and TTL
vary; official OpenAI docs describe shared-prefix reuse. Do not confuse app
semantic cache with provider prompt/KV cache. Keep common stable instructions
first when appropriate, dynamic content later; do not rearrange safety rules
or mix users to improve hit rate. Record actual cached-input usage separately.

## 7. Secure caching and freshness
Exact keys in the lab bind authenticated principal, tenant/revision/roles,
policy/index/retriever versions, query text, K and retrieval mode. Scope from
trusted service context, never user-supplied claims. TTL, LRU eviction,
negative caching policy, invalidation on source/ACL/config update and per-hit
scope check are mandatory design considerations. Cache sensitive entries
encrypted with access and retention controls. For multi-process systems,
use shared cache/consistent version scheme with atomic invalidation. TTL alone
does not handle revocation; version/authorization revalidation matters.
Handle stampedes via single-flight request coalescing for identical scoped
keys, jittered expiry, rate limits and backpressure. Don't share cache across
tenants or user-specific permissions unless explicitly safe by design.
Do not cache incomplete errors as authoritative answers. Use stale-while-
revalidate only for permitted low-risk stale responses, never to bypass current
safety/authorization. Our in-memory cache is single-process and not concurrent.

## 8. Semantic caching danger
Two questions "Can an engineer approve their own pull request before merge?"
and "Can an engineer not approve their own pull request before merge?" have
bag-of-words cosine ~0.9535. A similarity threshold could accept both, despite
different polarity. Likewise slight changes to versions, tenants, numbers and
action type can change meaning. Similarity only proposes a candidate; verify
canonical intent, exact IDs/versions, conditions, authorization, freshness and
risk. Disable semantic response caching for high-risk or ambiguous requests.
Our toy tests use explicit trusted Signature fields and lexical similarity,
not dense embeddings, and never reuse a generated answer.

## 9. Actual lab benchmark (10 authored answerable cases)
Both modes retrieve candidate top 3, same 70-content-word cap. Full packs
whole documents; compressed selects only exact fact spans from each retrieved
doc. Both preserve known per-document qualifiers atomically. Results:
| Metric | Full | Compressed |
|---|---:|---:|
| Mean selected words | 61.5 | 43.9 |
| Mean required fact coverage | .95 | .95 |
| All required facts present | .90 | .90 |
| Compound fact coverage | .875 | .875 |
Mean words reduced by 28.62%. At 40-word cap, coverage is .8167 vs .95
(compression can fit additional evidence; not all contexts become shorter).
At 20-word cap .2833 vs .8167. Scores rely on authored source claim IDs,
not LLM faithfulness. No generalization from toy fixture.

## 10. Workload replay: actual cache behavior vs hypothetical performance
Repeat the same ten known answerable queries three times (30 requests);
TTL 60 time units, capacity 128, no revisions change. Actual cache calls:
baseline 30, optimized 10, 20 hits (66.67% hit rate). Same mean required
fact coverage .95. Modeled p50 655.4 vs 597.7 ms; modeled p95 664.22 vs
652.62 ms; modeled average cost .001253 vs .000957133 dollars/request.
These last values use deliberately hypothetical fixed stage assumptions,
not actual wall-clock timings, provider prices, network, model or load test.
Estimate uses 100 fixed tokens + ceil(1.4*content words), 60 output tokens,
$2/$8 per million input/output and .0004 per retrieval, .00002 optimized
overhead. Modeled latency fixed 40ms, lookup 3ms optimized, retrieval 55ms
on miss, compression 5ms optimized, prefill 20+.8*words ms, decode 480ms,
same seeded artificial jitter. Change assumptions and test sensitivity.
Real performance may be higher/lower; measure p95/p99 and throughput under
representative load and stale/uncached traffic. A cache hit rate of 67%
doesn't imply 67% p95 reduction, because misses may dominate tail and
generation remains expensive.

## 11. Parallelism, load and model routing
Independent lexical/dense searches may run in parallel, then fusion; critical
path is approximately max branch latency plus join, but total work/cost can
increase and quotas cause queueing. Dependent multi-hop calls must wait.
Set absolute deadline, propagate remaining budget, cancel unnecessary
work, bound retries and concurrency. Batch embeddings/reranking for throughput
but measure queue delay. Little's Law L=lambda*W applies to steady-state
averages with consistent system boundary, not p95. Autoscale with observed
concurrency, queue, tokens/sec and saturation, not CPU alone.
Route simple tasks to an appropriate small/fast model only if quality and
safety tests pass. Use larger model for complex reasoning with explicit limits.
Streaming lowers perceived TTFT, not necessarily total work. Output length
often affects decode cost; instruct concise answers without omitting required
qualifiers. Speculative decoding and quantization are serving optimizations
with model/backend-specific tradeoffs, not universal speedups.

## 12. Production architecture decisions
Define business SLO and quality floors. Profile baseline, prioritize largest
bottleneck, compare one variable at a time plus combined run. Replay independent
datasets; test security and freshness on cache hits and misses; load test with
mixed route/query lengths plus cold/warm index and cache. Trace retrieval,
reranker, compression, input/output/cached tokens, TTFT, p50/p95/p99, queue,
rate limits, timeouts, retries, safe abstention and cost/answer. Use canary,
shadow, rollback and separate cache namespace per version. Optimize successful
grounded answers, not token savings alone.

## References
- Malkov and Yashunin, HNSW: https://arxiv.org/abs/1603.09320
- Jiang et al., LLMLingua: https://arxiv.org/abs/2310.05736
- AWS Bedrock Knowledge Bases retrieval options:
  https://docs.aws.amazon.com/bedrock/latest/userguide/kb-test-config.html
- AWS reranking configuration:
  https://docs.aws.amazon.com/bedrock/latest/APIReference/API_VectorSearchBedrockRerankingConfiguration.html
- OpenAI prompt caching: https://developers.openai.com/api/docs/guides/prompt-caching
