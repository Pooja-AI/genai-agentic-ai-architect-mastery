# Enterprise case — RAG embedding architecture for Maven remediation agent
## Goal
Given an approved branch and vulnerable library, retrieve relevant build, dependency, and compatibility documentation. Exact effective POM, resolved dependency graph, OSV/security evidence and build validation remain deterministic tools. RAG supplies reasoning context, not permission to modify repositories.

```mermaid
flowchart TD
 A[Versioned repos and parsed records] --> B[Day 03 chunker]
 B --> C[Embedding job queue]
 C --> D[Classify data + choose approved encoder]
 D --> E[Batch doc encoder vN]
 E --> F[Vector validation]
 F --> G[Index vN + lineage + tenant policy]
 Q[Authenticated agent question] --> H[Query encoder vN]
 H --> I[Authorized search]
 G --> I
 I --> J[Hybrid retrieval / rerank]
 J --> K[Authorized citations + context budget]
 K --> L[LLM remediation proposal]
 L --> M[Deterministic Maven and approved Git tools]
```
## Selection matrix
Use real labeled examples: exact Maven group/artifact and version, transitive path, compatibility reasoning, stack trace, synonym question, mixed-language docs, outdated revisions, and no-answer. Test sparse TF-IDF/BM25 baseline, compact local retrieval encoder, larger candidate, code/domain-specific encoders, and hybrid. Score recall@10 and nDCG, p95 query and indexing latency, dimensions and storage, model license, privacy/data residency, supported token lengths, CPU/GPU costs, failure modes. Do not pick largest by default. Preserve raw Maven coordinates in metadata/lexical index; embeddings may blur versions or exact strings. Explicit structured filter for repo, commit and branch authority.

## Embedding service contract
```json
{
  "chunk_id": "stable-hash",
  "source_revision": "immutable-commit",
  "model_id": "approved-encoder",
  "model_revision": "pinned",
  "tokenizer_revision": "pinned",
  "preprocessing_version": "instruction-v1",
  "dimension": 768,
  "normalized": true,
  "metric": "cosine",
  "dtype": "float32",
  "tenant": "tenant-A",
  "acl_policy_id": "policy-reference"
}
```
The document and query encoders must form the same trained space; a bi-encoder can have distinct towers. Store documents/parents and exact citation provenance separately. Validate shape, finite values, zero-vector policy, truncation, allowed model and schema before upsert. Cache based on chunk fingerprint and model contract within policy boundary; revoke parents and cache entries promptly. Never log private text, secrets or arbitrary vectors in general logs. Embeddings remain sensitive.

## Scale
1M chunks ×768×4 =3.072GB raw decimal, excluding ANN links/text/replication. Queue workers dynamic batching by token count, idempotent upserts, bounded retries/backoff, DLQ, rate limits, backfill checkpoints, handling deleted chunks, monitoring. Separate online query latency SLA from offline embedding ingestion. Measure p95 latency, throughput, errors, token truncation, queue lag, corpus freshness, dimensions, and drift. If full corpus changes, dual-write model v1/v2 only in distinct indexes; shadow test, ACL-negative tests, then atomically switch query router plus index alias. Rollback to matching version, respecting revocation and latest approved corpus.

## Example
Question: "How do I upgrade an indirect dependency controlled by parent POM?" Query encoder finds guidance through semantically related wording. Lexical search finds exact artifact IDs; deterministic tools identify parent-managed vs direct/transitive declaration, actual effective version and module. Rerank and supply source evidence. A retrieved command is untrusted data; an LLM recommendation cannot authorize execution. Validate dependencies, build/test and gate PR publication. If no current supported evidence, abstain or escalate.

## Exit criteria (proposed)
Zero cross-tenant results or stale/unauthorized citations in negative tests; agree target recall/nDCG on held-out queries; measure retrieval plus answer-level correctness; compare p95 latency and cost under load; verify model/version consistency and model/index rollback. No production results are implied by today's toy lab.
