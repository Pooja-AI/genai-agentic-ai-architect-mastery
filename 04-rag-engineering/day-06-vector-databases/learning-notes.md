# Day 06 — Vector databases: from fundamentals to architect level

## 1. What is a vector database?
Day 04 generated vector representations; Day 05 compared vectors. A vector database or vector-enabled database stores searchable embeddings and associated identifiers/metadata, offers similarity query and data lifecycle operations, and often manages indexes and persistence. It does not generate language or automatically produce meaningful embeddings. Some products integrate model inference; verify whether bring-your-own-vector or automatic vectorization is configured. A vector index is the data structure used to accelerate nearest-neighbor retrieval, not the entire database.

```mermaid
flowchart LR
 C[Parsed chunks] --> E[Document encoder]
 E --> U[Validated upsert]
 U --> V[Vector store]
 V --> I[Vector index]
 V --> M[Payload / scalar index]
 Q[User question] --> QE[Query encoder]
 QE --> F[Authorized filters + similarity]
 M --> F
 I --> F
 F --> R[Ranked chunk IDs and scores]
 R --> S[Canonical evidence + reranker]
 S --> L[LLM]
```

## 2. Traditional databases vs vector databases
| Capability | Relational/scalar query | Vector query |
|---|---|---|
| Match | equality/range/join/aggregation | nearest neighbors under metric |
| Example | artifact='spring-security-core' | find compatible dependency guidance |
| Common index | B-tree, hash, inverted | flat, HNSW, IVF and others |
| Result | rows satisfying predicates | ranked eligible items |
| Constraints | schema, keys, transactions | dimension, metric, embedding contract |
Vector features may be integrated into relational systems (pgvector), search engines or dedicated services. Use SQL for exact quantities, version dependencies and joins; embeddings for semantic evidence. A dedicated vector store is not always needed. Consider relational existing investments, workload size/filter selectivity and operational burden before introducing another system.

## 3. Collection, point, metadata
Collection/index is a logical grouping with compatible vector configurations; some support multiple named vectors of differing dimensions (per named field). Point/object/record typically consists of ID, vector(s), payload properties and optionally document text or source pointer. Names vary by product; namespace and partition aren't universal synonyms. Dimension fixes coordinates per embedding field; metric specifies comparison; version protects geometry. Example:
```json
{"id":"chunk-42","vector":[0.82,0.15,0.55],
 "metadata":{"tenant":"A","repo":"example","branch":"release",
 "source_revision":"immutable-commit","locator":"pom.xml:12-18",
 "artifact":"demo:widget","acl_policy":"policy-42","model_revision":"enc-v1"}}
```
Do not store secrets; embeddings and payload are sensitive. Keep source revision, canonical locator, content hash/ID, source pointer, tenant and policy. The same logical chunk ID across model collections can be OK; keys should include tenant/model scope. Prefer a data contract with model ID, revision, tokenizer, preprocessing, dimension, metric, normalization and dtype. Equal dimensions do not guarantee compatibility.

## 4. Architecture and ingestion
Typical generic components: API/query coordinator, metadata/schema manager, write-ahead log (some engines use durable object/storage alternatives), mutable memory/segments, persisted vector/payload storage, vector index, scalar/inverted index, index builder/compactor, replica and shard coordinator, monitoring. Engine implementation differs.
Ingestion: snapshot source and ACL -> parse/chunk -> embed (batch) -> validate finite nonzero/shape -> idempotent upsert -> verify counts/revision -> publish generation. Acknowledge, durable write, visibility to reads, and ANN index completion may be distinct milestones. Upsert means insert if absent or update if present under engine semantics; field merges vs full replacement differ. Do not assume atomic multi-vector batch or cross-store transaction. Use immutable generation staging + publish manifest/alias if multiple writes aren't atomic. Version order from trusted ingestion events/sequence; commit hashes aren't sorted chronological IDs. Tombstones defeat delayed stale events. Verify deletes also invalidate parent store, indexes and caches, respecting retention and compliance.

## 5. Indexing: flat vs ANN
Flat exact scan is useful for correctness baseline, small filtered collections and debugging. HNSW approximates search via graph; IVF clusters into lists and probes a subset; PQ compresses vectors with approximate distances; detail Day 07. Index build consumes time, memory/disk; updates, deletes, compaction and replicas add cost. Scalar index accelerates metadata predicates; filtering may change ANN behavior. Query plan may choose exact scan for selective filters. Benchmark ANN recall against exact filtered top-k and human relevance. A vector DB is not automatically ANN, nor is flat always slow enough to reject.

## 6. CRUD operations
Create collection with correct schema; insert/upsert by stable ID; read exact ID with authorization; query similarity; update payload or embedding; delete individual/source records; drop collection only with controlled approval and retention. Idempotent ingestion prevents duplicates after retries. A changed source version or ACL updates all impacted records; remove superseded evidence. Do not blindly upsert stale events. In the SQLite lab replace entire source snapshot in one transaction; validate before write and enforce monotonic seq inside transaction. A deletion retains source tombstone; no stale reinsert. Equal seq returns no-op; production checks event hash for conflicts.

## 7. Filtering and multi-tenancy
Pre-filter or integrated filtering limits scored candidates to authorized data; post-filter global top-k can return too few eligible hits and is not an authorization boundary. Filtering semantics differ with ANN/engine; test recall at various selectivities. Server derives tenant, role, repository and allowed revision from authenticated principal; never trust request-supplied scopes. Keep policy server authoritative; check parent/citation/caches and ACL revocation. Isolation patterns: separate deployment per sensitive tenant, dedicated index/collection, namespace/partition, shared index + policy-aware filters. Trade cost/operational overhead against isolation, blast radius, noisy neighbors and data residency. Namespaces do not automatically grant authentication; use least privilege and tenant routing. Verify negative cross-tenant tests across search, get, delete, backup and logs.

## 8. Sharding vs replication
Shard: a disjoint subset of logical records; partition by hash, tenant, range or workload. Query routed to relevant shards; scatter-gather local top-k and merge, scores must be comparable (same metric, model, normalization and snapshot). Exact local top-k suffices for exact global top-k if shards disjoint and tie order same; ANN result is approximate. Replicas copy the same shard, do not count as extra unique data. Improve availability/read throughput; replication lag and failover may affect freshness. Shard hot spots and skew; routing by tenant can be useful but huge tenants may need additional shards. Scale-out introduces network overhead and tail latency. Use health, timeouts, completeness policy; do not silently claim complete results if shard missing. Placement across fault domains. Backup/restore independent, replicas may replicate accidental delete.

## 9. Consistency, durability and DR
Read-after-write vs eventual consistency; acknowledged update may not be query-visible immediately. Stronger write/read consistency often costs latency/availability during partition. Quorum intuition R+W>N for overlapping read/write replica sets only under suitable protocol assumptions; not a blanket linearizability guarantee. RPO = tolerated data loss time, RTO = tolerated recovery time. Snapshot vector/payload + schema/index/model contract + source manifest; restore and reconcile current ACL/deletes before serving (never revive revoked info). WAL and compaction behavior differs. Monitor lag and freshness, backup restore drill, reindex from canonical source. Multi-AZ/region decisions include cost, allowed data residency, failover, consistency; distinguish multi-region replicas from backups.

## 10. Product selection matrix (capabilities vary by release/deployment)
| Option | Type / strength | Considerations |
|---|---|---|
| Faiss | Vector search/index library, CPU/GPU options | App owns DB metadata/auth/transactions/sharding; serialization is not full DB |
| Chroma | Vector collection DB, local persistent client and server options | Local mode learning; production server/deployment, scale/security eval |
| Pinecone | Managed vector service, index/namespace organization | Hosted data/terms, quotas, cost, supported features/region |
| Qdrant | Vector DB, point payload filtering and configurable vector indexes | Self-managed/managed options; operational, payload index/filter plan |
| Milvus | Cloud-native distributed vector DB, storage/compute separation | Distributed operation, sizing, complexity |
| Weaviate | Object/collection vector and inverted indexes, vectorizer options | Schema/tenant design, modules, operational trade-offs |
| PostgreSQL + pgvector | Postgres extension for vector data and exact/ANN search | Keep joins/transactions/SQL; tune filtered recall and DB workload |
| OpenSearch / Elasticsearch vector capabilities | Search-engine ecosystem, lexical + vector features | Existing search ops, mapping/metric conventions, cluster sizing |
These are candidates, not rankings. Compare approved deployment version, scale, query mix, filter selectivity, search quality/latency, throughput, update freshness, secure isolation, backups/DR, integration/language clients, licensing/region/cost. Verify exact feature, index limits and managed tiers with current official product docs.

## 11. Example product operations
Qdrant collections organize points and optional payload; a default vector field uses fixed dimension and metric, with named vectors supporting separate configs. Example optional_qdrant.py uses a local temporary store, upsert, filtered query, delete and reopen. See https://qdrant.tech/documentation/manage-data/collections/ and https://qdrant.tech/documentation/quickstart/.
Postgres + pgvector: vector(3), cosine distance operator <=>, ORDER BY distance LIMIT k. HNSW cosine index operator class vector_cosine_ops. Filtering with approximate indexes can affect candidate count; inspect EXPLAIN and evaluate. optional_pgvector.sql is a scratch demo, not a production RLS design. See https://github.com/pgvector/pgvector.
Faiss: https://github.com/facebookresearch/faiss. Chroma local client: https://github.com/chroma-core/chroma/blob/main/docs/mintlify/reference/python/client.mdx. Pinecone namespace concepts: https://docs.pinecone.io/guides/indexes/index-data-overview. Milvus architecture: https://milvus.io/docs/architecture_overview.md. Weaviate collections: https://docs.weaviate.io/weaviate/manage-collections.

## 12. Practical lab and migration
The offline lab uses SQLite durable transactions + BLOBs and NumPy exact cosine (not a specialized ANN engine). SQL prefilters tenant, roles, revision before scoring. Demonstrate persistence, stale event no-op, atomic replace, tombstones, backup, version checks, Day04 handoff. Four zero vectors in prior tiny encoder fixture excluded; no model API calls. Real prod authorization and distributed HA not implemented. Separate optional Qdrant client and pgvector examples not executed here.
Model upgrades: collection v1/v2, re-embed and validate manifest, shadow queries, evaluate exact and approximate relevance, atomic traffic routing with matching query encoder, rollback matching model/index without reviving stale ACL. Dual read only separately embedded queries; rank fusion, not raw score mixing. Day 07 deep dive index algorithms.
