# Enterprise architect scenario — ANN for a Maven remediation RAG

## Requirements
Approved branch + vulnerable library; retrieve relevant docs, code, POM guidance and build logs. Actual effective POM, dependency tree, artifact coordinates, version and validation are deterministic; similarity is only candidate evidence. Example scale 10M chunks, d=768, float32, multiple tenants, high read concurrency + incremental repo updates. Capacity and SLO targets must be agreed, not inferred.

```mermaid
flowchart TD
 U[Authenticated agent query] --> T[Trusted tenant/repo/commit scope]
 T --> E[Compatible query embedding]
 T --> F[Policy-scoped routing and filters]
 E --> S[ANN candidate query]
 F --> S
 A[Versioned HNSW or IVF index] --> S
 S --> R[Exact distance rerank if needed]
 R --> H[Lexical exact artifact + relevance reranker]
 H --> C[Reauthorize current evidence/citation]
 C --> L[LLM proposal]
 L --> M[Effective POM, dependency tree, Maven verify]
 M --> P[Approval + scoped PR adapter]
```

## Decision matrix
HNSW if working set/graph fits and benchmark shows required recall and latency; tune M and efConstruction on build grid then efSearch on held-out dev. IVF-Flat if workload benefits from clustered/batch pruning, enough raw storage; tune nlist on build then nprobe. IVF-PQ if large memory pressure, verify compression recall and exact rerank I/O. Exact scan for highly selective authorized candidate sets or correctness baseline. Keep exact artifact metadata (groupId/artifactId/version)/lexical index; no embedding-only version decisions.

## Capacity example
10M×768 float32=30.72GB raw before index and metadata. Example HNSW M32, 2M max base links×4 bytes=256 bytes/vector, 2.56GB base link allocation estimate not actual memory. RF3 multiplies replicated components; overhead for upper levels, allocator and storage. PQ m96 8-bit codes=0.96GB logical vector codes; codebook ~0.786MB; 8-byte IDs another80MB, coarse data/metadata/raw rerank/repl extra. Do not compare code bytes alone with total graph/database capacity.

## Evaluation/tuning plan
1. Freeze approved corpus/version and query encoder; label actual artifact and evidence questions (exact IDs, synonyms, negations, version conflicts, no answer).
2. Exact filtered top-k on same snapshot; benchmark ANN recall@k separately from gold relevance and final faithfulness.
3. HNSW measure build time/memory for M={8,16,32}, efConstruction={64,128,256}; query efSearch grid >=k. IVF build nlist candidates based on corpus size; nprobe sweep; PQ m/bits and rerank R. These are experimental candidates, not defaults.
4. Compare per tenant and selectivity, p50/p95/p99, QPS during concurrent ingestion, stale/deleted evidence, index size, recovery/rebuild. Use separate dev/test queries, no SLA inferred from toy lab.
5. Select minimal cost meeting defined recall/latency/security targets. Monitor query and index drift; fallback exact scoped subset if needed. No unauthorized fallback.

## Deployment and failure modes
Index generation tied to immutable encoder/metric/chunker, source revisions, tenant policy. Queue updates idempotently, tombstones and source revoke; test filtered search/get/cache/parent citations. Shard by policy/scale, RF across fault boundaries, merge same score/model, flag incomplete shard results. Evaluate rebuild and migration with parallel versioned index, shadow, atomic switch matching encoder and index, safe rollback without stale ACL. Separate compressed raw store and permission checks; exact re-score isn't semantic relevance reranking. Don't expose private vector IDs/scores. LLM may propose patch only; deterministic test and approval gate actual changes.
