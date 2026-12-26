# Enterprise case — Vector persistence for Java/Maven vulnerability remediation

Agent accepts approved branch and vulnerable library. Search for evidence on parent managed dependencies, build recipes and compatible code; dependency graph/version resolution and write actions remain deterministic/approved.

```mermaid
flowchart TD
 A[Approved repository connectors] --> B[Snapshot manifest + ACL + revision]
 B --> C[Parse / chunk / embed batch]
 C --> D[Idempotent ingestion queue]
 D --> E[Write new source revision or generation]
 E --> F[Versioned vector collection + filters]
 E --> G[Canonical evidence store]
 H[Authenticated agent query] --> I[Trusted tenant/repo/branch/revision resolution]
 I --> J[Matching query encoder]
 J --> K[Filtered retrieval]
 F --> K
 K --> L[Lexical exact artifact signal + rerank]
 L --> M[Reauthorize evidence / citations]
 G --> M
 M --> N[LLM proposal]
 N --> O[Effective POM + dependency tree + Maven verify]
 O --> P[Approval / scoped Git adapter]
```

## Physical design
Store point ID (tenant + source/revision/span/config identity), source ID, immutable commit, repo, branch ref, artifact coordinates, module, locator, ACL policy reference, embedding version and dense vector. Canonical store keeps exact text; metadata indexes for tenant, repo, branch, artifact, revision, role/policy. Source branch can move, so use authorized current commit snapshot; evidence labels must cite commit, not an unstable path. Prefer exact lexical artifacts alongside semantic vector search. Do not rely on embeddings for accurate versions or PR permission.

## Selection
If current relational DB and moderate filtered workload, benchmark pgvector with existing SQL constraints/transactions/RLS. If highly specialized vector operations or scale, compare Qdrant, Milvus, Weaviate or managed service under approved data handling. Faiss offers an exact baseline/library if app owns persistence/metadata. No one-size choice. Benchmark real Maven queries including exact artifact, transitive, build failures, paraphrase, old revisions, no-answer and tenant-negative. Gold relevance recall, ANN exact recall, p95/QPS, ingestion lag, index size, updates/deletes and costs. Evaluate license/region, availability and security before sending private content.

## Update and revocation
Use trusted monotonically ordered ingestion events with immutable event ID/hash, idempotent keys. All chunks for source revision staged and published with manifest or transaction. Incomplete snapshot must not imply deletion. Tombstone explicit deletes; remove superseded vectors, parent references and caches; ACL change treated as event even if content unchanged. Reauthorize retrieval/citation with current policy, not solely index payload. For external DB + source store use outbox/reconciliation; no global atomicity assumed. Reject wrong model contract.
For 10M×768 float32 ->30.72GB raw unique; with RF3 92.16GB raw, plus index, metadata, logs, backups. Shard by tenant/repo as workload supports, handle hot tenants, isolate sensitive data. Fanout only eligible shards, explicit incomplete result handling, tune ANN after Day 07. Capacity and cost measured on target infrastructure, not claimed SLA.

## Operations and DR
Metrics: retrieval and filter recall, errors, p95/p99, QPS, queue age, visible revision, missing shard, replica lag, index build/compaction, disk/RAM, deleted-source negative tests. Under overload use rate limits, backpressure; never fall back to unrestricted search. Backups encrypted and access controlled, restore practice with RPO/RTO; reconcile deletions/ACL before traffic. Model v2 parallel backfill/shadow evaluation then model/index pair route switch and matching rollback. Use approved least privilege network and credentials; untrusted retrieved text is evidence only.
