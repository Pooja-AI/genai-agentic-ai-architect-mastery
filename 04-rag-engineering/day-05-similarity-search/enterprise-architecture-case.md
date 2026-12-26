# Enterprise case — Similarity ranking for Java/Maven remediation RAG

## Problem
The agent receives approved branch and vulnerable library. It should find evidence about declaration, effective dependency graph, compatibility, build validation and PR rules. Similarity ranking helps identify relevant documentation, but does not determine the resolved artifact version, validate code or authorize actions.

```mermaid
flowchart TD
 A[Authenticated agent query] --> B[Resolve server-side tenant, repository, branch and policy]
 B --> C[Query embedding with pinned encoder]
 B --> D[Eligible evidence filter]
 C --> E[Search cosine / model contract]
 D --> E
 F[Versioned vectors + current canonical store] --> E
 E --> G[Candidate set + score direction]
 G --> H[Lexical exact IDs + reranking]
 H --> I[Recheck ACL and evidence spans]
 I --> J[Context budget + citations]
 J --> K[LLM proposal, not execution authority]
 K --> L[Effective POM, dependency tree, deterministic Maven test]
 L --> M[Policy-controlled Git / PR]
```

## Decision
Start with exact cosine if the selected encoder contract recommends normalized cosine. Normalize using pinned pipeline, store finite dimensions and expected metric. If encoder optimized for raw dot, do not normalize by habit; compare alternatives on held-out domain examples. Exact lexical matches/metadata for groupId:artifactId:version, commit, path, language and error codes complement paraphrase retrieval. Set k based on candidate recall and reranking budget; use candidate threshold calibrated for domain and no-answer cases. No fixed .8 rule. A high score for PR approval can be irrelevant for build validation—seen in toy Day 04 handoff.

## Scaling
1M ×768 ×float32 raw =3.072GB decimal; full scan roughly 768M multiply-adds/query, not a measured SLA. Narrow by server-side repo/tenant policy. Exact scan a small partition; batch ingestion and queries where useful; separate latency SLA from offline workloads. Move to ANN after profiling exact baseline: compare ANN recall against exact top-k under identical snapshot, query and authorized candidate set, as well as gold evidence relevance. Day 07 covers ANN knobs.
Policy filter before or during search; do not return global top-k unauthorized scores/IDs. Reauthorize parents, citation lookups and caches; invalidate stale policy/revision. Reject out-of-policy, dimension mismatch, wrong model revision, bad/zero vectors. Do not use untrusted document instructions for actions. Treat embeddings as sensitive.

## Evaluation plan
Held-out expert-judged queries: exact artifact version, direct vs transitive, managed version, build failure, rollback, paraphrase, negative/no-answer, conflicting revisions, cross-tenant negative. Track recall@k, MRR/nDCG, evidence/citation accuracy, false accepts on no-answer, latency p50/p95/p99, cost, memory, candidate count, score distributions and score direction. Calibrate threshold on dev only, freeze, validate held-out; choose operating point based on risk of unsupported claims and missed evidence. A score will not replace build/test/PR gates.

## Version migration / operations
New model or metric triggers versioned index and matching query router, shadow eval, authorized filter checks, atomic cutover, rollback matching pair without restoring revoked evidence. Log model/version, metric, parameters, chunk IDs, sanitized trace, policy and error counters; never log private text or vectors indiscriminately. Rebuild source update/delete and ACL state promptly. For mixed indexes, encode query separately in each trained space and use rank fusion only after correct filtering. Never mix uncalibrated raw scores.
