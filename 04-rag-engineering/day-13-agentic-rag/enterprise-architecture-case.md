# Enterprise design: Agentic Maven vulnerability remediation assistant

## Scenario
A developer asks: "For this approved repository revision, what build and review
evidence do I need for the dependency remediation, and prepare a draft review?"
The system must not infer an exact fixed version from a generic policy, expose
foreign tenant data, merge changes, or execute unapproved commands.
This is a fictional enterprise case, inspired by Java/Maven lead work.

```mermaid
flowchart LR
  U[Engineer] --> G[API gateway / identity]
  G --> O[Bounded workflow]
  O --> P[Typed planner]
  P --> R[Scoped retrieval tools]
  R --> K[Versioned index / authoritative sources]
  R --> E[Evidence evaluator]
  E -->|Missing| O
  E -->|Complete| S[Grounded proposal]
  S --> H[Independent reviewer]
  H -->|Approved| W[Allowlisted draft worker]
  O --> C[Checkpoint store]
  O --> A[Redacted audit and telemetry]
  W --> L[Idempotency ledger]
```

## Sequence and trust boundaries
1. Authenticate the user; resolve tenant, repo, commit and roles from trusted context.
2. Plan policy facets (advisory, tree, managed version, validation, review).
3. Use scoped read connectors; obtain artifact coordinates and current advisory.
4. Verify qualifiers, versions, source dates and unresolved conflicts. Plan another
   read only when missing evidence and remaining budget allow it.
5. Produce proposed diff and validation plan in a real implementation. In the
   lab, return source excerpts and an approval proposal only.
6. Bind approval to actor, artifact, commit, exact diff, destination, nonce,
   expiry, and policy version. Independent reviewer confirms or rejects.
7. Revalidate on resume; perform operation in isolated least-privilege worker.
   Do not auto-merge. Record durable idempotency/outcome and reconciliation.
8. Return citations and audit ID; redact secrets from logs and stored state.

## Production concerns
| Risk | Control |
|---|---|
| Retrieved indirect prompt injection | Treat retrieved text as data, not instructions; typed tools and external auth |
| Cross-tenant index leak | pre-filter plus re-check retrieved IDs and citation scope |
| Old branch or advisory | pin revision; refresh authoritative source before action |
| Missing required condition | atomic qualifier bundles / claim-level support |
| Agent loop | max calls, max steps/time/cost, duplicate detection |
| Model tool parameter attacks | schema validation, allowlisted destinations and scoped credentials |
| Duplicate resume | transactional action ledger with unique idempotency key, reconciliation |
| Approval replay/TOCTOU | approve immutable digest; expiry; revalidate identity/version |
| Sensitive checkpoints | minimize encrypted state, tenant-aware access, expiry and deletion |
| Outages | bounded retries for transient failures, circuit breaker, safe abstention |
| Reviewer delay | asynchronous status, durable approval queue and expiry |
| Contradictory evidence | retain sources, evaluate policy precedence or escalate |

## AWS mapping (conceptual; no resources provisioned)
Use API Gateway and identity provider for ingress; Lambda/ECS for the bounded
controller and scoped tools; Step Functions for workflow orchestration where
appropriate; Bedrock for model inference if required; Bedrock Knowledge Bases
or a controlled OpenSearch/vector retrieval service for approved evidence.
DynamoDB or a transactional database for approval and idempotency records;
encrypted object storage for source versions; CloudWatch and trace propagation
for operational telemetry; Secrets Manager and least-privilege IAM for service
credentials. A retrieval service is not an ACL policy engine by itself:
enforce and test end-to-end tenant isolation. Choose managed versus custom
orchestration according to control, service limits, latency, costs and operations.
This is conceptual mapping, not verified code/configuration.

## SLO and measurement
Example engineering targets, not promises: 100% scope/policy gate success on
adversarial tests; minimum evidence completeness per benchmark slice; p95
latency budget split by direct, one-step, multi-step, and approval-pending flows.
Report time-to-first response separately from human approval wait; use an absolute
deadline for online retrieval. Model calls and search costs are separate. Define
on-call ownership, incident rollback, source refresh and eval regression gates.

## Interview story
"Fixed RAG failed on compound compliance questions because one relevant section
was not sufficient. I introduced an explicit evidence state machine, missing-facet
rewrite, strict search and context budgets, scoped retrieval, and human approval.
Our small offline benchmark measured complete evidence rather than claiming
real-world correctness. In production I'd gate release on independent evaluations,
security tests, tail latency and total cost, and retain the simpler route for
easy requests."
