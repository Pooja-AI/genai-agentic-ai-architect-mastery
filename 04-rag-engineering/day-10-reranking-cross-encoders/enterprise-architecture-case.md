# Maven remediation agent — reranking design
## Problem
Question: "How do I validate an upgrade to org.springframework.security:spring-security-core?" Need exact artifact evidence and relevant build/approval policy. Evidence here is synthetic, not remediation advice. Separate identity lookup from general policy; don't force general policy documents to have the artifact ID.
```mermaid
flowchart TD
 A[Validated source and metadata] --> B[Lexical and vector indexes]
 C[Authenticated query] --> D[Scope plus intent/identity resolver]
 D --> E[Exact lookup plus authorized hybrid retrieval]
 B --> E
 E --> F[Stable candidate IDs and RRF]
 F --> G[Cross-encoder / approved reranker]
 G --> H[Select evidence and verify ACL/freshness]
 H --> I[LLM planner with citations]
 I --> J[Human approval and sandbox verification]
 J --> K[Reviewable PR and audit]
```
## Proposed implementation
- Parse actual effective POM / dependency tree and policy separately; store GAV, repository, revision, parent/chunk ID, source URL, role and tenant. Use exact GAV for identity and constrained retrieval; general policy search has its own authorized scope.
- Resolve server-side scope. Retrieve BM25 + ANN candidates with same access/freshness semantics; combine by stable IDs. Choose candidate depth and rerank budget using representative judgments.
- Example sizes 50 per branch -> 30 fused -> score 30 in bounded batches -> top 5/parent grouping -> prompt under token budget. No automatic candidate counts: evaluate actual query slices, model latency, token lengths and costs.
- Only send authorized data to a model permitted for the information classification. Model relevance score is not security approval. Revalidate scope and source version on fetch. Avoid forwarding secrets or unnecessary content. For external models enforce enterprise data residency, retention and contract policy.
- A timeout is not the same as zero relevant candidates. Use already-authorized fused list if allowed and adequate, otherwise abstain/request confirmation. Reject suspect candidates, log safely. Do not blindly retry expensive calls; budget, circuit breaker and backpressure.
- Generation cites mapped evidence IDs and source revision; a proposed POM patch requires approval and approved sandbox validation. Never execute document instructions or silently substitute a different artifact.
## AWS options
S3 source store, OpenSearch lexical/vector indexes, Bedrock embeddings, Bedrock Rerank API or a self-hosted cross-encoder in approved GPU/CPU inference service, Bedrock generation, CloudWatch traces and monitoring; check selected region/models/limits. Illustrative not deployed. A managed Knowledge Base can use supported reranking configurations for Retrieve or RetrieveAndGenerate. Keep source mapping explicit.
## SLO and evaluation
Example targets (not measured): stage rerank P95 <=100ms on realistic candidate lengths, exact-identity leakage 0, candidate recall@30 >=.95, audited citation accuracy. Evaluate candidate-only vs rerank with same shortlist; held-out judgments, nDCG, MRR, Recall, Hit@1, P95/P99 under load, cost, no-hit/truncation, rejection, abstention and task quality. Test cross-tenant, stale docs, ambiguous artifact, model timeout, provider throttling and prompt injection.
