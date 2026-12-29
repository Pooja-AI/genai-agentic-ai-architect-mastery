# 70-point quick revision sheet

| # | Question / concept | Key point |
|---:|---|---|
| 1 | What is RAG? | External evidence retrieval followed by response generation; correctness requires relevant, authorized and current evidence. |
| 2 | Why use RAG rather than fine-tuning for changing facts? | The knowledge index can refresh without retraining; fine-tuning changes behavior but does not guarantee current factual knowledge. |
| 3 | What is the ingestion plane? | The asynchronous pipeline that acquires, parses, versions, chunks, enriches and indexes approved content. |
| 4 | What is the query plane? | The request path that authorizes, retrieves, ranks, assembles evidence, generates and validates. |
| 5 | What is a document vs chunk? | A document is a source artifact; chunks are searchable units retaining source and authorization provenance. |
| 6 | Why use stable IDs? | They support deduplication, idempotency, citation verification and replacement/deletion. |
| 7 | What is BM25? | A lexical relevance function with inverse document frequency, term-frequency saturation and length normalization. |
| 8 | What is a learned embedding? | A model-derived vector representation of an input; it is not inherently a permission check. |
| 9 | What is cosine similarity? | Normalized dot product that compares directions rather than raw magnitude. |
| 10 | What is ANN? | Approximate nearest-neighbor search trading exact recall for speed and scale. |
| 11 | What is hybrid retrieval? | Combining lexical and dense retrieval to capture complementary relevance signals. |
| 12 | Why RRF instead of summing raw scores? | Different systems return incomparable scales; ranks can be fused without score calibration. |
| 13 | What is reranking? | A second-stage ranking of a bounded candidate set using richer relevance signals. |
| 14 | Bi-encoder vs cross-encoder? | Bi-encoders encode independently for indexing; cross-encoders jointly score query/document pairs at higher per-pair cost. |
| 15 | When should you decompose queries? | When one question needs multiple distinct evidence types; bound queries to avoid cost and latency amplification. |
| 16 | What is Graph RAG useful for? | Explicit entity, dependency and relationship traversal; graph permissions and freshness still matter. |
| 17 | What is hierarchical retrieval? | Retrieve a small child then expand relevant parent context within token and authorization limits. |
| 18 | How do you ensure freshness? | Version metadata, event-driven updates, reconciliation, freshness SLIs and revocation paths. |
| 19 | How do you handle deleted documents? | Enforce current authority at query time, tombstone and purge or rebuild indexes/caches under retention policy. |
| 20 | How do you handle conflicting guidance? | Apply explicit source authority and version rules; abstain/escalate if conflict remains. |
| 21 | What is a trustworthy citation? | An authorized, current, addressable source that actually supports the specific claim. |
| 22 | What is faithfulness? | Degree to which an answer's claims are supported by its context, not necessarily universal truth. |
| 23 | What is required-fact coverage? | Fraction of independently labeled required facts supported in the response. |
| 24 | Why measure recall@K? | If necessary sources are absent from candidates, downstream generation cannot reliably recover them. |
| 25 | What is MRR? | Mean reciprocal rank of the first relevant result; not a complete measure for multi-source answers. |
| 26 | What is NDCG? | Discounted ranking gain normalized by ideal gain; rewards placing relevant items high. |
| 27 | What is abstention? | A safe refusal to assert unsupported facts, or a request for clarification. |
| 28 | Why report abstention on answerable questions? | An always-abstaining system can be safe-looking but useless. |
| 29 | Why hold out evaluation data? | To detect overfitting to prompts, routes, source set and examples used during development. |
| 30 | How do you use LLM judges? | Calibrate against humans and monitor judge drift, bias, disagreement and uncertainty. |
| 31 | How do you prevent cross-tenant disclosure? | Server-side identity, authoritative retrieval filtering, reauthorization of context/citations and scoped caches. |
| 32 | Why are prompt instructions insufficient for ACL? | An LLM output is not an authority decision; authorization must be enforced by trusted code/services. |
| 33 | What makes retrieved documents untrusted? | They can contain outdated, manipulated or instruction-like content; treat as evidence, not commands. |
| 34 | What is excessive agency? | Granting tools more authority than needed; separate read, proposal and approved action privileges. |
| 35 | What is a safe cache key? | Query and scope, identity/entitlement fingerprint, policy/index/model/prompt versions and relevant parameters. |
| 36 | Why reauthorize cache hits? | Permissions may have changed since a prior response was stored. |
| 37 | What is idempotency? | Repeated processing of the same operation key yields no unintended duplicate side effects. |
| 38 | How do you handle ingestion failures? | Durable queue, capped retries, idempotent writes, DLQ, reconciliation and freshness alerts. |
| 39 | What is a circuit breaker? | A control that limits calls to an unhealthy dependency until recovery is tested. |
| 40 | What is a bulkhead? | Resource isolation so one tenant or dependency cannot consume all capacity. |
| 41 | What is an SLI? | Measured service behavior with an explicit eligible population and good-event definition. |
| 42 | What is an SLO? | Target SLI over a defined measurement period. |
| 43 | What is burn rate? | Observed bad fraction divided by allowed bad fraction. |
| 44 | What does Little's law estimate? | Average in-flight work equals arrival rate times mean time in system under stable assumptions. |
| 45 | How do you estimate vector storage? | Chunk count times dimension times bytes, plus measured index/metadata overhead and replica copies. |
| 46 | How do you estimate LLM cost? | Billable input/output tokens times assumed unit rates plus separately modeled calls and infrastructure. |
| 47 | What is a canary release? | Limited rollout with comparable metrics and predetermined promote/rollback criteria. |
| 48 | How do you roll back an index? | Promote compatible previous version while enforcing current ACL and revocation; validate after change. |
| 49 | What do you trace in production RAG? | Request and stage spans, bounded version/status attributes, latency, retrieval, cache, tokens and errors without unnecessary content. |
| 50 | Managed RAG vs custom RAG? | Managed may reduce operational effort; custom may improve control, but verify capabilities and full-life cost using a PoC. |
| 51 | Source-of-truth | Authoritative source owns validity; index is derived. |
| 52 | Chunk overlap | Use only if needed; duplicate context increases token cost. |
| 53 | Version compatibility | Treat index, embedding, prompt and model versions as release inputs. |
| 54 | Search fanout | Parallel fanout reduces critical path but raises total work. |
| 55 | Query budget | Limit subqueries, candidates, tokens and tool calls. |
| 56 | Context packing | Choose evidence by coverage, diversity and token budget. |
| 57 | Timeout boundary | Measure end-to-end including queue and retries. |
| 58 | P95 | 95th percentile; inspect tails and timeouts. |
| 59 | TTFT | Time to first token; specify measurement start. |
| 60 | SLI denominator | Define eligible requests independently of sampled traces. |
| 61 | Technical success | A valid abstention may be operationally successful. |
| 62 | Utility | Measure answerable-question task success separately. |
| 63 | Data lineage | Document source, version, ingestion and derivation. |
| 64 | Zero observed leaks | Finite tests do not demonstrate zero actual risk. |
| 65 | Rate limiting | Per-tenant and global limits; protect shared services. |
| 66 | 429 handling | Respect backoff/retry guidance within deadline. |
| 67 | RPO | Maximum tolerable data loss over time. |
| 68 | RTO | Target recovery time. |
| 69 | Rollout gate | Compare representative quality/security/latency/cost slices. |
| 70 | Cost per success | Total cost divided by meaningful successful tasks, not merely requests. |
