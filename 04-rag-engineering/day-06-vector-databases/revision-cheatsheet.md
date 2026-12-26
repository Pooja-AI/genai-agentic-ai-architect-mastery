# Day 06 — 70 revision points

| # | Topic | Quick answer |
|---:|---|---|
| 1 | What is a vector database? | A database/service that manages vector records, similarity retrieval, metadata and data lifecycle; some integrate ANN and model inference. |
| 2 | Vector index vs vector database? | Index accelerates vector matching; DB adds schema/storage/metadata/lifecycle and often query/security/distribution. |
| 3 | Embedding model vs database? | Model produces vectors; DB stores and retrieves compatible vectors. Database may integrate but isn't the model. |
| 4 | Traditional DB vs vector DB? | SQL equality/range/joins vs vector relevance ranking; modern systems can support both. |
| 5 | What is a collection? | Logical group of records with configured vector space/schema; named fields may have separate contracts. |
| 6 | What is a point? | Record with ID, vector(s) and optional payload. |
| 7 | What is payload? | Structured metadata such as tenant, source path, revision and role/policy references. |
| 8 | What is a namespace? | Vendor-specific logical data grouping or partition; not universally the same as shard or auth boundary. |
| 9 | What is dimensionality? | Coordinates per vector field; mismatch rejected, equal dimension alone not compatibility. |
| 10 | What is a vector contract? | Model+revision, tokenizer/preprocessing, dimension, metric, normalization and dtype. |
| 11 | How choose primary keys? | Stable tenant/source/chunk/version/config-aware identity, idempotent retries, no cross-tenant collisions. |
| 12 | What is upsert? | Insert if absent else update per product semantics; check full overwrite vs partial payload update. |
| 13 | What is source replacement? | Publish the complete new source snapshot and retire prior chunks atomically or via manifest generation. |
| 14 | What is a tombstone? | Durable deletion/version marker that prevents delayed updates resurrecting deleted data. |
| 15 | How handle stale ingestion events? | Use trusted monotonic sequence and immutable event IDs/content hashes; reject older, reconcile conflicts. |
| 16 | Why not order commit hashes chronologically? | Hashes are identifiers not monotonic timestamps; use trusted branch snapshot/event ordering. |
| 17 | What is a WAL? | Durable write-ahead record used for recovery in systems that implement it; guarantees vary. |
| 18 | Why visibility may lag acknowledgment? | Durability, indexing and replica visibility may have different milestones. |
| 19 | What is flat exact search? | Scan eligible vectors under metric; correctness baseline and reasonable for small filtered sets. |
| 20 | What is ANN index? | Accelerates approximate nearest-neighbor search with quality/speed/memory trade-offs. |
| 21 | What is HNSW? | Graph-based multi-layer approximate search; Day 07 details. |
| 22 | What is IVF? | Partition into clusters/lists and search selected lists; Day 07 details. |
| 23 | What is PQ? | Product quantization compresses vector subspaces, trading accuracy for storage/speed. |
| 24 | What is a scalar index? | Index metadata predicates such as tenant, artifact or revision; useful for eligible retrieval. |
| 25 | What is prefiltering? | Restrict permitted candidates before or integrated with similarity search. |
| 26 | Why global top-k postfilter problematic? | Can miss eligible candidates and risk unauthorized metadata; never use as sole security boundary. |
| 27 | How do you secure a namespace? | Trusted identity routing and least privilege, backend/auth policy plus current citation/parent checks. |
| 28 | How handle a revoked document? | Update current policy immediately; invalidate vectors/parents/caches, verify no unauthorized results. |
| 29 | What is a shard? | Disjoint logical data subset stored/searched independently. |
| 30 | What is a replica? | Copy of shard data for resiliency/read scale; not unique data. |
| 31 | What is scatter-gather? | Route query to eligible shards, gather comparable local top-k and merge. |
| 32 | When is shard top-k merge exact? | Disjoint exhaustive shard results with same metric/model/snapshot/tie-order; approximate local yields approximate global. |
| 33 | What is a hot shard? | Skewed tenant/query/write load; mitigate with routing, split, quotas and measured scaling. |
| 34 | How handle a missing shard? | Fail or mark incomplete per policy; don't pretend globally complete or fall back to unauthorized data. |
| 35 | Why replication isn't backup? | Replica may copy deletion/corruption; independent recovery snapshot with tested restore needed. |
| 36 | What is eventual consistency? | Updates propagate over time; reads may temporarily see stale data under allowed semantics. |
| 37 | What is read-after-write? | Reader sees its acknowledged write under specified scope/protocol; check product guarantees. |
| 38 | What is RPO? | Maximum tolerated data-loss time window. |
| 39 | What is RTO? | Target maximum recovery duration. |
| 40 | What is RF=3? | Three total copies per shard in this lesson, including primary; verify product conventions. |
| 41 | How estimate raw capacity? | N×dimensions×bytes×replica copies; excludes index/payload/log/backup overhead. |
| 42 | What is Faiss? | Vector search/index library, not complete database; application handles persistence policy and metadata. |
| 43 | What is Chroma? | Vector collection database; persistent local client for development, server/cloud patterns for deployment. |
| 44 | What is Pinecone? | Managed vector service organizing records in indexes/namespaces; evaluate deployment and data handling. |
| 45 | What is Qdrant? | Vector DB based on collections, points and payload filtering with configurable vector indexes. |
| 46 | What is Milvus? | Distributed cloud-native vector DB with storage/compute separation in architecture. |
| 47 | What is Weaviate? | Vector/object collection DB with vector and inverted indexes and model integration options. |
| 48 | What is pgvector? | Postgres extension for vector storage/similarity, exact and ANN indexes; SQL joins and transactions. |
| 49 | How choose a vector DB for Maven RAG? | Benchmark secure filtered recall, exact IDs, update freshness, latency, scale, cost, integration and approved data handling. |
| 50 | How migrate models without downtime? | Parallel model-version collections, backfill and shadow, switch matched query/index routing, rollback while honoring current ACL and deletions. |
| 51 | Raw 10M×768 float32 | 30.72 GB decimal, before metadata/index/replicas. |
| 52 | RF3 storage | 92.16 GB raw for above, 3 total copies. |
| 53 | Four equal shards | 7.68 GB raw unique bytes/shard for above. |
| 54 | Shard merge size | At most S×k local winners from disjoint shards. |
| 55 | Quorum overlap | R+W>N under appropriate protocol; not universal linearizability. |
| 56 | Fanout latency | Often slowest participating shard plus merge/network overhead. |
| 57 | Filter selectivity | Eligible fraction; affects exact work and ANN candidate behavior. |
| 58 | Schema validation | Finite vector, correct dimension/metric/model, reject zero for cosine. |
| 59 | Idempotency | Stable event identity, immutable payload hash and stable keys. |
| 60 | Manifest | Expected snapshot IDs/count/revision/config; verify before publish. |
| 61 | Compaction | Background maintenance of segments/deletes, engine dependent. |
| 62 | Index freshness | Time from accepted source event until searchable current evidence. |
| 63 | Canonical locator | Immutable revision + source path/span. |
| 64 | ACL-only change | New policy event even if content/embedding unchanged. |
| 65 | Cache policy | Include revision/model/tenant/policy; invalidate revoked evidence. |
| 66 | Source of truth | Canonical evidence and trusted metadata, not vector similarity itself. |
| 67 | Point CRUD | Create/upsert/get/query/update/delete using scoped identity. |
| 68 | pgvector cosine | <=> distance; ORDER BY ascending; 1−distance = cosine. |
| 69 | Qdrant cosine | Collection vector config size/metric and payload filter. |
| 70 | Rollback | Route matching query encoder/index; no revival of obsolete permissions. |
