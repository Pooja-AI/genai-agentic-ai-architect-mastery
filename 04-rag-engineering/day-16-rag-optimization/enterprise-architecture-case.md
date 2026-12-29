# Enterprise RAG optimization — Maven remediation assistant

Goal: fast, grounded, source-versioned answers about dependency, review and
validation policy. Fictional scenario; no real vulnerability recommendations.

```mermaid
flowchart TD
 A[Authenticated request and trusted scope] --> B[Route and budget]
 B --> C{Exact scoped retrieval cache hit?}
 C -->|Hit, revalidate| F[Scoped evidence IDs]
 C -->|Miss| D[Lexical / dense candidate search]
 D --> E[Bounded reranking and fusion]
 E --> F
 F --> G[Dedup and complete evidence bundle selection]
 G --> H{Required evidence sufficient?}
 H -->|No, budget permits| B
 H -->|No, exhausted| X[Clarify or abstain]
 H -->|Yes| I[Generate with token and time budget]
 I --> J[Validate grounding / citations]
 J --> K[Response or independent approval]
 B --> L[Trace per stage / quality / cost]
```
Cache candidates only after scope checks; invalidate on ACL/source/policy update.
Scope comes from identity service. Cache key includes principal or verified ACL
equivalence class, tenant, repo, commit, roles, policy/model/index version, exact
query and retrieval config. Revalidate all IDs and source validity on hit.
Keep caches separate across rollout versions, TTL and LRU, restrict retention.
Use single-flight coalescing for identical scoped requests, not global sharing.

## Example SLO planning (illustrative)
| Route | Example target | Design |
|---|---|---|
| Simple read | p95 <= 1.2s | one retrieval, small context |
| Complex read | p95 <= 3s | parallel independent facets, bounded retry |
| Approval-required | quick acknowledgement | asynchronous durable review |
Actual targets require product/load tests; never trade unauthorized data or
unsupported critical facts for latency. TTFT and complete answer separate.
A slow advisory lookup must not be replaced by an invented fixed version.

## AWS conceptual mapping
Use API Gateway/IAM/identity and ECS/Lambda/controller, Bedrock models for
generation, Knowledge Bases or controlled OpenSearch retrieval, S3 versioned
source ingestion, ElastiCache/Redis-compatible cache if authorized, CloudWatch
traces/metrics, Step Functions for durable long-running tasks. Bedrock Knowledge
Bases supports retrieval options including number of results and metadata
filtering, and reranking configuration in supported setups. Check service/model
compatibility, region, quotas and auth before implementation. No AWS resources
were created. Cache and retrieval services do not automatically guarantee ACLs.

## Operational risks
| Failure | Control |
|---|---|
| Cache leakage | trusted scoped key + recheck + isolation |
| Permission revocation / stale source | versions, invalidation and current authorization |
| Near-duplicate but changed entity | explicit identity/version/polarity check; disable high-risk semantics |
| Cache stampede | scoped single-flight, jittered expiry, rate limits |
| Missing mandatory qualifier | atomic bundles and independent coverage gate |
| HNSW latency/recall regressions | exact ANN oracle, filtered representative workload |
| Rerank too many docs | adaptive candidate cap, profiling |
| Compression loses meaning | exact spans, gold fact/citation tests, fallback |
| Slow dependencies | deadline, bounded retries/backpressure, graceful abstention |
| Cost runaway | per-route token/tool limits and audit |
| Cold starts | measure warm/cold separately, provision as justified |
| Canary cache collision | separate config namespace, rollback |
## Interview design
Start Day 15 benchmark; profile candidate retrieval and model times separately.
Use exact scoped retrieval cache for high-repeat requests and extractive
compression, not indiscriminate response caching. Compare held-out evidence
quality, risk slices and realistic load; measure p50/p95/p99, TTL-expiry,
permissions and cache misses. Choose architecture point meeting quality
floors and cost budget. Use telemetry, canary and rollback.
