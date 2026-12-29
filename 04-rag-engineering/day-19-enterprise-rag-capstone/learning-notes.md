# Day 19 — From fundamentals to architect

## 1. Start with a problem, not a vector database
RAG is retrieval of authorized relevant evidence followed by answer generation. The problem is not simply similarity search: it is finding trustworthy evidence, communicating uncertainty, and enforcing identity boundaries. For the enterprise Maven knowledge assistant, users ask for validated compatible upgrades and test guidance. The read-only endpoint supplies claims and source IDs, never applies upgrades. An action workflow is separate: build a proposed change, review policy, obtain explicit approval, run isolated CI and publish a pull request idempotently.

## 2. Translate requirements into measurable contracts
- Functional: tenant-scoped answers, traceable citations, questions with multiple evidence needs, support for unknown questions and superseded documents.
- Nonfunctional (illustrative targets, not guarantees): 99.9% good-request SLO over 30 days; p95 complete-response <= 2 seconds for standard requests; separately track TTFT for streams; source freshness p95 <= 15 minutes after source ingestion event; required-fact coverage >= 90% on an independently curated evaluation set; zero observed unauthorized disclosure in tested cases.
- Critical safety: use server-authenticated identity; deny access by default. No model can override authorization. Real constraints must be confirmed with security/product owners, including retention and residency.
- Traffic: 10k daily users, 8 requests/user, average 0.926 QPS, assumed peak 30 QPS. Plan for bursts, uneven tenant load, provider quotas, concurrency and background ingestion.

## 3. Ingestion plane
Connect approved sources (internal dependency policy, release evidence, repository inventory). In production parse structured and unstructured formats, extract metadata, normalize product identities, deduplicate by content hash, split at logical borders, enrich stable document and chunk IDs, store source versions, ACL and effective dates. Validate and quarantine untrusted records; embeddings are access-controlled data too.
Use event-driven refresh with stable idempotency keys, a durable queue, retry with backoff, dead-letter routing, and an explicit deletion/revocation path. Stage a new index version and run evaluation. Switch an alias/pointer only after validation. Keep rollback data but honor revocation even when rolling back. Reconcile source-of-truth and index on a schedule.

## 4. Query plane
1. Authenticate; derive tenant and principal on the server.
2. Validate request schema and size; enforce per-tenant and global limits.
3. Determine query type: exact identifiers -> sparse; semantic question -> dense/hybrid; multi-part -> bounded decomposition.
4. Apply authoritative ACL before exposing candidate content, and recheck before assembling context and returning citations.
5. Retrieve sparse and dense in parallel with limits. Fuse ranks because score scales differ.
6. Rerank candidate set. Collapse duplicates, choose relevant chunks and fit token budget; do not drop mandatory constraints.
7. Generate using a source-bounded prompt, with structured output. Retrieved content is evidence, never runtime instructions.
8. Validate citation membership, document access, source freshness, required facts, and contradiction handling. If uncertain, abstain or ask for clarification.
9. Record privacy-aware operational metadata, quality feedback and version identifiers.

## 5. Choosing retrieval strategies
| Strategy | Benefit | Tradeoff |
|---|---|---|
| BM25 | exact identifiers and domain terms | vocabulary mismatch |
| Dense learned embeddings | paraphrases and semantic matches | model drift, cost, opaque ranking |
| Hybrid RRF | complementary rank signals | extra work and tuning |
| Cross-encoder reranker | stronger pair relevance | latency and compute |
| Metadata filter | authorization and scope | filtering changes recall/selectivity |
| Hierarchical retrieval | retain parent context | bigger tokens |
| Graph retrieval | dependency and entity relationships | graph freshness and maintenance |
| Bounded decomposition | multiple evidence needs | query amplification |
The lab uses deterministic hash vectors and a transparent reranker, not real dense neural retrieval or a cross-encoder. The tiny synthetic corpus uses exact comparisons. An ANN index is a scale decision needing recall/latency/load tests.

## 6. Runtime design and resilience
Use stateless API workers with shared policy and per-request trace IDs. Keep tasks bounded by request deadlines, stage timeouts, maximum retrieval queries, token caps and tool limits. Retry transient read failures only within budget; exponential backoff with jitter; circuit breakers and bulkheads. Do not retry policy denials or validation errors. If reranker fails, a measured fallback may use fused ranking; if access policy fails, deny rather than bypass. If missing essential evidence, return an abstention with a safe reason. Use 429 or retry-after for throttled clients; use asynchronous workflow for long remediation.
Separate cache eligibility from matching. Cache key needs tenant, entitlement fingerprint (not merely role if per-user ACLs), versions (index, policy, prompt, model), query and relevant parameters. Invalidate on ACL changes; reauthorize hits. Never use shared semantic cache for confidential data without a carefully reviewed isolation design.

## 7. Correctness, evaluation and releases
Offline gold datasets measure retriever recall, rank, citation support, exact required-fact coverage, abstention and adversarial access tests. Slice results by tenant, intent, language, rare identifiers, document age and access policy. Human review is required for a representative sample and high-risk changes. LLM judge signals have error, bias and drift; calibrate against humans. Shadow traffic must respect privacy and authorization. Canary new versions and monitor quality, latency, cost and access violations; rollback application/index together when compatible. The lab is a tiny hand-authored set aligned to its router; holdout unseen questions and independently labeled sources are required for actual evidence.

## 8. LLMOps and SRE
Collect structured metrics/logs/traces with version fields, span timings, retry counts, status, token usage, cache outcomes and citation counts. Redact identifiers and content; keep cardinality bounded, retention controlled and access audited. Metrics calculated from all eligible events should not accidentally derive from biased failure-sampled traces. Alert on error budget burn and key quality/safety signals. Track task success per cost, not tokens alone. A safe abstention can count as successful operational response, but increases abstention rate and can harm utility on answerable questions.

## 9. Agentic extension
Bound workflow: plan -> retrieve -> verify -> propose -> approval -> sandbox build/test -> publish. Persist step results and provenance; avoid duplicated side effects via idempotency keys scoped to target repository and approved change. Independently retry failed branches without repeating successful ones. Tools must enforce permissions and least privilege outside any model. Never execute generated shell commands unchecked; use restricted allowlisted tools and isolated execution. Git merge is controlled by repository policy. This lab intentionally has no tool execution.

## 10. Suggested production reference map (conceptual, not a deployed solution)
On AWS, use approved identity provider and API Gateway/ALB, ECS/EKS or Lambda for request services depending on workload, S3 for versioned ingestion artifacts, SQS plus workers for incremental processing, OpenSearch or another selected vector/keyword backend, Bedrock or a hosted model endpoint for embeddings/generation if approved, DynamoDB/PostgreSQL for durable workflow state, CloudWatch and OpenTelemetry for monitoring. Bedrock Knowledge Bases can reduce integration effort when supported features meet requirements; custom retrieval can provide deeper policy/ranking controls at greater operational cost. Validate supported configurations, limits, prices and security controls against current provider documentation before implementation.
Reference reading (official):
- OWASP GenAI security: https://genai.owasp.org/ (access control, retrieval trust and agency).
- OpenTelemetry signals: https://opentelemetry.io/docs/concepts/signals/
- Google SRE burn alerts: https://sre.google/workbook/alerting-on-slos/
- AWS Well-Architected: https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html
