# 100 RAG architect interview questions and answers

## Day 01 — RAG fundamentals

**1. RAG versus fine-tuning?**

RAG supplies retrieved external evidence at inference; fine-tuning changes model parameters/behavior. Combine only when use case warrants.

**2. Why not send the entire corpus?**

Context limits, latency, noise, cost and access restrictions; retrieve relevant permitted evidence.

**3. What are the two data planes?**

Ingestion/indexing offline or asynchronous; query/retrieval/generation online. Governance spans both.

**4. When should RAG abstain?**

When authorized evidence is insufficient, inconsistent, expired, or the query is ambiguous in a consequential way.

**5. What is a RAG hallucination?**

Unsupported or incorrect output; retrieval reduces some risk but doesn't eliminate it.

## Day 02 — Ingestion

**6. What is source provenance?**

Source identity, version and derivation chain linking a chunk/claim to its approved source.

**7. How handle incremental ingestion?**

Idempotent events, compare versions/content hashes, update derived artifacts and reconcile.

**8. Why preserve metadata?**

Filtering, access controls, validity, citations and ranking depend on it.

**9. What is a DLQ?**

Dead-letter queue for failed events after bounded retries; investigate and safely replay.

**10. How handle source deletion?**

Enforce current access/validity, tombstone derived records and reconcile index/cache under retention rules.

## Day 03 — Chunking

**11. Why use chunking?**

Balance searchable specificity and generation context; enable retrieval of relevant pieces.

**12. What is overlap?**

Repeated boundary content to preserve continuity; increases storage and duplicate context.

**13. Fixed vs recursive chunking?**

Fixed splits by length; recursive follows separators or structure while respecting size.

**14. What is parent-child retrieval?**

Retrieve targeted child chunks then expand authorized relevant parent context.

**15. How tune chunk size?**

Ablate on corpus/query slices, recall, context quality, cost, duplicate rate and latency.

## Day 04 — Embeddings

**16. What is an embedding?**

A numeric representation learned from input in real semantic models; the lab uses a lexical hash approximation.

**17. What is contrastive learning?**

Learn relative similarities between matched and unmatched examples, depending on training objective.

**18. Bi-encoder benefit?**

Query/document representations can be computed independently; enables offline document indexing.

**19. Can same dimensions guarantee embedding compatibility?**

No; model, training space and normalization/version must align.

**20. What is embedding drift?**

Changes in input distributions or model behavior that alter quality; benchmark before updating.

## Day 05 — Similarity

**21. Cosine versus dot product?**

Cosine normalizes magnitudes; dot product includes magnitude unless both unit-normalized.

**22. What is Euclidean distance?**

Square root of sum of squared component differences.

**23. Why normalize vectors?**

For unit vectors dot product equals cosine and squared L2 equals 2-2cosine.

**24. What if vector norm is zero?**

Cosine undefined mathematically; explicitly handle (zero-score convention in toy lab).

**25. What is similarity threshold?**

A task-calibrated score cutoff; not universally portable across models/corpora.

## Day 06 — Vector databases

**26. What is a vector database?**

System supporting vector storage/search and often metadata; features differ by implementation.

**27. Vector index vs source database?**

Index derived for search, source store authoritative for data validity and provenance.

**28. Why metadata prefilter?**

Constrain eligible candidates and access scope; measure recall under selective filtering.

**29. What is a shard?**

Partition of index data; query routing/fanout and rebalancing affect latency and recall.

**30. Why replicas?**

Availability/read capacity and recovery; copies add cost and can lag.

## Day 07 — ANN

**31. What is ANN?**

Approximate nearest neighbor; trade exact recall for search speed/resources.

**32. What is HNSW?**

Layered proximity graph; search navigates neighbors and refines candidates.

**33. What is efSearch?**

HNSW search exploration breadth; higher values often raise recall/latency.

**34. What is IVF?**

Coarse clusters partition index; probe selected clusters for candidates.

**35. What is product quantization?**

Compress vector subspaces; reduces memory at potential quality loss.

## Day 08 — BM25

**36. What is BM25?**

Ranking based on lexical matches, IDF, saturated TF and document length adjustment.

**37. What is IDF?**

Higher weights for rarer terms in the chosen corpus.

**38. Why term saturation?**

Repeated term occurrences have diminishing additional relevance.

**39. What is b in BM25?**

Strength of document length normalization; k1 controls term-frequency saturation.

**40. Why BM25 for artifact identifiers?**

Exact rare tokens matter, but tokenization/field design must preserve identifiers.

## Day 09 — Hybrid

**41. What is hybrid search?**

Combine complementary sparse/dense candidate sets or scores.

**42. What is RRF?**

Sum reciprocal ranks with constant k0 to fuse different ranking lists.

**43. Why not add raw scores?**

Score scales can differ; use calibrated fusion or ranks.

**44. What happens if k0 increases?**

Rank positions are flattened relative to one another; tune empirically.

**45. How benchmark hybrid?**

Compare same labeled queries and candidate budgets against sparse/dense baselines.

## Day 10 — Reranking

**46. What is reranking?**

Second-stage ranking of retrieved candidates by more detailed relevance scoring.

**47. Bi- vs cross-encoder?**

Bi encodes separately for retrieval; cross jointly scores pairs, typically more computation.

**48. Can reranker restore missing documents?**

Not if absent from its candidate set; improve first-stage recall.

**49. What is rerank K tradeoff?**

More candidates may improve ranking coverage but raise inference cost/latency.

**50. What is context packing?**

Select and deduplicate evidence under token budget, preserving coverage and citation IDs.

## Day 11 — Query rewriting

**51. Why query rewriting?**

Improve retrieval alignment; preserve constraints and measure semantic drift.

**52. What is query expansion?**

Augment query with synonyms or related terms; can add noise.

**53. What is decomposition?**

Split compound intent into targeted subqueries, then combine evidence.

**54. What is HyDE?**

Generate hypothetical document-like text for retrieval; not verified answer evidence.

**55. How bound fanout?**

Limit subqueries, retrieved candidates, retries, tokens, deadline and independent permissions.

## Day 12 — Hierarchical RAG

**56. What is hierarchical RAG?**

Retrieve at multiple granularities such as child chunk and parent section.

**57. When use summaries?**

Route to promising sections; validate final facts with underlying authoritative evidence.

**58. What is lost-in-the-middle?**

Models may use long-context positions unevenly; measure and select salient context.

**59. Why deduplicate overlapping chunks?**

Reduce repeated tokens/noise while preserving source coverage.

**60. How select hierarchical context?**

Maximize required evidence under budgets and authorization; avoid unbounded expansion.

## Day 13 — Agentic RAG

**61. What is agentic RAG?**

Bounded iterative retrieval/planning or tool decisions based on task state.

**62. Workflow vs agent?**

Workflow defines explicit transitions; agent flexibly selects steps within controls.

**63. When use deterministic flow?**

Predictable process, safety and reproducibility; reserve flexible planning when useful.

**64. What is durable state?**

Persisted progress and outputs that survive failure and support independent retries.

**65. What is idempotent publish?**

Repeat same approved operation without unintended duplicate side effects.

## Day 14 — Graph RAG

**66. What is Graph RAG?**

Use entities/relationships or graph-derived context for retrieval and reasoning.

**67. When graph over vector?**

Relationship-heavy questions like dependency paths; often use together.

**68. Why limit graph traversal?**

Cycles, branching and fanout can grow cost; enforce depth/node and ACL limits.

**69. What is entity resolution?**

Identify records referring to the same entity while preserving provenance and avoiding false merges.

**70. Is graph edge existence proof?**

No; verify source, confidence, validity and access; stale or inferred edges can be wrong.

## Day 15 — Evaluation

**71. Recall@K?**

Fraction of all labeled relevant documents found among top K.

**72. Precision@K?**

Relevant items among K positions divided by K (short lists count missing positions as nonrelevant here).

**73. What is MRR?**

Mean reciprocal rank of the first relevant result; does not capture all relevant facts.

**74. What is NDCG?**

Discounted gain divided by ideal gain at K; handles position and graded labels.

**75. Faithfulness vs correctness?**

Support by retrieved evidence vs correct relative to truth; evidence can itself be wrong.

## Day 16 — Optimization

**76. How optimize cache?**

Scope key by effective authorization, query, policy/index/model/prompt versions and relevant arguments; validate access on hit.

**77. Why parallelize retrieval?**

Reduce critical path when independent; more calls can increase total work and saturation.

**78. What is token budget?**

Bound input/output and evidence to manage model limits, quality, latency and cost.

**79. TTFT vs end-to-end latency?**

First visible token duration vs full response; define boundaries and streaming behavior.

**80. What is cost per successful answer?**

All appropriate service costs divided by meaningful successful tasks, not simply model calls.

## Day 17 — Production security

**81. How prevent cross-tenant exposure?**

Trusted identity, authorization before evidence is exposed, current access checks on context/output/cache.

**82. What is indirect prompt injection?**

Untrusted retrieved text attempts to redirect model behavior; treat content as evidence, not commands.

**83. Why least privilege for tools?**

Limit potential impact; enforce permissions in trusted tool service and approved workflows.

**84. What happens on policy service failure?**

Fail closed for protected data/actions; avoid unsafe fallback.

**85. Why test revocation?**

Previously authorized content may linger in stale indexes/cache or rollback versions.

## Day 18 — Observability / LLMOps

**86. What is an SLI?**

Measured service behavior with explicit eligibility, outcome and time window.

**87. What is an SLO?**

Target SLI over a window, e.g. 99.9% good eligible requests.

**88. What is error budget burn?**

Observed bad fraction over allowed fraction; 5x means five times allowed fraction for window.

**89. How use traces?**

Correlate spans across auth, retrieval, rerank, generation and tools; use privacy-minimized attributes.

**90. What is a canary gate?**

Set pre-agreed checks for representative quality, safety, reliability and cost before expansion.

## Day 19 — Enterprise design

**91. How calculate average QPS?**

Daily queries divided by 86400; peak assumptions need workload validation.

**92. What is Little's Law?**

Stable average concurrency equals mean arrival rate times mean duration, not maximum capacity.

**93. How estimate storage?**

N*dim*bytes*total copies*overhead, then measure actual index and metadata.

**94. How choose managed vs custom?**

Compare data/policy fit, features, operations, cost, portability and organizational capacity in a PoC.

**95. What is an ADR?**

Record context, decision, alternatives, rationale, consequences and revisit criteria.

## Day 20 — Final synthesis

**96. How demonstrate interview readiness?**

Explain system end-to-end, justify choices with requirements, formulas, tests and limitations.

**97. How detect regression?**

Compare versioned independent evaluations and representative production slices, not aggregate scores alone.

**98. What do you do with conflicting authoritative evidence?**

Apply documented authority/effective date policy; abstain/escalate unresolved conflict.

**99. How design safe agent remediation?**

Read-only evidence, immutable proposal, approval, restricted CI, durable retry, idempotent PR and normal review.

**100. What is the most important RAG lesson?**

Relevant authorized current evidence plus validated answer and measured utility; architecture is a system problem.
