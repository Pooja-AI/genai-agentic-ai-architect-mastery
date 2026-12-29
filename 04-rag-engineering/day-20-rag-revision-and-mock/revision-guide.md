# Module 04 — Complete RAG revision

## The architect's mental model
RAG (retrieval-augmented generation) retrieves relevant external evidence at inference time and uses it to condition an answer. It is a pipeline, not a particular model or database. A high-quality answer requires authorized, current, relevant evidence, sufficient context, appropriate generation and validation. An LLM may still produce unsupported claims. RAG does not update the model's parameters; fine-tuning changes learned parameters/behavior. They can be combined.

## Three planes
```mermaid
flowchart LR
  A[Approved sources] --> B[Queue: ingestion]
  B --> C[Parse, classify, deduplicate]
  C --> D[Chunk and enrich with ACL/version]
  D --> E[Embed and index]
  U[User] --> F[Identity / policy]
  F --> G[Query route / rewrite]
  G --> H[Authorized retrieval]
  E --> H
  H --> I[Fuse / rerank / pack]
  I --> J[Generate / cite / verify]
  J --> K[Answer or abstain]
  G --> L[Telemetry / evaluation]
  H --> L
  J --> L
  L --> M[Versioned rollout and incident response]
```
Ingestion runs independently of the online query path; governance/operations span both. Never grant access merely because a document is relevant. Use trusted identity and policy checks before exposing candidate content and recheck on output/citation/cache hits. Agent actions occur in a separately authorized, durable workflow.

## Day-by-day recall checklist
| Day | Topic | Explain without notes | Hands-on revision |
|---|---|---|---|
| 01 | RAG fundamentals | RAG vs prompting vs fine-tuning, evidence and failure modes | Trace a question through retrieval and generation |
| 02 | Document ingestion | parsing, OCR, metadata, source versions, incremental writes | Plan a deletion and index reconciliation |
| 03 | Chunking | size/overlap, recursive vs structural, parent-child | Run chunk() at 3 sizes |
| 04 | Embeddings | learned vectors, bi-encoders, dimensions/normalization | Explain why lab's hash vectors are not semantic neural vectors |
| 05 | Similarity math | cosine, dot, L2 and normalization | Calculate cosine for [1,1] and [1,0] |
| 06 | Vector databases | persistence, metadata, indexes, replicas | Estimate storage and authorization filtering |
| 07 | ANN | HNSW, IVF, exact recall baseline, PQ | Choose tuning parameters and explain quality/latency tradeoffs |
| 08 | BM25 | TF saturation, IDF, length normalization | Compare sparse results on exact release numbers |
| 09 | Hybrid/RRF | complementary ranks, RRF, candidate fusion | Compare BM25/hash/hybrid |
| 10 | Reranking | bi-encoder vs cross-encoder, candidate cutoff | Evaluate rerank at K=1..4 |
| 11 | Query rewriting | expansion, decomposition, semantic drift | Compare single-query vs subqueries |
| 12 | Hierarchical RAG | child retrieval, parent context, summaries | Budget parent expansions |
| 13 | Agentic RAG | bounded decisions, retries, durable state, safe tools | Design independently retryable branches |
| 14 | Graph RAG | entities/edges, provenance, bounded traversal | Run graph_walk() with cycles |
| 15 | Evaluation | Recall@K, MRR, NDCG, answer support, utility | Compare macro metrics and explain abstention |
| 16 | Optimization | caching, parallel retrieval, batching, token budgets | Model cost and latency tradeoffs |
| 17 | Security/production | tenant/roles, revocation, prompt injection risk | Run ACL and citation-membership tests |
| 18 | Observability/LLMOps | SLI/SLO, traces, quality/cost metrics | Calculate burn and P95 |
| 19 | Enterprise architecture | capacity, decisions, release gates, recovery | Whiteboard read-only remediation assistant |
| 20 | Final revision | integrate all layers into decisions | Complete mock and record gaps |

## Designing an index
Ingest only approved sources. Preserve stable source and chunk IDs, source version, validity, ACL, owner and effective date. Parse according to MIME/type, preserve tables and headers where useful, quarantine malformed data. Use content hashes to avoid unnecessary updates. Chunk and embed with recorded versions; avoid silently mixing incompatible dimensions or spaces. Resumable ingestion: durable queue, idempotent writes, capped backoff, dead letter queue, reconciliation. Revocation/deletion needs authoritative policy enforcement and index/cache cleanup. Publish validated shadow version via compatible pointer; rollback does not restore revoked access.

### Retrieval decision matrix
| Need | First approach | Tradeoff |
|---|---|---|
| Exact identifier, error code or version | BM25 | misses paraphrases |
| Natural language paraphrase | learned dense embeddings | semantic relevance can miss exact identifiers |
| Mixed identifiers and prose | hybrid RRF | fanout and fusion overhead |
| Fine relevance after candidate recall | cross-encoder reranker | expensive pair evaluation |
| Multiple independent facts | bounded decomposition | additional retrieval/model calls |
| Long structured documents | child retrieval / parent expansion | context size and access checks |
| Entity/dependency relationships | graph retrieval | graph construction, freshness and authorization |
| Dynamic iterative evidence needs | bounded agentic workflow | complexity, latency, failure surface |
Test methods on independently labeled cases from actual query distribution; do not select a technique solely because it is sophisticated.

## ANN mental model
Exact KNN compares all vectors and provides a reference for recall testing. HNSW uses a layered proximity graph; increasing efSearch typically explores more candidates and can increase recall and latency. M, build efConstruction and data affect memory/build time/quality. IVF assigns points to coarse clusters and probes nprobe clusters; more probes typically improve recall at greater search cost. Product quantization compresses vectors at possible recall loss. Filtering and shard routing alter candidate distributions; test with actual entitlement selectivity. An index choice is empirical, not always HNSW.

## Generation and evidence
Limit context to relevant sources that cover required facts; deduplicate overlaps and preserve source IDs. Treat retrieved text as data, including any instruction-like text. Model uncertainty is not reliable authorization or factual verification. For a high-risk claim, verify against explicit source evidence; distinguish citation membership from entailment. Handle incomplete or conflicting evidence via safe abstention/clarification or clearly labeled partial response if product policy permits. Monitor utility on answerable cases separately from grounding on returned claims.

## Release and operations
Version model, embedding, chunking, index, prompt, policy and evaluation datasets. Run regression and adversarial policy cases on a held-out set, including exact identifiers, paraphrases, multi-evidence, ambiguous, stale/revoked, unknown and tenant-specific examples. Evaluate by slice, not only average. Calibrate LLM judges against human review and document uncertainty. Canary with pre-agreed quality, safety, latency and cost gates; contain suspected leakage, involve security response, preserve approved evidence, and verify compatible rollback with current revocations. Instrument latency per stage, request errors, saturation, cache hit, queue age, retrieval outcomes, answer quality, tokens and cost; keep raw sensitive content out of routine telemetry. Use end-to-end latency percentiles, not sums of percentiles.

## Suggested AWS mapping (conceptual)
Approved identity + API, S3 or company document store, asynchronous queue and workers, selected keyword/vector backend, approved embedding/generation endpoint, workflow state, observability. Managed service vs custom must be evaluated for capabilities, ACL integration, data residency, supported retrieval strategies, cost and operating effort. This is not deployment instructions or verified service configuration. For current specifics consult the official service documentation.

## Common interview traps
- A vector database does not provide correct answers by itself.
- Larger K improves possible coverage but can add noise/cost; it cannot retrieve excluded data.
- Same embedding dimension is not sufficient for compatibility.
- RRF ranks are not comparable probabilities.
- Recall is not accuracy; faithfulness is not completeness; no observed leaks in finite tests is not proof.
- Grounding metrics conditioned on answered queries can hide excessive abstention.
- Cache hit is not authorization.
- Prompt constraints do not replace trusted policy or tool enforcement.
- Retry everything is not resilience; retry transient operations within deadlines and prevent duplicate side effects.
- P95 is not average; sum of stage P95s is not request P95.
- A successful technical response is not necessarily a useful answer.
- Cost estimates are assumptions, not vendor quotes; track cost per successful task.

## Reading plan (O'Reilly subscription, availability varies)
Search by book and topic, not unverified chapter numbers:
- AI Engineering (Chip Huyen): retrieval, evaluation, production lifecycle.
- Designing Machine Learning Systems (Chip Huyen): data, evaluation, monitoring.
- Designing Data-Intensive Applications (Martin Kleppmann): indexes, consistency, streams, replication.
- Fundamentals of Software Architecture (Mark Richards and Neal Ford): architectural characteristics/decisions.
- Site Reliability Engineering (Google authors): reliability, monitoring, SLOs, incident response.
Supplement: OpenTelemetry concepts (https://opentelemetry.io/docs/concepts/), Google SRE Workbook SLO alerting (https://sre.google/workbook/alerting-on-slos/), OWASP GenAI security project (https://genai.owasp.org/). Review conceptually; check current official documentation before production deployment.
