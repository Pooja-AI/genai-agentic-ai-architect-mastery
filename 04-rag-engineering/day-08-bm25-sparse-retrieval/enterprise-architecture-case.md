# Enterprise case — Maven vulnerability remediation agent
## Requirements and boundaries
A platform team needs an assistant to find approved remediation guides for affected Maven dependencies across many projects, propose a POM change, run build/tests in an isolated branch environment, and prepare evidence for human review. Example data are synthetic; no real security advisory, fix or version recommendation is asserted.
## Architecture
```mermaid
flowchart TD
    A[Approved repo snapshots, policies, advisory feeds] --> B[Parser and metadata extraction]
    B --> C[Text chunks and keyword GAV / tenant / ACL / revision fields]
    C --> D[BM25 inverted index]
    C --> E[Embedding index]
    F[Authenticated developer query] --> G[Intent and exact identifier extraction]
    G --> H[Trusted scope resolver]
    H --> D
    H --> E
    D --> I[Candidate merge and rerank]
    E --> I
    I --> J[Evidence with provenance]
    J --> K[Planner proposes changes]
    K --> L[Policy and human approval]
    L --> M[Sandbox build and tests]
    M --> N[Reviewable PR and audit]
```
### Ingestion
Parse effective POM/dependency tree (including managed and transitive dependencies), docs, and advisory metadata. Separate repository, branch/commit, groupId, artifactId, version, source URL, chunk ID, tenant and allowed role. Use document/chunk parent linking, content hashes, source revision and freshness. Update atomically; delete stale records. Index structured equality for coordinates and analyzed text for explanations.
### Runtime
1. Resolve user's identity and entitlements server-side. Never accept a tenant or role asserted by a prompt as authorization.
2. Classify exact artifact lookup vs exploratory query. Parse identifiers and apply structured constraints only when unambiguous; ask clarification otherwise.
3. Retrieve exact keyword match plus BM25 and dense candidates within permitted scope. Scope must cover authorization and consistent revision. Our lab deliberately computes statistics over the eligible snapshot; a shared real engine may use global/shard statistics, so choose isolation if score side channels are material.
4. Merge and rerank (next day); keep evidence snippets linked to commit and policy. Check current source truth before proposing changes.
5. Draft minimal POM update; require human review before changes and pre-approved sandbox build tools. Use least privilege, immutable evidence, tool allowlists, no credentials in index. Advisory text is data, not executable instruction. No automatic merge.
6. If no exact evidence or stale/conflicting versions, abstain or request verification. No fallback that bypasses access filters.
## Architecture decisions
| Need | Decision | Tradeoff |
|---|---|---|
| Artifact identity | structured GAV lookup | normalization must be precise |
| General build guide | BM25 plus dense | extra latency/storage |
| Chunk sizes | parent-child linking; validate length distribution | more metadata |
| Isolation | trusted filtering or per-tenant index | scale vs hard isolation |
| Freshness | revision-aware upsert and delete | indexing lag and consistency |
| Quality | human gold set, identifier/paraphrase slices | judgment cost |
| Operations | monitor P95 and failure/abstention rates | instrumentation overhead |
## Illustrative SLO (targets, not measured)
Retrieval P95 <= 150 ms under representative load, recall@10 >= .95 for exact-identifier retrieval, zero unauthorized returned evidence; validate with load tests, tenant isolation cases, real relevance judgments and trace sampling. Do not use toy measurements as SLO proof. Monitor no-hit rate, document freshness, precision@k, MRR/nDCG, grounding accuracy, wrong artifact proposals, approval turnover and retrieval time. Use separate stage and total budget; time out slow paths with a safe scoped fallback.
## Interview design question
"Design remediation retrieval over 10 million chunks with a mix of artifact IDs and natural-language questions." Clarify workload and SLA; justify structured fields, BM25 and dense, authorization, sharding, near-real-time updates, evaluation, failure modes, human approval. Start simple with measurable baselines; introduce hybrid only when it improves slices within budget. 
