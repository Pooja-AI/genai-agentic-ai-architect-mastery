# Enterprise case — hybrid Maven remediation evidence
## Goal
Developer asks "Which project needs attention for org.springframework.security:spring-security-core, and how do I validate the dependency upgrade?" Evidence is synthetic, not a version or remediation recommendation.
```mermaid
flowchart TD
 A[Approved repo snapshots and policies] --> B[Parse chunk and enrich GAV ACL revision]
 B --> C[BM25 text/keyword index]
 B --> D[Embedding / ANN index]
 E[Authenticated developer query] --> F[Scope and intent resolver]
 F --> G[Exact GAV constraints]
 G --> C
 G --> D
 C --> H[Scoped stable-ID union]
 D --> H
 H --> I[RRF or calibrated score fusion]
 I --> J[Rerank and source-check]
 J --> K[Planner proposes POM change]
 K --> L[Human review and sandbox tests]
 L --> M[Audit and reviewable PR]
```
## Design
- Extract groupId/artifactId/version, repo, path, commit, dependency path, policy revision, source URL, chunk ID, owner and ACL; preserve exact keyword fields. Use effective POM/dependency tree for verified dependency facts, not generated guesses.
- Resolve tenant/roles from authenticated identity on the backend. Use identical snapshot/freshness semantics in both retrievers. For explicit artifact identity, apply structured constraints in both branches; for an artifact-only ambiguous query, request confirmation or broaden authorized candidates with clear ambiguity.
- Run scoped BM25 and vector query concurrently. Tune branch depth on validation; e.g. 50 each, fused top 30, rerank top 15, 5 evidence chunks as an illustrative starting point, not measured defaults. Rank/dedupe stable IDs. Capture per-branch statuses, elapsed time and result count. 
- Rank fusion is default baseline. For exact identifier fetch, do not allow semantic similarity to substitute a different artifact. For query with explicit ID AND conceptual intent, fetch ID evidence and a separately authorized policy search, retain source roles.
- Verify ACLs and index revision before reranking/fetching. If any unauthorized hit appears, fail closed and investigate. If one branch times out, allow only authorized evidence from healthy branch when appropriate; request clarification or abstain if insufficient. Never bypass filters.
- Rerank bounded candidates with cross-encoder or other model; preserve structured constraints. Retrieve full text from trusted snapshot, cite commit/source revision. Distinguish proposed code patch from executable action. Use approved tools and isolated branch, run tests, human-approved PR; no auto-merge. Retrieved text is untrusted.
## AWS/OpenSearch design options
S3 as source storage, parsing/indexing workers, OpenSearch lexical and vector fields, embedding model via Bedrock or another approved model, orchestration via application or workflow, monitoring via CloudWatch; verify availability for target service/version. Prefer single index where consistent metadata and operational constraints fit; separate indexes may scale independently but require coordinated identity and freshness. Use private network/authentication, encryption, redacted traces and least privilege. Illustrative design, not deployed.
## SLO and tradeoffs
Example targets (not measured): retrieval P95 <=150 ms, Recall@10 >=.95 on representative exact-identifier judgments, 0 unauthorized evidence, freshness within target SLA. Parallel calls reduce sequential wait but increase load and correlated bottlenecks. Model P95 across full request, not sum of independent P95s. Track depth, latency, timeouts, nDCG, no-hit rate, evidence grounding, audit and cost. Test ACL isolation, stale snapshots, partial failures, duplicate IDs, query distribution, ambiguous artifacts and malicious embedded instructions. A/B or shadow evaluation on approved traffic with guardrails.
