# Enterprise case — secure multi-tenant Java remediation RAG

Fictional platform with business units A and B, multiple repositories,
engineers and reviewers. Agent reads dependency policy and current authorized
advisory, prepares draft review (never auto-merge). Every source signed/approved
by appropriate owner in production. Scope identity is established by service.

```mermaid
flowchart TD
 U[User] --> A[Gateway and verified identity]
 A --> P[Policy enforcement / scope resolver]
 P --> R[Scoped retrieval router]
 R --> V[Authorized index / graph / cache]
 V --> E[Re-fetch and validate source + ACL]
 E -->|Missing / denied| X[Clarify / safe abstention]
 E -->|Sufficient| M[Constrained model, read only]
 M --> C[Claim and citation validation]
 C --> Z[Read-only response]
 C --> H[Immutable draft proposal]
 H --> Q[Independent reviewer]
 Q -->|Approved| W[Scoped worker + idempotency]
 Q -->|Rejected / expired| X
 P --> T[Redacted audit / telemetry]
 W --> T
 I[Approved source ingestion] --> G[Classify / validate ACL / provenance]
 G --> V
```

## Deployment choices
- High-sensitivity tenants: separate accounts/DB/index, scoped identities and
  keys; automate IaC and patching. Lower risk workloads may use partitioned
  shared service with tested isolation; document ACL and authorization still required.
- Separate ingestion, read query, model inference, approval and action worker.
  Never embed service credentials in prompts; rotate secrets and use IAM boundary.
- Index tags include tenant, repo, source revision, ACL/classification,
  provenance. Source auth from trusted connector, not document text.
- Scope initial search, rerank, graph, cache and re-fetch/citation. Enforce
  current source/permission on resume. No raw denied IDs to client.
- Use isolated approved tool worker with least privilege, typed schema,
  bounded timeout, immutable diff/target and independent approval. Durable
  operation ledger and reconciliation; avoid exactly-once claims.
- Document deletion/access revocation propagates across indexes, graphs,
  caches, summaries and retention processes; snapshot version promotion
  verifies before serving.

## AWS mapping (conceptual, not deployed)
API Gateway, verified IdP (e.g. Cognito or enterprise OIDC), separate IAM
service roles, policy engine/application auth, S3 with versioning and KMS,
Bedrock model/Guardrails as supplemental content safety, Knowledge Bases
or OpenSearch scoped search, DynamoDB/transactional DB for durable workflow
and idempotency, Step Functions for orchestration, Secrets Manager,
CloudWatch/approved tracing, CloudTrail where supported, private networking
where supported. Bedrock managed KB ACL-aware retrieval filters on supplied
user context but does not verify authenticity; enforce real authorization
outside it. Check supported connector/model/region capabilities before
deployment. Encryption, VPC and guardrails do not replace application ACL.

## Threat/control matrix
| Risk | Prevent / detect | Response |
|---|---|---|
| Cross-tenant evidence | scoped identity, prefilter and recheck | block, alert, investigate |
| Prompt injection | untrusted data, output schema, tool allowlist | reject unsafe proposal |
| Index poisoning/tamper | review, manifest provenance, quarantine | roll back snapshot |
| Stale/denied cache | scope+version, revalidate/invalidate | miss or deny |
| Excessive agency | independent approval, minimal tools | reject |
| Output handling | schema/escaping, verified citation | abstain/block |
| Replay/TOCTOU | exact binding, expiry, recheck, durable ledger | reject/reconcile |
| Denial of service | quota, deadlines, circuit breaker | isolate/degrade safely |
| Sensitive logs | allowlisted redacted events & retention | contain and investigate |
| Loss of source/data | backup restores, RTO/RPO | restore validated snapshot |

## Incident response example
Detect unauthorized candidate or output event; deny and isolate affected
route, preserve minimal forensic evidence using authorized audit; identify
scope and affected versions, rotate/revoke credentials if necessary, purge
affected derived cache and fix permissions. Reevaluate adversarial and
functional tests independently, review source freshness/ACL, canary after
approval, monitor and communicate through agreed incident response process.
Never disclose tenant details in public telemetry. Retain documentation
and remediation evidence according to organizational policies.
