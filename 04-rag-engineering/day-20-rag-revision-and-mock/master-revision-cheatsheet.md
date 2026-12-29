# 100-point master revision cheat sheet

| Day | Concept / prompt | Quick answer |
|---:|---|---|
| 01 | RAG versus fine-tuning? | RAG supplies retrieved external evidence at inference; fine-tuning changes model parameters/behavior. Combine only when use case warrants. |
| 01 | Why not send the entire corpus? | Context limits, latency, noise, cost and access restrictions; retrieve relevant permitted evidence. |
| 01 | What are the two data planes? | Ingestion/indexing offline or asynchronous; query/retrieval/generation online. Governance spans both. |
| 01 | When should RAG abstain? | When authorized evidence is insufficient, inconsistent, expired, or the query is ambiguous in a consequential way. |
| 01 | What is a RAG hallucination? | Unsupported or incorrect output; retrieval reduces some risk but doesn't eliminate it. |
| 02 | What is source provenance? | Source identity, version and derivation chain linking a chunk/claim to its approved source. |
| 02 | How handle incremental ingestion? | Idempotent events, compare versions/content hashes, update derived artifacts and reconcile. |
| 02 | Why preserve metadata? | Filtering, access controls, validity, citations and ranking depend on it. |
| 02 | What is a DLQ? | Dead-letter queue for failed events after bounded retries; investigate and safely replay. |
| 02 | How handle source deletion? | Enforce current access/validity, tombstone derived records and reconcile index/cache under retention rules. |
| 03 | Why use chunking? | Balance searchable specificity and generation context; enable retrieval of relevant pieces. |
| 03 | What is overlap? | Repeated boundary content to preserve continuity; increases storage and duplicate context. |
| 03 | Fixed vs recursive chunking? | Fixed splits by length; recursive follows separators or structure while respecting size. |
| 03 | What is parent-child retrieval? | Retrieve targeted child chunks then expand authorized relevant parent context. |
| 03 | How tune chunk size? | Ablate on corpus/query slices, recall, context quality, cost, duplicate rate and latency. |
| 04 | What is an embedding? | A numeric representation learned from input in real semantic models; the lab uses a lexical hash approximation. |
| 04 | What is contrastive learning? | Learn relative similarities between matched and unmatched examples, depending on training objective. |
| 04 | Bi-encoder benefit? | Query/document representations can be computed independently; enables offline document indexing. |
| 04 | Can same dimensions guarantee embedding compatibility? | No; model, training space and normalization/version must align. |
| 04 | What is embedding drift? | Changes in input distributions or model behavior that alter quality; benchmark before updating. |
| 05 | Cosine versus dot product? | Cosine normalizes magnitudes; dot product includes magnitude unless both unit-normalized. |
| 05 | What is Euclidean distance? | Square root of sum of squared component differences. |
| 05 | Why normalize vectors? | For unit vectors dot product equals cosine and squared L2 equals 2-2cosine. |
| 05 | What if vector norm is zero? | Cosine undefined mathematically; explicitly handle (zero-score convention in toy lab). |
| 05 | What is similarity threshold? | A task-calibrated score cutoff; not universally portable across models/corpora. |
| 06 | What is a vector database? | System supporting vector storage/search and often metadata; features differ by implementation. |
| 06 | Vector index vs source database? | Index derived for search, source store authoritative for data validity and provenance. |
| 06 | Why metadata prefilter? | Constrain eligible candidates and access scope; measure recall under selective filtering. |
| 06 | What is a shard? | Partition of index data; query routing/fanout and rebalancing affect latency and recall. |
| 06 | Why replicas? | Availability/read capacity and recovery; copies add cost and can lag. |
| 07 | What is ANN? | Approximate nearest neighbor; trade exact recall for search speed/resources. |
| 07 | What is HNSW? | Layered proximity graph; search navigates neighbors and refines candidates. |
| 07 | What is efSearch? | HNSW search exploration breadth; higher values often raise recall/latency. |
| 07 | What is IVF? | Coarse clusters partition index; probe selected clusters for candidates. |
| 07 | What is product quantization? | Compress vector subspaces; reduces memory at potential quality loss. |
| 08 | What is BM25? | Ranking based on lexical matches, IDF, saturated TF and document length adjustment. |
| 08 | What is IDF? | Higher weights for rarer terms in the chosen corpus. |
| 08 | Why term saturation? | Repeated term occurrences have diminishing additional relevance. |
| 08 | What is b in BM25? | Strength of document length normalization; k1 controls term-frequency saturation. |
| 08 | Why BM25 for artifact identifiers? | Exact rare tokens matter, but tokenization/field design must preserve identifiers. |
| 09 | What is hybrid search? | Combine complementary sparse/dense candidate sets or scores. |
| 09 | What is RRF? | Sum reciprocal ranks with constant k0 to fuse different ranking lists. |
| 09 | Why not add raw scores? | Score scales can differ; use calibrated fusion or ranks. |
| 09 | What happens if k0 increases? | Rank positions are flattened relative to one another; tune empirically. |
| 09 | How benchmark hybrid? | Compare same labeled queries and candidate budgets against sparse/dense baselines. |
| 10 | What is reranking? | Second-stage ranking of retrieved candidates by more detailed relevance scoring. |
| 10 | Bi- vs cross-encoder? | Bi encodes separately for retrieval; cross jointly scores pairs, typically more computation. |
| 10 | Can reranker restore missing documents? | Not if absent from its candidate set; improve first-stage recall. |
| 10 | What is rerank K tradeoff? | More candidates may improve ranking coverage but raise inference cost/latency. |
| 10 | What is context packing? | Select and deduplicate evidence under token budget, preserving coverage and citation IDs. |
| 11 | Why query rewriting? | Improve retrieval alignment; preserve constraints and measure semantic drift. |
| 11 | What is query expansion? | Augment query with synonyms or related terms; can add noise. |
| 11 | What is decomposition? | Split compound intent into targeted subqueries, then combine evidence. |
| 11 | What is HyDE? | Generate hypothetical document-like text for retrieval; not verified answer evidence. |
| 11 | How bound fanout? | Limit subqueries, retrieved candidates, retries, tokens, deadline and independent permissions. |
| 12 | What is hierarchical RAG? | Retrieve at multiple granularities such as child chunk and parent section. |
| 12 | When use summaries? | Route to promising sections; validate final facts with underlying authoritative evidence. |
| 12 | What is lost-in-the-middle? | Models may use long-context positions unevenly; measure and select salient context. |
| 12 | Why deduplicate overlapping chunks? | Reduce repeated tokens/noise while preserving source coverage. |
| 12 | How select hierarchical context? | Maximize required evidence under budgets and authorization; avoid unbounded expansion. |
| 13 | What is agentic RAG? | Bounded iterative retrieval/planning or tool decisions based on task state. |
| 13 | Workflow vs agent? | Workflow defines explicit transitions; agent flexibly selects steps within controls. |
| 13 | When use deterministic flow? | Predictable process, safety and reproducibility; reserve flexible planning when useful. |
| 13 | What is durable state? | Persisted progress and outputs that survive failure and support independent retries. |
| 13 | What is idempotent publish? | Repeat same approved operation without unintended duplicate side effects. |
| 14 | What is Graph RAG? | Use entities/relationships or graph-derived context for retrieval and reasoning. |
| 14 | When graph over vector? | Relationship-heavy questions like dependency paths; often use together. |
| 14 | Why limit graph traversal? | Cycles, branching and fanout can grow cost; enforce depth/node and ACL limits. |
| 14 | What is entity resolution? | Identify records referring to the same entity while preserving provenance and avoiding false merges. |
| 14 | Is graph edge existence proof? | No; verify source, confidence, validity and access; stale or inferred edges can be wrong. |
| 15 | Recall@K? | Fraction of all labeled relevant documents found among top K. |
| 15 | Precision@K? | Relevant items among K positions divided by K (short lists count missing positions as nonrelevant here). |
| 15 | What is MRR? | Mean reciprocal rank of the first relevant result; does not capture all relevant facts. |
| 15 | What is NDCG? | Discounted gain divided by ideal gain at K; handles position and graded labels. |
| 15 | Faithfulness vs correctness? | Support by retrieved evidence vs correct relative to truth; evidence can itself be wrong. |
| 16 | How optimize cache? | Scope key by effective authorization, query, policy/index/model/prompt versions and relevant arguments; validate access on hit. |
| 16 | Why parallelize retrieval? | Reduce critical path when independent; more calls can increase total work and saturation. |
| 16 | What is token budget? | Bound input/output and evidence to manage model limits, quality, latency and cost. |
| 16 | TTFT vs end-to-end latency? | First visible token duration vs full response; define boundaries and streaming behavior. |
| 16 | What is cost per successful answer? | All appropriate service costs divided by meaningful successful tasks, not simply model calls. |
| 17 | How prevent cross-tenant exposure? | Trusted identity, authorization before evidence is exposed, current access checks on context/output/cache. |
| 17 | What is indirect prompt injection? | Untrusted retrieved text attempts to redirect model behavior; treat content as evidence, not commands. |
| 17 | Why least privilege for tools? | Limit potential impact; enforce permissions in trusted tool service and approved workflows. |
| 17 | What happens on policy service failure? | Fail closed for protected data/actions; avoid unsafe fallback. |
| 17 | Why test revocation? | Previously authorized content may linger in stale indexes/cache or rollback versions. |
| 18 | What is an SLI? | Measured service behavior with explicit eligibility, outcome and time window. |
| 18 | What is an SLO? | Target SLI over a window, e.g. 99.9% good eligible requests. |
| 18 | What is error budget burn? | Observed bad fraction over allowed fraction; 5x means five times allowed fraction for window. |
| 18 | How use traces? | Correlate spans across auth, retrieval, rerank, generation and tools; use privacy-minimized attributes. |
| 18 | What is a canary gate? | Set pre-agreed checks for representative quality, safety, reliability and cost before expansion. |
| 19 | How calculate average QPS? | Daily queries divided by 86400; peak assumptions need workload validation. |
| 19 | What is Little's Law? | Stable average concurrency equals mean arrival rate times mean duration, not maximum capacity. |
| 19 | How estimate storage? | N*dim*bytes*total copies*overhead, then measure actual index and metadata. |
| 19 | How choose managed vs custom? | Compare data/policy fit, features, operations, cost, portability and organizational capacity in a PoC. |
| 19 | What is an ADR? | Record context, decision, alternatives, rationale, consequences and revisit criteria. |
| 20 | How demonstrate interview readiness? | Explain system end-to-end, justify choices with requirements, formulas, tests and limitations. |
| 20 | How detect regression? | Compare versioned independent evaluations and representative production slices, not aggregate scores alone. |
| 20 | What do you do with conflicting authoritative evidence? | Apply documented authority/effective date policy; abstain/escalate unresolved conflict. |
| 20 | How design safe agent remediation? | Read-only evidence, immutable proposal, approval, restricted CI, durable retry, idempotent PR and normal review. |
| 20 | What is the most important RAG lesson? | Relevant authorized current evidence plus validated answer and measured utility; architecture is a system problem. |
