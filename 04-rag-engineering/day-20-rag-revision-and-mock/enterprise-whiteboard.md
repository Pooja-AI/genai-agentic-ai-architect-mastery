# Final whiteboard interview (45 minutes)
## Prompt
Design an enterprise read-only AI assistant that retrieves Maven dependency upgrade, JDK compatibility and regression-test recommendations with citations for 10k daily employees across tenants. Some sources are admin-only, older releases can be revoked, and later the assistant may propose a PR after human approval.

## Requirements and assumptions
10k DAU x8 = 80k daily, 2.4M/30 days. Peak 30 QPS assumed, mean latency 1.2s => average 36 in-flight during stable peak. Target 99.9% good-request SLO over 30 days and P95 response <=2s on standard queries. Define good response independently from answer utility. Ask about source types, data residency, ACL granularity, update frequency, business consequences, acceptable abstention, model-provider restrictions and team skills. Specify quality gates only after baseline/validation, not arbitrary guarantee.

## Architecture narration
1. Sources -> versioned parsing/chunking with ACLs -> queue/worker -> approved embedding -> versioned sparse/dense index. Store source and provenance. Idempotent update and deletion/reconciliation; authoritative revocation checks protect queries during lag.
2. Trusted principal -> quotas -> classify/decompose (bounded) -> authorized candidate search in parallel -> RRF -> rerank -> context budget -> generator -> evidence/policy validation -> cited answer or abstain. Keep data and instructions separate. Cache is scoped by entitlement and content/policy/model versions; reauthorize hits.
3. Evaluate independent benchmark with recall@K, ranking, claim support, required-fact coverage, answerable success, abstention and safety probes. Slice by tenant/intent/freshness. Observe p95, SLO burn, cache performance, tokens and cost per useful response. Use trace ID, version and status, not casual raw content logs.
4. Use bounded deadlines, load shedding, per-tenant limits, circuit breakers, measured policy-safe fallback; fail closed when authorization unavailable. Defer long actions to durable workflow. Retain successful outputs of independently retryable branches. Human approves exact proposed change; sandbox, tests, idempotent PR, repo review.
5. Roll out offline/shadow/canary with explicit criteria and source revocation honored during rollback. Use immutable approved artifacts, compatible version pointers and post-rollback evaluation. If suspected unauthorized access, contain and escalate to security incident process.

## Defend decisions with alternatives
BM25 vs dense vs hybrid: exact identifiers plus paraphrases justify compare, not universally hybrid. HNSW vs IVF vs exact: benchmark with realistic query/ACL distributions. Managed vs custom: evaluate feature/ACL fit and ownership. Graph when dependency edges matter, not for all queries. Synchronous answer vs async agent: bound interactive work. Keep source truth independent from derived index.

## Interview timing
0–5 clarify needs; 5–10 estimate scale; 10–20 diagram; 20–28 retrieve/ground; 28–35 security/resilience; 35–40 eval/operations; 40–45 costs and alternatives. Mention explicit assumptions. No real architecture is certified by this exercise.
