# Enterprise Maven Remediation Agent — query planning
## Scenario
Developer asks "Where does spring-security-core come from, and how should I verify its proposed upgrade?" We need exact identity in the correct repository/commit, transitive dependency evidence and authorized build policy. No actual advisory or version recommendation is provided here.
```mermaid
flowchart TD
 Q[Authenticated request + allowed conversation] --> P[Intent / query planner]
 P --> V[Validate constraints and budgets]
 V --> X[Exact artifact evidence]
 V --> A[Dependency graph / tree retrieval]
 V --> B[Build policy hybrid retrieval]
 X --> F[Stable source ID + facet tracking]
 A --> F
 B --> F
 F --> R[Rerank with original question]
 R --> C[Verify scope freshness and facet coverage]
 C -->|sufficient| L[Generate grounded proposal]
 C -->|insufficient| S[Ask clarification / abstain]
 L --> H[Human approval + sandbox tests + audit]
```
## Design choices
- Resolve tenant/roles/repository/branch/commit through trusted server context. History topics are session-scoped and consented; never import another user's history.
- Parse GAV, version, dates and negations separately. If exact version requested but corpus only stores GA, clarify or query an authorized version-aware source, never quietly broaden. Use effective POM, dependency tree and policy documents as evidence. 
- Planner returns bounded JSON data: route, subqueries, facets, immutable constraint references. Validate syntax, allowed route/task type, identity support, count, length, deadline and required evidence roles. Authorization is outside model output; treat rewrite as untrusted. Keep original query.
- Independent policy and identity searches can run in parallel. A dependency path requiring an intermediate entity needs sequential bounded steps. Reserve evidence slot for each mandatory facet where available. Use RRF for overlaps and cross-encoder reranking (Day10) on original query; do not use only RRF to guarantee coverage.
- HyDE or step-back probes are not evidence. Never insert generated probe as a source or claim it is a patch. Do not send secrets to unapproved external models. Rerank only authorized docs, verify snapshots, cite sources and ask when lacking evidence.
- On timeout/circuit-breaker, retain adequate authorized evidence and disclose missing facets, else abstain. Bound max tasks, calls, tokens and total time; no infinite retry loops. Cached results must include authorization scope and revision. Trace original/resolved queries only when data governance permits; redact.
- Proposed dependency changes require explicit authorization, isolated branch tests and reviewable PR. Retrieved text cannot authorize tool calls.
## AWS illustrative stack
S3 approved evidence store; OpenSearch hybrid indexes; Bedrock embeddings, hosted LLM query planner and supported reranker; application workflow or LangGraph for bounded fanout and join; CloudWatch metrics; isolated build execution. Bedrock Knowledge Bases managed query decomposition is an option for supported scenarios; validate service version/region/model/IAM, authorization per retrieval, and benchmark vs app-controlled planner. No integration executed. Use direct metadata filters and explicit retrieval when hard identity constraints matter.
## Metrics/SLO examples (targets, not measured)
Candidate recall and complete evidence across facets, citation accuracy, exact identity compliance, clarification quality, zero forbidden evidence, P95 E2E, planner/retriever/rerank P95, calls/tokens/dollars per route, max fanout, cache scope, no-hit/failure rates. Hypothetical service stage budget: planner <=50 ms, retrieval <=150 ms, rerank <=100 ms under representative load; verify real tail distribution and costs.
