# Maven dependency remediation agent — hierarchical evidence
## Scenario
Developer asks how to validate a proposed dependency upgrade. A small chunk says "run Maven clean verify" but adjacent policy says required checks must pass; no merge when failed/skipped. Retrieve the command and policy constraint together. Synthetic examples only; no actual security fix asserted.
```mermaid
flowchart TD
 Q[Authenticated developer question] --> I[Intent, exact artifact and trusted scope]
 D[Source repo snapshot + policies] --> P[Parse headings, code and source spans]
 P --> V[Child lexical/vector index]
 P --> S[Versioned parent/leaf source store]
 I --> V
 V --> H[Rank child hits and dedupe parent IDs]
 H --> E[Fetch permitted surrounding evidence]
 S --> E
 E --> C[Extractive compression + qualifier bundles]
 C --> K[Context budget + citation and coverage validation]
 K -->|Enough evidence| L[Grounded plan with source references]
 K -->|Missing evidence| A[Clarify or abstain]
 L --> R[Human approval and isolated build validation]
```
## Design decisions
- Source graph: repo/commit root -> guide or paragraph sections -> child spans. Store stable IDs, source/path, artifact GAV/versions, chapter/headings, span offset/page/line, ACL/tenant/revision. Use actual POM and dependency tree as authoritative identity sources. Do not blend repositories or old versions.
- Index child text/embedding with metadata; optional parent summary/doc embeddings for routing. Query filters resolved by trusted service, not LLM. Search children via scoped BM25 and ANN, RRF and rerank. Group by parent ID; choose capped number of eligible parents or span windows.
- Rehydrate using source store and current permission check at every level. Raw parent text may contain mixed access content. Never send raw unauthorized parent, summary or neighbor. Derive filtered parent text from allowed spans or use permission-homogeneous sections. Invalidate descendants/summaries/caches on ACL or revision changes.
- Keep command + mandatory safeguard qualifier as atomic group, include citations and exact spans; if qualifier inaccessible, suppress anchor or seek authorized policy. Deduplicate repeated chunks and preserve source formatting/negations/units. Optional extractive reranker or compressor; abstractive summaries require fact verification against leaves.
- Multi-facet question (upgrade + approval + build) may cross roots. Day11 decomposition retrieves evidence per facet; avoid single-root pruning or allow global fallback. Contextual compression optimizes budget but cannot invent missing source. 
- Count using actual target model tokenizer with metadata, system/tool prompts, output reserve. If insufficient, reselect smaller windows or ask clarification; do not truncate mandatory qualifier. Stop unbounded recursion, use visited IDs, max depth/time/calls. Verify provenance/ACL immediately before generation.
- Final planner proposes changes only with approved evidence; human approval, isolated branch sandbox tests, least privilege and auditable PR. Retrieved text is not tool authorization.
## Illustrative AWS pattern
S3 or versioned source store, OpenSearch child lexical/vector index, parent/leaf IDs in separate approved store, Bedrock embeddings/generation/rerank, application-side context assembler, workflow (LangGraph/custom), CloudWatch. Bedrock Knowledge Bases hierarchical chunking can implement managed parent replacement for compatible data sources/vector stores; verify mixed-ACL requirements and service configuration. Not deployed.
## Evaluation and operations
Measure recall of necessary span/qualifier bundles, complete evidence per facet, source span citation correctness, context tokens/density, answer grounding, stale or forbidden source rate, skipped groups, index/fetch/rerank/generation P95, cost and fallback rates. Use independent query labels and compare equal budgets. Load tests with diverse parent sizes and ACL boundaries. Synthetic thresholds only: zero unauthorized evidence; >=.95 required evidence recall; context fit; version audit. No real SLO measured.
