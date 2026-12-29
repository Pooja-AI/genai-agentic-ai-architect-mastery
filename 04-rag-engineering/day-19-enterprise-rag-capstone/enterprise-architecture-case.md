# Whiteboard case — Enterprise Maven remediation RAG

## Prompt (practice 45-minute interview)
You have 10k employees, multiple business units, private code, dependency inventories and release guidance. Design a RAG system that answers upgrade, Java compatibility and regression-test questions with citations; packages may have different approved versions per tenant. Later, propose PR automation. Explain quality, scaling, security, availability, costs and rollout.

## Design flow
```mermaid
flowchart LR
  S[Approved sources] --> Q[Durable ingestion queue]
  Q --> P[Parse, classify, version, ACL]
  P --> I[Versioned sparse and vector index]
  P --> O[Source and metadata store]
  U[User] --> G[Identity and quota]
  G --> R[Bounded retrieval orchestrator]
  R -->|Authorized filters| I
  R --> F[Fusion and rerank]
  F --> C[Context and citations]
  C --> M[Generation]
  M --> V[Policy and evidence validation]
  V --> A[Answer or abstain]
  R --> T[Privacy-aware telemetry]
  V --> T
  A --> H[Separate approved workflow]
  H --> W[Sandbox CI, review, PR]
```

## API and durable contracts
POST /v1/answers: authenticated user, question, optional repository scope, request ID. Tenant and entitlements resolved server-side; do not trust body-supplied identity. Response: status, answer, list of claim records with source ID/version/authorized link, trace ID. Abstention: no unauthorized source details. Persist audit events with restricted data; do not persist raw sensitive prompts by default.
Ingestion event: source_id, version, checksum, event ID, policy version, updated timestamp. Chunk record: chunk_id, source_id, effective version, structured ACL, text or immutable content pointer, embeddings and provenance. Deletion controls prevent returning old evidence after revocation. Workflow state: step ID, approved immutable artifact, owner, deadline, retry state, durable results.

## Failure matrix
| Failure | Response | Verification |
|---|---|---|
| Source deletion | deny stale access immediately via authoritative check, tombstone and reconcile | revoked canary tests |
| Embedding/index generation mismatch | compatible-version route or abort; reindex atomically | version checks and retrieval suite |
| Vector backend unavailable | policy-equivalent sparse fallback if measured/approved, otherwise safe unavailable state | dependency circuit breaker |
| Missing citation | abstain or ask clarifying question | evidence validation |
| Conflicting active guidance | abstain, route to owner | conflict fixtures and source authority review |
| Policy service unavailable | fail closed | denial probes |
| LLM timeout | deadline-aware retry/fallback only if safe, return failure or abstain appropriately | end-to-end SLI |
| Queue poison event | retry capped then DLQ, alert and repair | queue age, error count |
| Agent tool failure | retry independent persisted steps; no duplicate PRs | workflow dedupe tests |
| Cross-tenant exposure signal | stop affected path, protect evidence, incident escalation, revoke and investigate | security-team reviewed incident process |

## Interview timing
0-5 min clarify contract; 5-12 min estimate scale and latency; 12-22 min diagram ingestion/query planes; 22-30 min retrieval and quality; 30-38 min security and resilience; 38-45 min rollout, costs, tradeoffs. Lead with concrete assumptions and decision rationale rather than brand names.
